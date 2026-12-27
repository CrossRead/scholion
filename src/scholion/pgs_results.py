"""Validated, flat PGS reports and atomic profile storage; no package writes."""
from __future__ import annotations

import json
import shutil
from datetime import datetime, date

from . import core, store, __version__
from .pgs_validation import called_alleles_verified, formula_refusal_verified, requires_product_score, model_matches_outcome, orientation_unresolved, saved_percentile_snapshot, scoring_verified, validate

KEEP: tuple[str, ...] = ("percentile", "quality_label", "match_rate", "weight_mass_coverage",
        "percentile_reliable", "effect_size",
        # The model's own discrimination, as the server estimates it — the one
        # informativeness figure on a common scale for a disease trait (task 132).
        "auroc_estimate")
KEEP += ("matched_research", "score", "percentile_method", "percentile_caveat", "reference_panel",
         "model_trait_id",
         "reference_panel_ancestry", "reference_mean", "reference_std", "z_score",
         "reference_validation", "genome_build", "detected_genome_build", "build_mismatch",
         "model_original_build", "model_weight_type", "model_harmonized_build", "model_format_version",
         "diagnostic_percentile", "diagnostic_validity_note", "calibration_error", "manifest_error", "reference_manifest_attempt",
         "scoring_validation", "sidecar_diagnostic_score", "variants_total", "variants_matched",
         "weight_mass_total", "weight_mass_matched")
#: What travels from the report's per-trait `models` block into the stored row:
#: how many candidates there were, how many were scored and by what rule the
#: rest were not, and the spread of the percentile across the scored models.
#: The spread is the stability figure a bare percentile lacks (tasks 131b, 132).
MODELS_KEEP = ("validated", "candidates", "scored", "not_scored", "not_scored_rule",
               "pgs_ids", "percentiles", "spread_pp", "comparison_rows", "refused_rows")


def _num(x):
    return x if isinstance(x, (int, float)) else None


def _chosen(t):
    ch = t.get("chosen")
    if t.get("status") == "ok_fallback":
        fb = t.get("fallback") or {}
        ch = fb.get("result") or fb.get("chosen")
    return ch or {}


def _pgs_id(row):
    for k in ("pgs_id", "id", "score_id"):
        v = row.get(k)
        if isinstance(v, str) and v.startswith("PGS"):
            return v
    return None


def build_row(t, today):
    ch = _chosen(t)
    row = {"label": t.get("label"), "category": t.get("category"), "term": t.get("term")}
    for k in KEEP:
        if k in ch:
            row[k] = ch[k]
    if isinstance(t.get("models"), dict):
        row["models"] = {k: t["models"].get(k) for k in MODELS_KEEP}
    row["pgs_id"] = _pgs_id(ch)
    if isinstance(t.get("alternative_attempts"), dict):
        row["alternative_attempts"] = t["alternative_attempts"]
    p, mr = _num(row.get("percentile")), _num(row.get("match_rate"))
    problems = []
    if t.get("status") not in ("ok", "ok_fallback"):
        problems.append(f"status={t.get('status')}")
    if p is None and not orientation_unresolved(row) and not requires_product_score(row):
        problems.append("no verified percentile for this reading")
    if mr is not None and mr > 1.0001:
        problems.append("coverage >1 — positions double-counted in the input VCF")
    row = validate(row)
    row["reliable"] = not problems and row["reliable"]
    if problems:
        row["integrity_note"] = "; ".join(problems)
    row["source"] = f"rebuild-{today}"
    return row, row["reliable"]



def _orientation_only(row):
    """A partial result remains diagnostic if orientation is its sole scoring error."""
    if not orientation_unresolved(row):
        return False
    witness = row["scoring_validation"]
    counts = witness.get("counts")
    return (witness.get("checked") is False and isinstance(counts, dict)
            and counts.get("strand_ambiguous") == witness["allele_orientation"]["unresolved_rows"]
            and counts.get("unsupported_weight", 0) == 0
            and all(isinstance(witness.get(k), str) and len(witness[k]) == 64
                    for k in ("input_sha256", "model_sha256")))


