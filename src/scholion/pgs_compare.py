"""Opt-in comparison of reviewed PGS pairs. Never writes a profile result."""
from __future__ import annotations

import json
import math
from contextlib import closing
from pathlib import Path

from . import container, core, genome, net, pgs_catalog, pgs_applicability, population, prs, prs_recompute as rc
from .i18n import t
from .pgs_validation import agreement_note, model_agreement, model_matches_outcome, refusal_note, scoring_verified


def pairs(pin, group):
    review = pin.get("comparison") or {}
    outcome = review.get("trait_id")
    if (not outcome or review.get("primary") != pin.get("pgs_id")
            or pin.get("trait_id", outcome) != outcome):
        return []
    allowed = prs.alternative_models(pin, group)
    if group == "EUR":
        allowed.update({pid: outcome for pid in review.get("comparison_only", [])})
    equivalent = (pin.get("scientific_review") or {})
    if equivalent.get("equivalent_outcomes"):
        return [pid for pid in review["alternatives"] if pid != pin["pgs_id"] and
                (allowed.get(pid) == outcome or (pid in allowed and
                 equivalent["outcomes"].get(pid) == allowed[pid]))]
    return [pid for pid in review["alternatives"]
            if pid != pin["pgs_id"] and allowed.get(pid) == outcome]


def annotate(traits):
    """Expose the primary identifier even when a previous fallback is displayed."""
    pins = prs._pinned_models()
    for row in traits:
        pin = pins.get(row.get("term")) or {}
        if pin.get("comparison") and row.get("pgs_id") in {
                pin["pgs_id"], *pin["comparison"]["alternatives"]}:
            row["compare_primary"] = pin["pgs_id"]


class _Mismatch(ValueError):
    """The actual score file describes a different phenotype."""


def _scale_path(pid, build, group):
    key = pgs_catalog.digest(f"{pid}/{build}/{group}".encode())
    return prs._cache_root() / "scholion-scales" / (key + ".json")


def _reference_files():
    root = prs._cache_root() / "percentiles"
    return {p.name: pgs_catalog.digest(p.read_bytes()) for p in sorted(root.glob("1000g*.parquet"))}


class _Cached:
    """Reuse a checked just-prs scale only with the same model and reference files."""
    reference_contract_verified = True

    def close(self):
        pass

    def call(self, name, args):
        if name == "compute_prs":
            self.build = args["genome_build"]
            return {"pgs_id": args["pgs_id"]}
        pid, group = args["pgs_id"], args["superpopulation"]
        path = _scale_path(pid, self.build, group)
        model = rc._model_file(pid, self.build, None)
        data = json.loads(path.read_text(encoding="utf-8"))
        if (data["id"] != pid or data["group"] != group or data["build"] != self.build
                or data["sha256"] != rc._sha(model) or not data["files"]
                or data["files"] != _reference_files() or data["package"] != prs.PKG
                or data["digest"] != pgs_catalog.digest(json.dumps(data["scale"], sort_keys=True).encode())):
            raise ValueError("Cache identity mismatch")
        scale = data["scale"]
        if scale["reference_std"] <= 0 or scale["reference_panel_ancestry"] != group:
            raise ValueError("Invalid scale")
        z = (args["prs_score"] - scale["reference_mean"]) / scale["reference_std"]
        return dict(scale, z_score=z, percentile=50 * math.erfc(-z / math.sqrt(2)),
                    method="reference_panel", reliable=True)


def _client(stop):
    try:
        return prs._MCP(cancelled=stop)
    except prs.PrsUnavailable:
        if not net.offline():
            raise
        return _Cached()


def _cache_scale(row, build, group):
    check = row.get("reference_validation") or {}
    if (not row["reliable"] or not check.get("checked") or not check.get("scale_accepted")
            or check.get("library") != prs.PRS_LIBRARY_PIN or not scoring_verified(row)):
        return
    files = _reference_files()
    if not files:
        return
    pid = row["pgs_id"]
    scale = {k: row[k] for k in ("reference_panel", "reference_panel_ancestry", "reference_mean", "reference_std")}
    path = _scale_path(pid, build, group)
    path.parent.mkdir(parents=True, exist_ok=True)
    core.write_json(path, dict(id=pid, build=build, group=group, scale=scale, package=prs.PKG,
                               sha256=row["scoring_validation"]["model_sha256"], files=files,
                               digest=pgs_catalog.digest(json.dumps(scale, sort_keys=True).encode())))


