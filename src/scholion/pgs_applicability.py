"""Project sourced model-population evidence alongside the saved PGS result."""
from __future__ import annotations

import re
from typing import Any, Dict, Optional

from . import core
from .i18n import t
from .pgs_validation import source_conflict, validate

_ID = re.compile(r"PGS[0-9]{6}")
_PERFORMANCE_ID = re.compile(r"PPM[0-9]{6}")
_GROUPS = frozenset({"EUR", "AFR", "EAS", "SAS", "AMR", "GME", "MAE", "MAO", "ASN", "NR", "OTH"})
_LIMITED = frozenset({"mixed", "different_weights", "overlap", "ancestry_incomplete"})
_KINDS = frozenset({"reported", "holdout", "separate_publication"}) | _LIMITED
_INDEPENDENCE = frozenset({"reported_independent", "heldout", "overlap_possible", "not_established"})


def panel_facts(data: Dict[str, Any]) -> Dict[str, Any]:
    """The panel these numbers were computed against, and whether it is still the
    one that applies.

    Three separate facts that were being reported as one, wrongly. `stats` used
    to carry the stored panel beside `ancestry_stated`, and that flag asked the
    PROFILE whether a panel was known — not the file whether these percentiles
    had been computed against it. Once the panel began to be determined from the
    genome, the flag went true for everybody with a genome while the numbers went
    on being whatever the scoring run had been given, which defaulted to EUR.
    The interface then said the panel was settled and showed percentiles computed
    against another one. Nothing could tell.

    So: what the numbers used, where THAT came from, what applies now, and
    whether the two agree. `ancestry_stated` stays — the contract may not
    shrink — and now means what it says: the panel behind these numbers was
    chosen rather than fallen back on. A file written before the source was
    recorded cannot say, and «cannot say» is not «yes».
    """
    meta = data.get("_meta") or {}
    used = meta.get("superpopulation", "EUR")
    used_source = meta.get("superpopulation_source")
    applies = core.ancestry()
    used_recorded = meta.get("superpopulation") in core.ANCESTRIES
    matches = bool(applies["value"]) and used_recorded and applies["value"] == used
    population_note = None
    if applies["value"]:
        population_note = t("prs.population." + applies["source"],
                             population=applies["value"])
        if matches:
            population_note += " " + t("prs.population.matches", population=used)
            if not used_source:
                population_note += " " + t("prs.population.source_unrecorded")
    return {
        "superpopulation": used,
        "superpopulation_source": used_source,
        "ancestry_stated": used_source in ("asked", "stated", "genome"),
        "ancestry_determined": applies["value"],
        "ancestry_source": applies["source"],
        "ancestry_date": applies.get("date"),
        "population_note": population_note,
        "panel_matches_ancestry": matches,
        "panel_recorded": used_recorded,
        # True only when there IS something to disagree with. No determination
        # is not a disagreement — it is the ordinary state before the genome has
        # been asked, and it has its own line in `limits`.
        "panel_out_of_date": bool(applies["value"]) and used_recorded and applies["value"] != used,
    }


def pending_models(stored: list[Dict[str, Any]]) -> list[Dict[str, Any]]:
    """Applicable pinned traits that do not yet have a row in this profile."""
    from . import prs
    from .pgs_compare import annotate as annotate_comparisons
    pins = prs._pinned_models()
    selected, _ = prs._sex_filtered(prs._load_traits())
    terms = {row.get("term") for row in stored}
    legacy_ids = {row.get("pgs_id") for row in stored if not row.get("term")}
    pending = []
    for trait in selected:
        term = trait["term"]
        model = pins.get(term, {}).get("pgs_id")
        if model and term not in terms and model not in legacy_ids:
            pending.append(dict(term=term, label=trait["label"], category=trait["category"], pgs_id=model))
    annotate_trait_evidence(pending)
    annotate_comparisons(pending)
    return pending