def _product_refusal(row, chosen):
    """Persist a checked reading with an explicit refusal of the additive formula."""
    witness = row.get("scoring_validation") or {}
    reasons = set((chosen.get("calibration") or {}).get("reasons", []))
    return (requires_product_score(row) and reasons == {"multiplicative_model"}
            and chosen.get("percentile") is None and chosen.get("reliable") is False
            and row.get("percentile") is None and not row.get("reliable")
            and called_alleles_verified(row) and witness.get("variants_total", 0) > 0
            and witness.get("variants_matched") == witness.get("variants_total")
            and witness.get("variants_matched") == row.get("variants_matched")
            and row.get("variants_total") == witness.get("variants_total")
            and set(row["calibration"]["reasons"]) <= {"multiplicative_model", "percentile_missing"})


def _formula_refusal(row, chosen):
    """Preserve a completed diagnostic attempt without promoting its partial sum."""
    return (formula_refusal_verified(row) and chosen.get("percentile") is None
            and chosen.get("reliable") is False and chosen.get("percentile_reliable") is False
            and row.get("percentile") is None and row.get("reliable") is False
            and "reference_manifest_formula_mismatch" in row["calibration"]["reasons"])


def _checked_alternative(candidate, primary, pin, population, *, allow_reference_refresh=False):
    from .prs import alternative_models
    pid = candidate.get("pgs_id")
    if not isinstance(primary, dict) or not isinstance(pid, str):
        return False
    concept = alternative_models(pin, population, replacements_only=True).get(pid)
    evidence = candidate.get("scoring_validation") or {}
    original = primary.get("scoring_validation") or {}
    build = candidate.get("genome_build")
    checked = validate(candidate, expected_build=build, expected_ancestry=population)
    eligible = checked["reliable"] or (allow_reference_refresh
                and candidate.get("reliable") is True and candidate.get("percentile_reliable") is True
                and checked["reading"]["sufficient"]
                and checked["calibration"]["reasons"] == ["reference_revision_changed"])
    return (bool(concept) and model_matches_outcome(candidate, concept)
            and primary.get("pgs_id") == pin.get("pgs_id")
            and evidence.get("input_sha256") == original.get("input_sha256")
            and evidence.get("input_vcf") == original.get("input_vcf")
            and original.get("genome_build") == build
            and eligible
            and not validate(primary, expected_build=build, expected_ancestry=population)["reliable"])


def _historical_models(before, after, date):
    """Keep old displayed per-model ranks, including comparisons that become held."""
    def snapshots(trait):
        candidates = [trait, trait.get("primary_model")]
        models = trait.get("models")
        if isinstance(models, dict):
            candidates.extend(models.get("comparison_rows") or [])
        result = {}
        for candidate in candidates:
            if not isinstance(candidate, dict) or not candidate.get("pgs_id"):
                continue
            value = candidate.get("percentile")
            if (candidate.get("percentile_reliable") is True or candidate.get("reliable") is True) and isinstance(value, (int, float)) and 0 <= value <= 100:
                ref = candidate.get("reference_validation") or {}
                result[candidate["pgs_id"]] = {"pgs_id": candidate["pgs_id"], "percentile": value,
                                                "reference_revision": ref.get("revision"), "source": ref.get("kind")}
        return result
    prior = before.get("model_history")
    history = [item for item in prior if isinstance(item, dict)] if isinstance(prior, list) else []
    current = snapshots(after)
    for pid, snapshot in snapshots(before).items():
        if snapshot != current.get(pid) and not any(all(old.get(k) == v for k, v in snapshot.items()) for old in history):
            history.append(dict(snapshot, date=date))
    return history