def _score(client, source, pid, build, group, outcome, stop):
    model = rc._model_file(pid, build, stop)
    stamp = rc._stamp(model)
    if not model_matches_outcome(prs._model_build(pid, build, require_identity=True), outcome):
        raise _Mismatch
    if prs.has_independent_reference(pid, build, group) or prs.reference_model(pid).get("manifest"):
        raw = {"pgs_id": pid}
    else:
        raw = client.call("compute_prs", {"pgs_id": pid, "vcf_path": str(source.path),
                                          "genome_build": build, "attach_performance": True})
    if not isinstance(raw, dict) or raw.get("pgs_id") != pid:
        return None
    row = prs._score_row(client, raw, source, build, group)
    if stamp is None or rc._stamp(model) != stamp:
        raise ValueError("Model changed during comparison")
    if not model_matches_outcome(row, outcome):
        raise _Mismatch
    if not isinstance(client, _Cached):
        try:
            _cache_scale(row, build, group)
        except OSError:
            pass
    return row


def _summary(row, group):
    public = {key: row.get(key) for key in ("pgs_id", "variants_matched", "variants_total",
              "match_rate", "weight_mass_coverage", "reference_panel", "reference_panel_ancestry")}
    reasons = row["calibration"]["reasons"]
    usable = row["reliable"] and scoring_verified(row)
    public.update(percentile=row["percentile"] if usable else None, reliable=usable,
                  reasons=reasons if usable or reasons else ["insufficient_reading"],
                  model_sha256=row["scoring_validation"]["model_sha256"])
    receipt = row.get("reference_validation") or {}
    if receipt.get("matched_rows_sha256"):
        public["reference_validation"] = {key: receipt[key] for key in ("revision", "matched_rows_sha256", "scoring_source_sha256", "scores_version", "matched_rows_version", "scorer_commit", "missing_percentile_bounds") if key in receipt}
    if not usable:
        witness = row["scoring_validation"]
        public["blocker_evidence"] = {
            "pgs_id": row["pgs_id"], "genome_build": row.get("genome_build"),
            "calibration": {"reasons": list(reasons)}, "reading": row.get("reading"),
            "build_validation": row.get("build_validation"),
            "reference_coverage_issue": row.get("reference_coverage_issue"),
            "variants_matched": row.get("variants_matched"), "variants_total": row.get("variants_total"),
            "weight_mass_coverage": row.get("weight_mass_coverage"),
            "scoring_validation": {"model_sha256": witness["model_sha256"], "allele_orientation": {
                "unresolved_rows": (witness.get("allele_orientation") or {}).get("unresolved_rows")}}}
        public["message"] = refusal_note(row)
    pgs_applicability.annotate([public], group)
    applicability = public.pop("model_applicability", {})
    public["evidence_status"] = applicability.get("status")
    public["evidence_note"] = applicability.get("label")
    public["source"] = "https://www.pgscatalog.org/score/" + row["pgs_id"] + "/"
    return public