def annotate_trait_evidence(traits: list[Dict[str, Any]]) -> None:
    """Project the reviewed phenotype and evidence of the exact score ID."""
    cat = core._read_knowledge("prs_traits.json")
    tiers = (cat.get("_meta") or {}).get("evidence_tiers", {})
    by_term, by_label = {}, {}
    for c in cat.get("traits", []):
        if c.get("term"):
            by_term[c["term"].lower()] = c
        if c.get("label"):
            by_label[c["label"].lower()] = c
    for trait in traits:
        src = by_term.get(str(trait.get("term", "")).lower()) or by_label.get(str(trait.get("label", "")).lower())
        src = src or {}
        model_evidence = src.get("model_evidence")
        if isinstance(model_evidence, dict):
            scoped = model_evidence.get(trait.get("pgs_id")) or {}
        else:
            scoped = {} if trait.get("model_selection") else src
        ev = scoped.get("evidence", "research")
        if not ev:
            continue
        trait["evidence"] = ev
        trait["evidence_label"] = (tiers.get(ev) or {}).get("label", ev)
        trait.pop("evidence_note", None)
        if scoped.get("evidence_note"):
            trait["evidence_note"] = scoped["evidence_note"]
        if scoped.get("label"):
            trait["label"] = scoped["label"]
        if scoped.get("outcome") and scoped.get("source"):
            trait["model_outcome"] = {"value": scoped["outcome"], "source": scoped["source"]}
        if scoped.get("outcome_matches_trait") is False:
            trait["outcome_matches_trait"] = False
        stored = trait.get("models")
        candidates = (stored.get("pgs_ids") or []) if isinstance(stored, dict) else []
        refused_rows = (stored.get("refused_rows") or []) if isinstance(stored, dict) else []
        refused = {r["pgs_id"]: r for r in refused_rows if isinstance(r, dict) and r.get("pgs_id")}
        population = trait.get("reference_panel_ancestry")
        ids = dict.fromkeys(pid for pid in (trait.get("pgs_id"), *candidates)
                            if isinstance(pid, str) and _ID.fullmatch(pid))
        agreement = trait.get("model_agreement") or {}
        confirmed = {r["pgs_id"] for r in agreement.get("models", [])}
        if trait.get("reliable") and trait.get("percentile") is not None:
            confirmed.add(trait.get("pgs_id"))
        active, paused, unavailable = [], [], []
        for pid in ids:
            tier = ev if pid == trait.get("pgs_id") else (src.get("model_evidence") or {}).get(pid, {}).get("evidence", "research")
            item = {"pgs_id": pid, "evidence": tier, "evidence_label": (tiers.get(tier) or {}).get("label", tier)}
            reason = source_conflict(item)
            checked = trait if pid == trait.get("pgs_id") else refused.get(pid)
            if not reason and checked:
                calibration = checked.get("calibration")
                if calibration is None and pid in refused:
                    calibration = validate(checked, expected_ancestry=population)["calibration"]
                reasons = (calibration or {}).get("reasons") or []
                reason = next((r for r in ("allele_orientation_unresolved", "reference_orientation_unverified",
                                           "reference_coverage_invalid", "method_unsupported", "multiplicative_model") if r in reasons), None)
            if reason:
                paused.append(dict(item, reason=reason, note=t("prs.validation." + reason)))
            elif pid in confirmed and trait.get("reliable") and not agreement.get("withheld_label"):
                active.append(item)
            else:
                unavailable.append(item)
        trait["patient_models"] = active
        trait["paused_models"] = paused
        trait["unavailable_models"] = unavailable
        trait["panel_paused"] = bool(paused and not (active or unavailable))



def annotate(traits: list[Dict[str, Any]], population: Optional[str]) -> None:
    """Compare broad groups using the profile assignment, never the scoring panel."""
    registry = core._read_knowledge("pgs_population_evidence.json").get("models") or {}
    for trait in traits:
        model_id = trait.get("pgs_id")
        if not isinstance(model_id, str) or not _ID.fullmatch(model_id):
            continue
        trait["model_applicability"] = describe(model_id, registry.get(model_id), population)


def _group_labels(groups: list[str]) -> str:
    return ", ".join(t("prs.applicability.group." + group) for group in groups)


def describe(model_id: str, evidence: Optional[Dict[str, Any]],
             population: Optional[str]) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "model_id": model_id, "profile_group": population,
        "status": "not_reviewed", "gwas_groups": [], "training_groups": [], "evaluations": [],
    }
    if evidence:
        result.update(gwas_groups=evidence["gwas"], training_groups=evidence["training"],
                      source=f"https://www.pgscatalog.org/score/{model_id}/#performances_table",
                      checked_on=evidence.get("checked_on"), publication=evidence.get("publication"),
                      review_status=evidence.get("review_status", "curated"),
                      status="no_evaluation")
        direct, limited = set[str](), set[str]()
        for row in evidence["evaluation"]:
            groups, kind, identifier = row["groups"], row["kind"], row["id"]
            if (not set(groups) <= _GROUPS or kind not in _KINDS
                    or not _PERFORMANCE_ID.fullmatch(identifier)):
                continue
            target = limited if kind in _LIMITED else direct
            target.update(groups)
            independence = row.get("independence", "heldout" if kind == "holdout" else "not_established")
            if independence not in _INDEPENDENCE:
                independence = "not_established"
            result["evaluations"].append({
                "id": identifier, "groups": groups, "kind": kind,
                "label": t("prs.applicability.eval." + kind, groups=_group_labels(groups) or t("prs.applicability.not_reported")),
                "independence": independence,
                "independence_label": t("prs.applicability.independence." + independence),
                "source": f"https://www.pgscatalog.org/rest/performance/{identifier}",
                **{key: row[key] for key in ("limitations", "publication", "sample_set", "sample_size", "outcome", "metrics") if key in row},
            })
        if population not in core.ANCESTRIES:
            result["status"] = "unknown_population"
        elif population in direct:
            result["status"] = "evaluation_reported"
        elif population in limited:
            result["status"] = "limited_evidence"
        elif direct or limited:
            result["status"] = "no_matching_evaluation"
        elif result["evaluations"]:
            result["status"] = "evaluation_ancestry_unknown"
        for key in ("gwas", "training"):
            groups = result[f"{key}_groups"]
            result[f"{key}_label"] = t(
                f"prs.applicability.{key}",
                groups=_group_labels(groups) if groups else t("prs.applicability.not_reported"),
            )
    result["label"] = t("prs.applicability." + result["status"], population=population)
    return result