def merge(raw, old, pins):
    """Keep unrequested traits, pin identity and independently checked witnesses."""
    if not isinstance(raw, dict) or raw.get("ok") is not True:
        raise ValueError("PGS calculation did not complete")
    rows = raw.get("traits")
    if not isinstance(rows, list) or not rows:
        raise ValueError("PGS calculation has no traits")
    if not isinstance(old, dict) or not isinstance(old.get("traits", []), list):
        raise ValueError("Invalid existing PGS report; nothing replaced")
    previous = {}
    for row in old.get("traits", []):
        if not isinstance(row, dict) or not isinstance(row.get("term"), str):
            raise ValueError("Invalid existing PGS trait")
        previous[row["term"]] = row
    merged = dict(previous)
    seen = set()
    failures = []
    today = date.today().isoformat()
    for t in rows:
        term = t.get("term") if isinstance(t, dict) else None
        if not isinstance(term, str) or not term or term in seen:
            raise ValueError("Missing or duplicate PGS trait identity")
        seen.add(term)
        row, _ = build_row(t, today)
        pin = pins.get(term) or {}
        if t.get("status") not in ("ok", "ok_fallback"):
            failures.append(f"{term}: calculation status {t.get('status')}")
        elif not row.get("pgs_id"):
            failures.append(f"{term}: missing score ID")
        elif pin.get("pgs_id") != row["pgs_id"]:
            primary = t.get("primary_model")
            if (t.get("selection") != "reviewed_alternative"
                    or not _checked_alternative(row, primary, pin, raw.get("superpopulation"))):
                failures.append(f"{term}: score ID differs from the pin or its reviewed alternatives")
            else:
                row["model_selection"] = "reviewed_alternative"
                row["primary_model"] = {k: primary[k] for k in ("pgs_id", *KEEP) if k in primary}
        elif pin.get("trait_id") and not model_matches_outcome(row, pin["trait_id"]):
            failures.append(f"{term}: model outcome differs from the reviewed phenotype")
        elif not (scoring_verified(row) or _orientation_only(row) or _product_refusal(row, _chosen(t))
                  or _formula_refusal(row, _chosen(t))):
            failures.append(f"{term}: unverified scoring calculation")
        if term in previous:
            before = previous[term]
            history_rows = _historical_models(before, row, (old.get("_meta") or {}).get("updated"))
            if history_rows:
                row["model_history"] = history_rows
            row["previous_result"] = {k: v for k, v in before.items() if k != "previous_result"}
            snapshot = saved_percentile_snapshot(before)
            if snapshot == saved_percentile_snapshot(row):
                snapshot = None
            history = snapshot or before.get("historical_percentile")
            if not history and isinstance(before.get("previous_result"), dict):
                history = saved_percentile_snapshot(before["previous_result"])
            if history:
                row["historical_percentile"] = history
            earlier = before.get("pgs_id")
            if earlier == row["pgs_id"]:
                historical_model = history.get("pgs_id") if isinstance(history, dict) else None
                earlier = before.get("model_changed_from") or historical_model
            if earlier and earlier != row["pgs_id"] and (row.get("model_selection") or before.get("model_selection")):
                row["model_changed_from"] = earlier
        merged[term] = row
    if failures:
        raise ValueError("Incomplete or unpinned PGS calculation: " + "; ".join(failures))
    meta = dict(old.get("_meta") or {})
    meta.update(engine=__version__, updated=today, built_by="scholion.prs-recalculation",
                superpopulation=raw.get("superpopulation"),
                superpopulation_source=raw.get("superpopulation_source"),
                last_recalculation_input_vcf=raw.get("vcf"),
                total=len(merged), reliable_count=sum(bool(t.get("reliable")) for t in merged.values()))
    inputs = sorted({t["scoring_validation"]["input_vcf"] for t in merged.values()
                     if isinstance(t.get("scoring_validation"), dict)
                     and t["scoring_validation"].get("input_vcf")})
    if raw.get("connected_genome"):
        meta["connected_genome"] = raw["connected_genome"]
    meta["input_vcfs"] = inputs
    meta["input_vcf"] = inputs[0] if len(inputs) == 1 and all(
        (t.get("scoring_validation") or {}).get("input_vcf") == inputs[0]
        for t in merged.values()) else None
    return {"_meta": meta, "traits": list(merged.values())}


def save(raw, pins, stop=None):
    """Serialize the merge, preserve original bytes, then replace one profile file."""
    from . import container
    with container.pinned(), core.profile_write_lock():
        path = core.profile_dir() / "prs_results.json"
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        document = merge(raw, old, pins)
        if stop is not None and stop():
            return {"ok": False, "status": "stopped"}
        backup = None
        if path.exists():
            backup = path.with_name(path.name + ".bak-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
            shutil.copy2(path, backup)
        store._write_json(path, document)
        core.reset_cache()
        return {"ok": True, "status": "written", "path": str(path),
                "backup": str(backup) if backup else None,
                "using_alternative": sum(t.get("model_selection") == "reviewed_alternative" for t in document["traits"]),
                "rows": len(document["traits"]), "reliable": document["_meta"]["reliable_count"]}