def compare(primary, *, alternative=None, confirm=False, progress=None, stop=None, single=False, bam=False):
    """Preview or run one fixed pair against a common scoring input and population."""
    from .engine.genomics import NARROW_FOR_SCORES, _array_only_input

    result = {"mode": "explore" if single else "compare", "saved": False, "ok": False, "models": [],
              "disclaimer": t("prs.compare.limit")}

    def finish(state, note=None):
        return dict(result, status=state, ok=state in ("preview", "compared", "scored"),
                    message=note or t("prs.compare." + state))

    with container.pinned(), closing(rc._ScoringRun(stop, progress)) as run_index:
        pins = prs._pinned_models()
        term = next((key for key, pin in pins.items() if pin["pgs_id"] == primary), None)
        entry = pgs_catalog.record(primary) if single else None
        if single and (not entry or not entry["supported"] or alternative is not None):
            return finish("unsupported")
        if (term and not rc._traits([term])) or (not single and not term):
            return finish("unavailable")
        pin = pins.get(term, {})
        if single and not term and not pgs_catalog.eligible(entry):
            return finish("unavailable")
        if not single and not pin.get("comparison"):
            return finish("no_pair")
        closed = _array_only_input(NARROW_FOR_SCORES)
        if closed:
            return finish("needs_input", closed["message"])
        plan = rc.preflight([term] if term else None, cached=net.offline())
        if plan["status"] != "ready":
            return finish(plan["reason"], plan["message"])
        group, build = plan["population"]["value"], plan["assembly"]
        options = [] if single else pairs(pin, group)
        if not single and (not options or (alternative is not None and alternative not in options)):
            return finish("no_pair")
        selected = None if single else (alternative or options[0])
        outcome = (pin.get("trait_id") or entry["trait_id"]) if single else pin["comparison"]["trait_id"]
        ids = [primary] if single else [primary, selected]
        result.update(primary=primary, alternative=selected, options=options, outcome=outcome,
                      label=pin.get("label") or entry["label"], assembly=build, population=group,
                      population_source=plan["population"]["source"],
                      bam_available=bool(plan.get("bam_preparation", {}).get("available")))
        path = Path(plan["vcf"])
        connected = genome.vcf_path()
        raw = bool(connected and connected.resolve() == path.resolve())
        from .pgs_validation import source_conflict
        result["active_options"] = [pid for pid in options if not source_conflict({"pgs_id": pid})]
        result["bam_required"] = raw
        if (raw and not result["bam_available"]) or (raw and confirm is True and bam is not True):
            return finish("sites_required")
        if bam is True and not result["bam_available"]:
            return finish("bam_unavailable")
        try:
            if connected and population.samples(connected) != population.samples(path):
                return finish("sample_mismatch", t("prs.recompute.sample_mismatch"))
        except (OSError, EOFError, ValueError):
            return finish("invalid_vcf", t("prs.recompute.invalid_vcf"))
        if confirm is not True:
            return finish("preview", t("prs.compare.single") if single else None)
        input_stamp = rc._stamp(path)
        verified = []
        try:
            rc._check(stop)
            run_index.observe(path)
            if bam is True:
                files = [rc._model_file(pid, build, stop) for pid in ids]
                missing = rc._missing(path, files, build, stop, progress, run_index=run_index)
                if missing:
                    path, kind = rc._augment(path, missing, build, progress, stop, run_index=run_index)
                    if kind == "no_usable_bam_calls" and raw:
                        return finish("sites_required")
                    if kind not in ("targeted_bam", "no_usable_bam_calls") or population.samples(path) != population.samples(Path(plan["vcf"])):
                        return finish("bam_unavailable")
                elif raw:
                    return finish("sites_required")
                if rc._stamp(Path(plan["vcf"])) != input_stamp:
                    return finish("failed")
                input_stamp = rc._stamp(path)
            source = run_index.get(path)
            with closing(_client(stop)) as client:
                for index, pid in enumerate(ids):
                    rc._check(stop)
                    if progress:
                        progress(index, len(ids), pid)
                    try:
                        exact_outcome = outcome
                        scientific = pin.get("scientific_review") or {}
                        if not single and scientific.get("equivalent_outcomes"):
                            exact_outcome = scientific["outcomes"].get(pid, outcome)
                        row = _score(client, source, pid, build, group, exact_outcome, stop)
                        if row is None:
                            raise ValueError("Unexpected model or outcome")
                        item = _summary(row, group)
                        if item["reliable"]:
                            verified.append(row)
                    except _Mismatch:
                        item = {"pgs_id": pid, "reliable": False, "percentile": None,
                                "reasons": ["model_outcome_mismatch"],
                                "message": t("prs.validation.model_outcome_mismatch", model=pid)}
                    except (rc.Stopped, prs.PrsCancelled, container.ContainerError):
                        raise
                    except (OSError, EOFError, ValueError, RuntimeError, TypeError, KeyError):
                        item = {"pgs_id": pid, "reliable": False, "percentile": None,
                                "reasons": ["model_unavailable"], "message": t("prs.compare.failed_model")}
                    result["models"].append(item)
                    if input_stamp is None or rc._stamp(path) != input_stamp:
                        result["models"] = []
                        return finish("failed")
                rc._check(stop)
                if progress:
                    progress(len(ids), len(ids), ids[-1])
                run_index.verify()
        except container.ContainerError:
            raise
        except (rc.Stopped, prs.PrsCancelled):
            result["models"] = []
            return finish("stopped", t("prs.recompute.stopped"))
        except (OSError, EOFError, ValueError, RuntimeError):
            result["models"] = []
            return finish("failed")
        if single:
            return finish("scored" if verified else "withheld")
        if len(verified) != 2:
            return finish("incomplete")
        equivalent = (pin.get("scientific_review") or {}).get("equivalent_outcomes") is True
        agreement = model_agreement(dict(verified[0], models={"comparison_rows": verified}), group,
                                    equivalent_outcomes=equivalent)
        if agreement:
            result["model_agreement"] = agreement
        return finish("compared", agreement_note(agreement))
