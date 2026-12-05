"""Validate a population percentile independently of the scoring sidecar.

Coverage, calibration and model informativeness are separate facts. A sidecar
reliability flag cannot establish the scale of a raw score or its coordinates.
This module reads no genome, cache or profile and uses only the standard library.
"""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any

from .pgs_orientation import ALGORITHM, PREVIOUS, ModelOrientation


def model_matches_outcome(row: dict, expected: str) -> bool:
    """Compare the outcome declared in the exact scoring file with its review."""
    reported = row.get("model_trait_id")
    return isinstance(reported, str) and reported.replace(":", "_") == expected


def number(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value) if math.isfinite(value) else None
    return None


def reference_snapshot(row: dict) -> str:
    """Identity of the reference parameters used, not a hash of a whole dataset."""
    fields = ("pgs_id", "reference_panel", "reference_panel_ancestry",
              "reference_mean", "reference_std")
    raw = json.dumps({k: row.get(k) for k in fields}, sort_keys=True,
                     separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def percentile_label(value: Any) -> str:
    """A percentile label, never a percentage probability or rounded P100."""
    p = number(value)
    if p is None:
        return "—"
    if round(p, 2) >= 100:
        return "≥P99.99"
    if round(p, 2) <= 0:
        return "≤P0.01"
    return "P" + f"{p:.2f}".rstrip("0").rstrip(".")


def saved_percentile_snapshot(row: dict) -> dict | None:
    value = number(row.get("percentile"))
    if value is None:
        value = number(row.get("diagnostic_percentile"))
    if value is None or not 0 <= value <= 100 or not row.get("pgs_id"):
        return None
    return {"percentile": value, "pgs_id": row["pgs_id"]}


def history_note(row: dict) -> str | None:
    """Keep an earlier displayed number visible when the current answer changes."""
    from .i18n import t
    earlier = row.get("historical_percentile") or row.get("previous_result")
    if not isinstance(earlier, dict):
        return None
    saved = saved_percentile_snapshot(earlier)
    if saved is None:
        return None
    value, model = saved["percentile"], saved["pgs_id"]
    same_model = model == row.get("pgs_id")
    if same_model and value in (row.get("percentile"), (row.get("saved_result") or {}).get("value")):
        return None
    key = ("prs.history.withheld" if not row.get("reliable") else
           "prs.history.same_model" if same_model else "prs.history.different_model")
    return t(key, value=percentile_label(value), model=model)


def _current_orientation(row):
    witness = row.get("scoring_validation")
    if not isinstance(witness, dict) or witness.get("algorithm") not in (ALGORITHM, PREVIOUS):
        return None
    orientation = witness.get("allele_orientation")
    if (not isinstance(orientation, dict)
            or witness.get("genome_build") not in ("GRCh37", "GRCh38")
            or row.get("genome_build", witness["genome_build"]) != witness["genome_build"]
            or not all(isinstance(witness.get(k), str) and len(witness[k]) == 64
                       for k in ("input_sha256", "model_sha256"))):
        return None
    review = ModelOrientation(witness["model_sha256"], witness["genome_build"], row.get("pgs_id"))
    if witness["algorithm"] == PREVIOUS:
        # An older checked result is reusable when the exact file is still
        # certified forward and its matched calls respected that convention.
        counts = witness.get("counts")
        if (not row.get("pgs_id") or orientation.get("model_forward_verified") is not True
                or not review.whole or review.ranges or not isinstance(counts, dict)
                or counts.get("flip", 0) or not witness.get("checked") or orientation.get("unresolved_rows") != 0):
            return None
    elif (orientation.get("pgs_id") != row.get("pgs_id")
          or orientation.get("review_signature") != review.signature):
        return None
    unresolved = orientation.get("unresolved_rows")
    if type(unresolved) is not int or unresolved < 0:
        return None
    decisions = orientation.get("decisions", {})
    if not isinstance(decisions, dict) or any(type(n) is not int or n < 0 for n in decisions.values()):
        return None
    return orientation


def scoring_verified(row: dict) -> bool:
    """A checked calculation for this person, model, build and current evidence."""
    orientation = _current_orientation(row)
    return (orientation is not None and orientation["unresolved_rows"] == 0
            and row["scoring_validation"].get("checked") is True)


def orientation_unresolved(row: dict) -> bool:
    """An unchanged model with unresolved evidence needs source review."""
    orientation = _current_orientation(row)
    return orientation is not None and orientation["unresolved_rows"] > 0


def recalculation_status(rows: list) -> dict:
    """Keep source review and a useful new computation separate for each trait."""
    pending, refresh = [], []
    for row in rows:
        if not row.get("pgs_id"):
            continue
        orientation = _current_orientation(row)
        if orientation and orientation["unresolved_rows"]:
            pending.append(row)
        elif orientation is None or row["scoring_validation"].get("checked") is not True:
            refresh.append(row)
    return {"required": bool(refresh), "traits": len(refresh), "reason": "scoring_unverified" if refresh else None,
            "source_review_required": bool(pending), "source_review_traits": len(pending),
            "affected_terms": [row["term"] for row in refresh if row.get("term")]}


def _orientation_note(row, reasons, expected_ancestry):
    from .i18n import t
    orientation = row["scoring_validation"]["allele_orientation"]
    notes = []
    for example in orientation.get("unresolved_examples") or ():
        copies = example.get("effect_copies_by_strand") if isinstance(example, dict) else None
        if isinstance(copies, list) and len(copies) == 2 and copies[0] != copies[1]:
            notes.append(t("prs.orientation.alternatives", chrom=example.get("chromosome"), pos=example.get("position"),
                           allele=example.get("effect_allele"), forward=copies[0], reverse=copies[1]))
            break
    bounds = orientation.get("measured_score_bounds")
    if isinstance(bounds, dict):
        lo, hi = number(bounds.get("lower")), number(bounds.get("upper"))
        if lo is not None and hi is not None and lo <= hi:
            notes.append(t("prs.orientation.bounds", low=f"{lo:.8g}", high=f"{hi:.8g}",
                           measured=bounds.get("measured_rows"), total=bounds.get("model_rows")))
            # Only compare complete measured sums with a checked, population-matched scale.
            if (type(bounds.get("model_rows")) is int and bounds["model_rows"] > 0
                    and bounds.get("measured_rows") == bounds["model_rows"] == row.get("variants_total")
                    and expected_ancestry and expected_ancestry == row.get("reference_panel_ancestry")
                    and set(reasons) <= {"allele_orientation_unresolved", "percentile_missing"}
                    and (row.get("reference_validation") or {}).get("scale_accepted") is True):
                mean = row["reference_mean"]
                side = "above" if lo > mean else "below" if hi < mean else "spans"
                notes.append(t("prs.orientation." + side))
    notes.append(t("prs.orientation.remaining", count=orientation["unresolved_rows"]))
    return " ".join(notes)


def validate(row: dict, *, expected_build: str | None = None,
             expected_ancestry: str | None = None) -> dict:
    """Return a copy; withdraw unverified percentiles without erasing their history.

    Only empirical reference calibration with recorded, checked parameters is
    admitted. Theoretical and AUROC fallbacks remain diagnostic until a separate
    validated policy exists. Unknown provenance is an unknown result, not zero.
    """
    out = dict(row)
    reasons = []
    if orientation_unresolved(row):
        reasons.append("allele_orientation_unresolved")
    elif not scoring_verified(row):
        reasons.append("scoring_unverified")
    method = row.get("percentile_method")
    if method != "reference_panel":
        reasons.append("method_unknown" if not method else "method_unsupported")
    p = number(row.get("percentile"))
    score, mean, sd, z = (number(row.get(k)) for k in
                          ("score", "reference_mean", "reference_std", "z_score"))
    if p is None or not 0 <= p <= 100:
        reasons.append("percentile_missing")
    if score is None or mean is None or sd is None or sd <= 0 or z is None:
        reasons.append("reference_parameters_missing")
    elif p is not None:
        expected_z = (score - mean) / sd
        expected_p = 50 * math.erfc(-expected_z / math.sqrt(2))
        if not math.isclose(z, expected_z, rel_tol=1e-6, abs_tol=1e-6) or abs(p - expected_p) > 0.011:
            reasons.append("calibration_inconsistent")
    if not row.get("reference_panel") or not row.get("reference_panel_ancestry"):
        reasons.append("reference_identity_missing")
    if expected_ancestry and row.get("reference_panel_ancestry") and row["reference_panel_ancestry"] != expected_ancestry:
        reasons.append("reference_population_mismatch")
    witness = row.get("reference_validation") or {}
    if not isinstance(witness, dict) or witness.get("checked") is not True:
        reasons.append("reference_not_checked")
    else:
        try:
            matches = witness.get("snapshot_sha256") == reference_snapshot(row)
        except (TypeError, ValueError):
            matches = False
        if not matches or witness.get("quality") != "passed" or not witness.get("source"):
            reasons.append("reference_not_checked")

    selected = row.get("genome_build")
    detected = row.get("detected_genome_build")
    harmonized = row.get("model_harmonized_build")
    builds = {v if isinstance(v, str) else None for v in (selected, detected, harmonized)}
    if expected_build:
        builds.add(expected_build)
    build_reasons = []
    if None in builds or not builds <= {"GRCh37", "GRCh38"}:
        build_reasons.append("build_unknown")
    if row.get("build_mismatch") is True or len(builds - {None}) > 1:
        build_reasons.append("build_mismatch")
    reasons += build_reasons

    mr, wm = number(row.get("match_rate")), number(row.get("weight_mass_coverage"))
    reading = {"match_rate": mr, "weight_mass_coverage": wm,
               "sufficient": mr is not None and wm is not None
               and 0.9 <= mr <= 1.0001 and 0.9 <= wm <= 1.0001}
    out["reading"] = reading
    out["build_validation"] = {"valid": not build_reasons, "reasons": build_reasons}
    out.pop("orientation_note", None)
    if "allele_orientation_unresolved" in reasons:
        out["orientation_note"] = _orientation_note(row, reasons, expected_ancestry)
    out["calibration"] = {"valid": not reasons, "method": method, "reasons": reasons}
    upstream = row.get("percentile_reliable") is True
    manually_withdrawn = row.get("reliable") is False
    out["reliable"] = not reasons and reading["sufficient"] and upstream and not manually_withdrawn
    if reasons:
        if row.get("percentile") is not None:
            out.setdefault("diagnostic_percentile", row["percentile"])
        if row.get("validity_note"):
            out.setdefault("diagnostic_validity_note", row["validity_note"])
            out.pop("validity_note", None)
        out["percentile"] = None
        out["percentile_reliable"] = False
        models = dict(out["models"]) if isinstance(out.get("models"), dict) else {}
        if models:
            models.setdefault("diagnostic_percentiles", models.get("percentiles"))
            models["percentiles"] = []
            models["spread_pp"] = None
            out["models"] = models
    return out


def model_comparison_note(row: dict, population: str | None) -> str | None:
    """Compare ranks only for this input, the same trait, build and reference population."""
    from .i18n import t
    models = row.get("models")
    alternatives = models.get("comparison_rows") if isinstance(models, dict) else None
    if not population or not isinstance(alternatives, list):
        return None
    witness = row.get("scoring_validation") or {}
    build = row.get("genome_build")
    ranks: dict[str, float] = {}
    for model in alternatives:
        if (not isinstance(model, dict) or not model.get("pgs_id")
                or (model.get("scoring_validation") or {}).get("input_sha256") != witness.get("input_sha256")
                or not validate(model, expected_build=build, expected_ancestry=population)["reliable"]):
            continue
        pid, rank = model["pgs_id"], model["percentile"]
        if pid in ranks and ranks[pid] != rank:
            return None
        ranks[pid] = rank
    if len(ranks) < 2 or not min(ranks.values()) < 50 < max(ranks.values()):
        return None
    ordered = sorted(ranks, key=ranks.__getitem__)
    low, high = ordered[0], ordered[-1]
    return t("prs.comparison.opposite", low_id=low, low=percentile_label(ranks[low]),
             high_id=high, high=percentile_label(ranks[high]), population=population)


def retain_saved_value(row: dict, *, stale: bool = False) -> None:
    """Expose stored numbers as history, never as a confirmed population result."""
    from .i18n import t as _t
    if stale:
        row.pop("orientation_note", None)
        if row.get("percentile") is not None:
            row["diagnostic_percentile"] = row["percentile"]
        row.update(percentile=None, reliable=False, percentile_reliable=False)
    saved = number(row.get("diagnostic_percentile"))
    if saved is None and not row.get("reliable"):
        saved = number(row.get("percentile"))
    if saved is not None and 0 <= saved <= 100 and not row.get("reliable"):
        pending_orientation = not stale and orientation_unresolved(row)
        required = stale or (not scoring_verified(row) and not pending_orientation)
        row["saved_result"] = {"value": saved, "status": "unverified",
                               "recalculation_required": required,
                               "label": _t("prs.saved.label", value=f"{saved:g}"),
                               "note": _t("prs.validation.allele_orientation_unresolved" if pending_orientation else
                                          "prs.saved.recalculate" if required else "prs.saved.unverified")}
