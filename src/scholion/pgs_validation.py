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

from .pgs_orientation import ALGORITHM, ModelOrientation
from .pgs_scoring import DOSAGE_FORMULA, JOINT_FLAGS, PRODUCT_FORMULA, product_model


def model_matches_outcome(row: dict, expected: str) -> bool:
    """Compare the outcome declared in the exact scoring file with its review."""
    reported = row.get("model_trait_id")
    # Catalog metadata and scoring headers can order the same outcome and
    # sex qualifier differently. Require every reviewed term in either order.
    return (isinstance(reported, str) and isinstance(expected, str) and bool(expected)
            and sorted(reported.replace(":", "_").split("|")) == sorted(expected.split("|")))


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


def reference_coverage_issue(row: dict) -> dict | None:
    """Match the published quality table to this exact panel, population and scale."""
    from .core import _read_knowledge
    receipt = row.get("reference_validation")
    if (row.get("reference_panel") != "1000g" or number(row.get("reference_mean")) is None
            or number(row.get("reference_std")) is None or not isinstance(row.get("pgs_id"), str)
            or not isinstance(row.get("reference_panel_ancestry"), str)
            or (isinstance(receipt, dict) and receipt.get("kind") == "independent_called_reference")):
        return None
    review = _read_knowledge("prs_references.json").get("reference_coverage_review", {})
    record = review.get("models", {}).get(row.get("pgs_id"), {})
    population = row.get("reference_panel_ancestry")
    if not record or record["scales"].get(population) != reference_snapshot(row):
        return None
    matched, total = record["matched"], record["total"]
    if total > 0 and not 0.9 <= matched / total <= 1:
        return {"matched": matched, "total": total, "source": review["source"]}
    return None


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
    # Older split-site scoring could keep one REF copy where two distinct ALT
    # copies were called. A source orientation review does not certify that sum.
    if not isinstance(witness, dict) or witness.get("algorithm") != ALGORITHM:
        return None
    orientation = witness.get("allele_orientation")
    if (not isinstance(orientation, dict)
            or witness.get("genome_build") not in ("GRCh37", "GRCh38")
            or row.get("genome_build", witness["genome_build"]) != witness["genome_build"]
            or not all(isinstance(witness.get(k), str) and len(witness[k]) == 64
                       for k in ("input_sha256", "model_sha256"))):
        return None
    review = ModelOrientation(witness["model_sha256"], witness["genome_build"], row.get("pgs_id"))
    if (orientation.get("pgs_id") != row.get("pgs_id")
            or orientation.get("review_signature") != review.signature):
        return None
    unresolved = orientation.get("unresolved_rows")
    if type(unresolved) is not int or unresolved < 0:
        return None
    decisions = orientation.get("decisions", {})
    if not isinstance(decisions, dict) or any(type(n) is not int or n < 0 for n in decisions.values()):
        return None
    return dict(orientation, requires_matched_reference="reverse" in review.ranges)


def requires_product_score(row: dict) -> bool:
    if not product_model(row.get("pgs_id"), row.get("model_weight_type")):
        return False
    witness = row.get("scoring_validation") or {}
    return not (isinstance(witness, dict) and witness.get("algorithm") == ALGORITHM
                and witness.get("score_formula") == PRODUCT_FORMULA
                and witness.get("checked") is True
                and type(witness.get("variants_total")) is int
                and witness["variants_total"] > 0
                and witness.get("variants_matched") == witness["variants_total"]
                and row.get("variants_matched") == row.get("variants_total") == witness["variants_total"])


def source_conflict(row: dict) -> str | None:
    """Hold published score identities with an outstanding conflict in their source."""
    from .core import _read_knowledge
    registry = _read_knowledge("prs_references.json")
    pid = row.get("pgs_id")
    conflict = registry.get("source_conflicts", {}).get(pid)
    if conflict:
        return conflict["reason"]
    if pid in registry.get("paused_source_reviews", {}):
        return "catalogue_orientation"
    return None


def called_alleles_verified(row: dict) -> bool:
    """A current checked allele reading, independent of how the model combines it."""
    orientation = _current_orientation(row)
    return (orientation is not None and orientation["unresolved_rows"] == 0
            and row["scoring_validation"].get("checked") is True)


def scoring_verified(row: dict) -> bool:
    """A checked calculation for this person, model, build and current evidence."""
    return not requires_product_score(row) and called_alleles_verified(row)


def orientation_unresolved(row: dict) -> bool:
    """An unchanged model with unresolved evidence needs source review."""
    orientation = _current_orientation(row)
    return orientation is not None and orientation["unresolved_rows"] > 0


def formula_refusal_verified(row: dict) -> bool:
    """Authenticate a completed partial score whose joint terms were refused."""
    orientation = _current_orientation(row)
    witness = row.get("scoring_validation") or {}
    counts, flags = witness.get("counts"), witness.get("source_formula_flags")
    if (orientation is None or witness.get("checked") is not False
            or not isinstance(counts, dict) or not isinstance(flags, dict)
            or any(type(n) is not int or n < 0 for n in (*counts.values(), *flags.values()))):
        return False
    unsupported = counts.get("unsupported_weight", 0)
    total, matched = witness.get("variants_total"), witness.get("variants_matched")
    if (not unsupported or not any(flags.get(flag, 0) for flag in JOINT_FLAGS)
            or type(total) is not int or type(matched) is not int or not 0 <= matched <= total - unsupported
            or row.get("variants_total") != total or row.get("variants_matched") != matched
            or witness.get("absent_positions_imputed") != 0
            or counts.get("strand_ambiguous", 0) != orientation["unresolved_rows"]
            or sum(counts.values()) != total or number(row.get("score")) is None):
        return False
    # Receipts made before the separate counter was introduced can only be
    # recovered for identical, independently audited single-flag sources.
    recorded = witness.get("unsupported_formula_rows")
    if recorded is None:
        from .pgs_reference_revision import model
        review = model(row.get("pgs_id")).get("formula_review") or {}
        if (review.get("source_sha256") != witness["model_sha256"] or review.get("source_rows") != total
                or review.get("active_flags") != flags or len(flags) != 1):
            return False
        recorded = sum(flags.get(flag, 0) for flag in JOINT_FLAGS)
    return (type(recorded) is int and recorded == unsupported
            and recorded <= sum(flags.get(flag, 0) for flag in JOINT_FLAGS))


def _incomplete_reviewed_reading(row: dict, population: str | None) -> bool:
    """Re-running an unchanged, correctly oriented partial score cannot complete its reference."""
    from .core import _read_knowledge, profile_sex
    witness = row.get("scoring_validation") or {}
    matched, total = witness.get("variants_matched"), witness.get("variants_total")
    if not (witness.get("checked") is True and type(matched) is int and type(total) is int and matched < total):
        return False
    return any(ref.get("pgs_id") == row.get("pgs_id") and ref.get("applies_to_sex")
               and ref["applies_to_sex"] == profile_sex() and ref.get("population") == population
               and not ref.get("review_required") and ref.get("minimum_called_positions") == total
               and ref.get("orientation_signature") == (witness.get("allele_orientation") or {}).get("review_signature")
               and (ref.get("model_sha256_by_build") or {}).get(row.get("genome_build")) == witness.get("model_sha256")
               for ref in _read_knowledge("prs_references.json").get("references", ()))


def recalculation_status(rows: list, population: str | None = None) -> dict:
    """Keep source review and a useful new computation separate for each trait."""
    from .pgs_reference import has_independent_reference, superseded_scale
    from .pgs_reference_revision import issue as revision_issue
    pending, refresh = [], []
    reason = "reference_superseded"
    for row in rows:
        if not row.get("pgs_id"):
            continue
        models = [row]
        primary = row.get("primary_model")
        if (row.get("model_selection") == "reviewed_alternative" and isinstance(primary, dict)
                and isinstance(primary.get("scoring_validation"), dict)):
            models.append(primary)
        comparisons = row.get("models")
        if isinstance(comparisons, dict):
            models.extend(model for key in ("comparison_rows", "refused_rows") for model in (comparisons.get(key) or [])
                          if isinstance(model, dict) and model.get("pgs_id"))
        needs_review = needs_refresh = False
        for model in models:
            group = model.get("reference_panel_ancestry") or population
            witness = model.get("scoring_validation")
            digest = witness.get("model_sha256") if isinstance(witness, dict) else None
            candidate = dict(model, reference_panel_ancestry=group)
            if source_conflict(model):
                needs_review = True
                continue
            if requires_product_score(model):
                # The formula is implemented; an exact independent scale is
                # required before a recomputation can restore a percentile.
                from .pgs_reference import has_product_reference
                if has_product_reference(candidate):
                    needs_refresh = True
                    reason = "scoring_unverified"
                else:
                    needs_review = True
                continue
            if product_model(model.get("pgs_id"), model.get("model_weight_type")):
                from .pgs_reference import has_product_reference, product_receipt_valid
                if not product_receipt_valid(model, group):
                    if has_product_reference(candidate):
                        needs_refresh = True
                        reason = "reference_superseded"
                    else:
                        needs_review = True
                    continue
            revision = revision_issue(model)
            attempt = model.get("reference_manifest_attempt")
            attempt = attempt if isinstance(attempt, dict) else {}
            exact = witness.get("matched_reference") if isinstance(witness, dict) else None
            exact = exact if isinstance(exact, dict) else None
            if attempt.get("status") in ("source_mismatch", "build_mismatch") or (exact or {}).get("sex_ploidy_unverified"):
                needs_review = True
                continue
            from .pgs_reference_revision import model as reference_model, release as reference_release
            if attempt.get("status") == "unavailable":
                # The same unsuccessful public-file check must not trigger a
                # new panel calculation after every application upgrade.
                # A new reference revision or scoring rule warrants a retry;
                # the explicit Recalculate action can also retry availability.
                changed = attempt.get("revision") != reference_release().get("_meta", {}).get("reference_revision")
                if changed or _current_orientation(model) is None:
                    needs_refresh = True
                    reason = "reference_revision_changed"
                else:
                    needs_review = True
                continue
            publication = reference_model(model.get("pgs_id")).get("manifest")
            if attempt.get("status") == "formula_mismatch":
                changed = attempt.get("revision") != reference_release().get("_meta", {}).get("reference_revision")
                independent = group is not None and has_independent_reference(
                    model.get("pgs_id"), model.get("genome_build"), group, digest)
                reviewed_formula = reference_model(model.get("pgs_id")).get("formula_review") or {}
                supported = reviewed_formula.get("reference_compatible") is True
                if changed or independent or supported:
                    needs_refresh = True
                    reason = "reference_revision_changed"
                else:
                    needs_review = True
                continue
            if (publication and not exact and attempt.get("revision") != reference_release().get("_meta", {}).get("reference_revision")
                    and not (group is not None and has_independent_reference(model.get("pgs_id"), model.get("genome_build"), group, digest))):
                needs_refresh = True
                reason = "reference_revision_changed"
            if revision == "reference_quality_excluded":
                if group is not None and has_independent_reference(
                        model.get("pgs_id"), model.get("genome_build"), group, digest):
                    needs_refresh = True
                    reason = "reference_superseded"
                else:
                    needs_review = True
                continue
            orientation = _current_orientation(model)
            if orientation and orientation["unresolved_rows"]:
                needs_review = True
            elif orientation is None or model["scoring_validation"].get("checked") is not True:
                needs_refresh = True
                reason = "scoring_unverified"
            elif superseded_scale(model, group):
                if not _incomplete_reviewed_reading(model, group):
                    needs_refresh = True
            elif revision == "reference_revision_changed":
                needs_refresh = True
                reason = "reference_revision_changed"
            elif reference_coverage_issue(model) or revision == "reference_coverage_invalid":
                needs_review = True
        if needs_review:
            pending.append(row)
        if needs_refresh:
            refresh.append(row)
    return {"required": bool(refresh), "traits": len(refresh), "reason": reason if refresh else None,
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
             expected_ancestry: str | None = None, stored: bool = False) -> dict:
    """Return a copy; withdraw unverified percentiles without erasing their history.

    Only empirical reference calibration with recorded, checked parameters is
    admitted. Theoretical and AUROC fallbacks remain diagnostic until a separate
    validated policy exists. Unknown provenance is an unknown result, not zero.
    """
    out = dict(row)
    reasons = []
    out.pop("reference_coverage_issue", None)
    from .pgs_reference_revision import issue as revision_issue
    revised = revision_issue(row)
    if revised and revised != "reference_coverage_invalid":
        reasons.append(revised)
    issue = reference_coverage_issue(row)
    if issue:
        out["reference_coverage_issue"] = issue
        reasons.append("reference_coverage_invalid")
    elif revised == "reference_coverage_invalid":
        reasons.append(revised)
    attempt = row.get("reference_manifest_attempt")
    attempt = attempt if isinstance(attempt, dict) else {}
    scoring = row.get("scoring_validation")
    exact = scoring.get("matched_reference") if isinstance(scoring, dict) else None
    exact = exact if isinstance(exact, dict) else {}
    if attempt.get("status") in ("unavailable", "source_mismatch", "build_mismatch", "formula_mismatch"):
        attempt_reason = "reference_manifest_" + attempt["status"]
        if attempt_reason not in reasons:
            reasons.append(attempt_reason)
    elif exact.get("sex_ploidy_unverified"):
        reasons.append("reference_sex_ploidy_unverified")
    orientation = _current_orientation(row)
    from .pgs_reference import independent_receipt, superseded_scale
    population = expected_ancestry or row.get("reference_panel_ancestry")
    # A checked allele sum alone cannot certify a generic additive reference
    # for inheritance-specific or per-genotype formulae, including on demand.
    if isinstance(scoring, dict) and (scoring.get("source_formula_flags") or scoring.get("score_formula") == DOSAGE_FORMULA):
        from .pgs_reference_revision import matched_reference
        if (not matched_reference(row) and not independent_receipt(row, population)
                and "reference_manifest_formula_mismatch" not in reasons):
            reasons.append("reference_manifest_formula_mismatch")
    if superseded_scale(row, population):
        reasons.append("reference_needs_full_reading" if _incomplete_reviewed_reading(row, population)
                       else "reference_superseded")
    conflict = source_conflict(row)
    out.pop("source_conflict", None)
    if conflict:
        out["source_conflict"] = conflict
        reasons.append(conflict)
    if requires_product_score(row):
        reasons.append("multiplicative_model")
    elif product_model(row.get("pgs_id"), row.get("model_weight_type")):
        from .pgs_reference import product_receipt_valid
        if not product_receipt_valid(row, population):
            reasons.append("multiplicative_model")
    elif orientation and orientation["unresolved_rows"]:
        reasons.append("allele_orientation_unresolved")
    elif orientation is None or row["scoring_validation"].get("checked") is not True:
        reasons.append("scoring_unverified")
    elif orientation["requires_matched_reference"] and "reference_needs_full_reading" not in reasons:
        # A scale generated from unflipped letters can have plausible moments
        # while ranking a different sum, even for an invariant personal call.
        ref = row.get("reference_validation") or {}
        from .pgs_reference_revision import matched_reference
        if not matched_reference(row) and (not isinstance(ref, dict) or ref.get("kind") != "independent_called_reference"
                or ref.get("model_sha256") != row["scoring_validation"]["model_sha256"]
                or not row.get("model_original_build")
                or ref.get("orientation_signature") != orientation["review_signature"]
                or (ref.get("reference_coordinate_build") != row["model_original_build"]
                    and not independent_receipt(row, population))):
            reasons.append("reference_orientation_unverified")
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
        from .pgs_reference import HISTOGRAM_ESTIMATION, independent_receipt
        receipt = row.get("reference_validation") or {}
        if isinstance(receipt, dict) and receipt.get("estimation") == HISTOGRAM_ESTIMATION:
            current = independent_receipt(row, population)
            if not current:
                reasons.append("reference_not_checked")
            else:
                expected_p = current["percentile"]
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
        if witness.get("missing_contribution_stable") is False:
            reasons.append("reference_missing_contribution")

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
        if row.get("percentile") is not None and (stored or (not conflict and "reference_orientation_unverified" not in reasons)):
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


def model_agreement(row: dict, population: str | None, *, equivalent_outcomes=False) -> dict | None:
    """Compare checked ranks from one sample, coordinate build and reference population."""
    models = row.get("models")
    alternatives = models.get("comparison_rows") if isinstance(models, dict) else None
    witness = row.get("scoring_validation") or {}
    sample = witness.get("input_sha256")
    build = row.get("genome_build")
    if not population or not sample or not build or not isinstance(alternatives, list):
        return None
    ranks: dict[str, float] = {}
    outcomes = set()
    for model in alternatives:
        if (not isinstance(model, dict) or not model.get("pgs_id")
                or (model.get("scoring_validation") or {}).get("input_sha256") != sample
                or not validate(model, expected_build=build, expected_ancestry=population)["reliable"]):
            continue
        pid, rank = model["pgs_id"], model["percentile"]
        if pid in ranks and ranks[pid] != rank:
            return None
        ranks[pid] = rank
        if model.get("model_trait_id"):
            outcomes.add(model["model_trait_id"].replace(":", "_"))
    if len(ranks) < 2:
        return None
    from .core import _read_knowledge
    reviews = [review for review in _read_knowledge("prs_models.json").get("comparison_reviews", [])
               if set(review["models"]).issubset(ranks)]
    ordered = sorted(ranks, key=ranks.__getitem__)
    low, high = ranks[ordered[0]], ranks[ordered[-1]]
    reviewed_as_one = any(set(review["models"]) == set(ranks) and not review["distinct_outcomes"]
                          for review in reviews)
    if any(review["distinct_outcomes"] for review in reviews) or (len(outcomes) > 1 and not (reviewed_as_one or equivalent_outcomes)):
        status = "distinct_outcomes"
    elif low <= 20 and high >= 80:
        status = "opposite_tails"
    elif low <= 20 < high or low < 80 <= high:
        status = "different_bands"
    elif low < 50 < high:
        status = "across_median"
    else:
        status = "same_band"
    from .i18n import t
    withheld = {"distinct_outcomes": "separate_outcomes", "opposite_tails": "no_common_rank",
                "different_bands": "no_common_rank"}
    label = t("prs.comparison." + withheld[status]) if status in withheld else None
    return {"status": status, "population": population, "withheld_label": label, "reviews": reviews, "models": [
        {"pgs_id": pid, "percentile": ranks[pid]} for pid in ordered]}


def scientific_selection(pin, population):
    """Use the reviewed population-specific role, while retaining every model ID."""
    review = pin.get("scientific_review") or {}
    research = list(review.get("research", []))
    excluded = set(review.get("population_research", {}).get(population, []))
    main = [pid for pid in review.get("main", []) if pid not in excluded]
    research.extend(pid for pid in review.get("main", []) if pid in excluded and pid not in research)
    return main, research


def _model_families(review, planned):
    """Group explicitly reviewed proportional score definitions, preserving order."""
    family_by_id = {pid: family for family in review.get("model_families", []) for pid in family["models"]}
    groups = {}
    for pid in planned:
        family = family_by_id.get(pid)
        key = family["models"][0] if family else pid
        groups.setdefault(key, []).append(pid)
    return list(groups.values()), family_by_id


def reviewed_model_range(row, pin, population):
    """Project only preselected, outcome-matched ranks from the same input.

    Models outside the scientific selection keep their independent results and
    never contribute to the range or an automatic high-rank flag.
    """
    from .i18n import t
    review = pin.get("scientific_review")
    if not review or not population:
        return None, None
    expected = review["outcomes"]
    alternatives = {a["pgs_id"]: a for a in pin.get("alternatives", [])}
    selected_main, selected_research = scientific_selection(pin, population)
    planned = [pid for pid in selected_main if pid == pin["pgs_id"] or
               population in alternatives.get(pid, {}).get("populations", [])]
    policy = pin.get("panel_policy", {})
    if policy.get("male_model"):
        # The male and general-population waist models have different outcomes.
        planned = [row["pgs_id"]] if row.get("pgs_id") in expected else []
    witness = row.get("scoring_validation") or {}
    digest, build = witness.get("input_sha256"), row.get("genome_build")
    models = row.get("models") or {}
    candidates = [row, *(models.get("comparison_rows") or []), *(models.get("refused_rows") or [])]
    candidates_by_id = {candidate.get("pgs_id"): candidate for candidate in candidates if digest and build and isinstance(candidate, dict)
                        and (candidate.get("scoring_validation") or {}).get("input_sha256") == digest
                        and candidate.get("genome_build") == build}
    primary = row.get("pgs_id")
    if primary not in {pin["pgs_id"], *alternatives}:
        return None, None
    if primary in planned and not any(
            isinstance(candidate, dict) and candidate.get("model_trait_id") for candidate in candidates):
        return None, None
    checked = {}
    conflicts = set()
    for candidate in candidates:
        if not isinstance(candidate, dict) or not digest or not build or not population:
            continue
        pid = candidate.get("pgs_id")
        if (not pid or candidate.get("genome_build") != build or
                (candidate.get("scoring_validation") or {}).get("input_sha256") != digest or
                not validate(candidate, expected_build=build, expected_ancestry=population)["reliable"]):
            continue
        if pid in checked and checked[pid]["percentile"] != candidate["percentile"]:
            conflicts.add(pid)
        checked[pid] = candidate
    for pid in conflicts:
        checked.pop(pid, None)
    groups, family_by_id = _model_families(review, planned)
    main = []
    representatives = {}
    family_conflicts = set()
    for group in groups:
        eligible = [checked[pid] for pid in group if pid in checked and
                    model_matches_outcome(checked[pid], expected[pid])]
        # Proportional weights should give the same standardized percentile on
        # the same population reference. A disagreement is itself a review item.
        if eligible and max(m["percentile"] for m in eligible) - min(m["percentile"] for m in eligible) > 0.1:
            family_conflicts.update(group)
            eligible = []
        representative = eligible[0]["pgs_id"] if eligible else group[0]
        representatives.update({pid: representative for pid in group})
        if eligible:
            main.append(eligible[0])
    # Older saved reports can identify a verified primary model without the
    # header's phenotype identifier. Keep its individual rank, but never
    # combine it with other models until that identifier has been checked.
    if not main and primary in planned and primary in checked and not row.get("model_trait_id"):
        main = [checked[primary]]
    agreement = model_agreement(dict(row, models={"comparison_rows": main}), population,
                                equivalent_outcomes=review.get("equivalent_outcomes") is True)
    ranks = [model["percentile"] for model in main]
    separate = bool(agreement and agreement["status"] == "distinct_outcomes")
    minimum = min(ranks) if ranks and not separate else None
    maximum = max(ranks) if ranks and not separate else None
    status = agreement["status"] if agreement else "single" if ranks else "unavailable"
    label = (t("prs.range.span", low=percentile_label(minimum), high=percentile_label(maximum))
             if minimum is not None and len(ranks) >= 2 else
             percentile_label(minimum) if minimum is not None else t("prs.range." + status))
    from .core import _read_knowledge
    evidence = _read_knowledge("pgs_population_evidence.json").get("models", {})
    catalogue = _read_knowledge("prs_traits.json")
    trait = next((entry for entry in catalogue.get("traits", [])
                  if entry.get("term") == row.get("term")), {})
    def item(pid, role):
        model = checked.get(pid)
        record = evidence.get(pid, {})
        publication = record.get("publication", {})
        tier = (trait.get("model_evidence") or {}).get(pid, {}).get(
            "evidence", trait.get("evidence", "research") if pid == pin["pgs_id"] else "research")
        population_evaluations = [evaluation for evaluation in record.get("evaluation", [])
                                  if population in evaluation.get("groups", [])]
        evaluations = [evaluation for evaluation in population_evaluations
                       if evaluation.get("outcome_scope", "same_outcome") == "same_outcome"]
        from .pgs_subset_reference import displayed as subset_displayed
        subset = subset_displayed(candidates_by_id.get(pid, {}), population) if pid in candidates_by_id else None
        return {"pgs_id": pid, "role": role, "percentile": model.get("percentile") if model else None,
                **({"subset_research": subset} if subset else {}),
                "reference_panel": model.get("reference_panel") if model else None,
                "population": population, "outcome": expected.get(pid) or
                (model or {}).get("model_trait_id") or alternatives.get(pid, {}).get("trait_id"),
                "source": f"https://www.pgscatalog.org/score/{pid}/", "publication": publication,
                "evidence": tier, "evidence_label": catalogue.get("_meta", {}).get("evidence_tiers", {}).get(tier, {}).get("label", tier),
                "evidence_review": record.get("review_status"), "checked_on": record.get("checked_on"),
                "evaluation_count": len(evaluations),
                "related_evaluation_count": len(population_evaluations) - len(evaluations),
                "evaluations": [{key: evaluation[key] for key in ("id", "sample_size", "outcome", "publication", "metrics", "reported_metrics", "covariates", "independence", "outcome_scope") if key in evaluation}
                                for evaluation in evaluations[:2]],
                "reason": (review.get("research_reason") or {}).get(pid, {}).get("reason")}
    research = [pid for pid in selected_research if pid == pin["pgs_id"] or
                population in alternatives.get(pid, {}).get("populations", [])]
    # A verified reading of an old or research-only model is still available,
    # even when every main-model result is withheld.
    records = []
    accepted = {model["pgs_id"] for model in main}
    for pid in planned:
        representative = representatives.get(pid, pid)
        record = item(pid, "main" if pid == representative else "research")
        if pid in family_by_id:
            record["model_family"] = family_by_id[pid]["models"][0]
            record["family_representative"] = representative
            record["reason"] = (t("prs.range.family_conflict") if pid in family_conflicts else
                                family_by_id[pid].get("reason"))
        if record["role"] == "main" and pid not in accepted:
            record["percentile"] = None
        records.append(record)
    records.extend(item(pid, "research") for pid in research)
    publication_count = len({record["publication"].get("doi") or record["publication"].get("id")
                             for record in records if record["pgs_id"] in accepted and
                             (record["publication"].get("doi") or record["publication"].get("id"))})
    result = {"status": status, "planned": len(groups), "available": len(main),
              "min": minimum, "max": maximum, "label": label, "population": population,
              "models": records, "reviewed_on": review["reviewed_on"],
              "publication_count": publication_count,
              "note": t("prs.range.single" if len(main) == 1 else "prs.range.unavailable" if not main else "prs.range.definition"),
              "count_label": t("prs.range.count", available=len(main), planned=len(groups)) +
              (" · " + t("prs.range.publications", count=publication_count) if publication_count else "")}
    return result, agreement


def panel_result(row: dict) -> dict | None:
    """One patient-facing projection; keep the complete review in the original report."""
    from .i18n import t

    region = row.get("model_range") or {}
    agreement = row.get("model_agreement") or {}
    matched = row.get("matched_estimate") or {}
    primary = row.get("pgs_id")
    current = bool(row.get("reliable") and number(row.get("percentile")) is not None
                   and not row.get("panel_paused") and row.get("outcome_matches_trait") is not False)
    if region:
        models = [{k: v for k, v in m.items() if k not in ("reason", "exclusion_kind", "family_representative", "model_family")}
                  for m in region.get("models", []) if m.get("role") == "main"
                  and number(m.get("percentile")) is not None]
    elif current or agreement.get("models"):
        levels = {m.get("pgs_id"): m for m in row.get("patient_models", [])}
        paused = {m.get("pgs_id") for m in row.get("paused_models", [])}
        models = [{**levels.get(m["pgs_id"], {}), **m} for m in agreement.get("models", [])
                  if number(m.get("percentile")) is not None and m.get("pgs_id") not in paused]
        if not models and current:
            models = [{"pgs_id": primary, "percentile": row["percentile"],
                       "evidence": row.get("evidence"), "evidence_label": row.get("evidence_label")}]
    else:
        models = []
    subset = bool(row.get("research_only") and matched.get("label") and number(matched.get("rank")) is not None)
    if not models and not subset:
        return None

    result = {key: row[key] for key in (
        "term", "label", "category", "research_only", "evidence", "evidence_label",
        "panel_summary", "effect_size", "component_model", "model_outcome",
        "outcome_matches_trait") if key in row}
    ids = {m["pgs_id"] for m in models}
    primary_in_view = current and primary in ids
    result.update(pgs_id=primary if primary_in_view or subset else models[0]["pgs_id"],
                  reliable=primary_in_view, percentile=row.get("percentile") if primary_in_view else None,
                  patient_models=models)
    if subset:
        result["matched_estimate"] = matched
        if not models:
            result["patient_models"] = [{"pgs_id": primary, "evidence": row.get("evidence"),
                                         "evidence_label": row.get("evidence_label")}]
    if region and models:
        visible_range = {key: region[key] for key in ("status", "min", "max", "label", "population",
                         "reviewed_on", "publication_count") if key in region}
        visible_range.update(models=models, planned=len(models), available=len(models),
                             count_label=t("prs.range.results_count", count=len(models)),
                             note=t("prs.range.definition") if len(models) > 1 else "")
        if region.get("publication_count"):
            visible_range["count_label"] += " · " + t("prs.range.publications", count=region["publication_count"])
        result["model_range"] = visible_range
    if agreement and models:
        result["model_agreement"] = dict(agreement, models=[m for m in agreement.get("models", [])
                                                            if m.get("pgs_id") in ids])
    if primary_in_view:
        for key in ("compare_primary", "reading", "stability", "informativeness", "model_applicability",
                    "reference_panel", "reference_panel_ancestry", "percentile_method",
                    "reference_validation", "calibration", "reliability_note", "calibration_note",
                    "model_outcome", "reading_note", "reference_note", "measure", "measurement_note",
                    "measure_label", "weight_mass_coverage", "variants_total", "variants_matched"):
            if key in row:
                result[key] = row[key]
        if result.get("compare_primary") not in ids:
            result.pop("compare_primary", None)
    else:
        result.pop("panel_summary", None)
        result.pop("effect_size", None)
    return result


def patient_panel(report: dict) -> dict:
    """Only applicable estimates, including independently verified discordant ranks."""
    categories = []
    by_term = {}
    for category in report.get("categories", []):
        rows = [view for row in category.get("traits", []) if (view := panel_result(row)) is not None]
        if rows:
            categories.append({"category": category["category"], "traits": rows})
            by_term.update({row.get("term", row.get("label")): row for row in rows})
    high = [by_term[key] for row in report.get("high", [])
            if (key := row.get("term", row.get("label"))) in by_term]
    research = [view for row in report.get("research_traits", [])
                if (view := panel_result(row)) is not None]
    stats = dict(report.get("stats") or {})
    stats.update(total=len(by_term), calculated_models=sum(len(row["patient_models"]) for row in by_term.values()),
                 reliable=sum(row["reliable"] for row in by_term.values()), high=len(high))
    stats.pop("using_alternative", None)
    return {"categories": categories, "high": high, "research_traits": research, "stats": stats}


def displayed_rank(row):
    """One presentation for the panel, systems and the physician's brief."""
    from .i18n import t
    model_range = row.get("model_range") or {}
    if model_range:
        return model_range["label"]
    return ((row.get("model_agreement") or {}).get("withheld_label") or
            (row.get("saved_result") or {}).get("label") or
            (percentile_label(row.get("percentile")) if row.get("reliable") else t("web.prs.unverified")))


def agreement_note(agreement: dict | None) -> str | None:
    from .i18n import t
    if not agreement or agreement["status"] == "same_band":
        return None
    models = agreement["models"]
    low, high = models[0], models[-1]
    key = "opposite" if agreement["status"] == "across_median" else agreement["status"]
    note = t("prs.comparison." + key, low_id=low["pgs_id"], low=percentile_label(low["percentile"]),
             high_id=high["pgs_id"], high=percentile_label(high["percentile"]),
             population=agreement["population"])
    return " ".join([note, *(review["note"] for review in agreement["reviews"])])


def refusal_note(row: dict) -> str:
    """Explain independent blockers from the validated row in the reader's language."""
    from .core import _read_knowledge
    from .i18n import t
    reasons = (row.get("calibration") or {}).get("reasons") or []
    reading = row.get("reading") or {}
    witness = row.get("scoring_validation")
    witness = witness if isinstance(witness, dict) else {}
    pid = row.get("pgs_id")
    review = _read_knowledge("prs_references.json").get("reviewed_limitations", {}).get(pid, {})
    notes = []
    if "scoring_unverified" in reasons and not witness:
        notes.append(t("prs.validation.withdrawn"))
    if isinstance(pid, str) and review and review.get(row.get("genome_build")) == witness.get("model_sha256") and witness.get("model_sha256"):
        notes.append(t("prs.blocker." + pid))
    scale = {"method_unknown", "method_unsupported", "reference_parameters_missing",
             "reference_identity_missing", "reference_not_checked"}
    for reason in reasons:
        if reason in scale or reason == "percentile_missing":
            continue
        if reason == "allele_orientation_unresolved":
            count = (witness.get("allele_orientation") or {}).get("unresolved_rows")
            if count:
                notes.append(t("prs.blocker.orientation", count=count))
                continue
        if reason == "reference_coverage_invalid" and row.get("reference_coverage_issue"):
            issue = row["reference_coverage_issue"]
            notes.append(t("prs.blocker.reference_counts", matched=issue["matched"], total=issue["total"]))
            continue
        if reason == "reference_missing_contribution":
            bounds = (row.get("reference_validation") or {}).get("missing_percentile_bounds")
            if isinstance(bounds, list) and len(bounds) == 2 and all(number(x) is not None for x in bounds):
                notes.append(t("prs.validation.reference_missing_range", low=percentile_label(bounds[0]), high=percentile_label(bounds[1])))
                continue
        notes.append(t("prs.validation." + reason))
    if scale.intersection(reasons):
        scale_only = (not notes and reading.get("sufficient") and (row.get("build_validation") or {}).get("valid")
                      and set(reasons) <= scale | {"percentile_missing"})
        notes.append(t("prs.validation.calibration_only" if scale_only else "prs.blocker.scale"))
    weight = number(row.get("weight_mass_coverage"))
    matched, total = row.get("variants_matched"), row.get("variants_total")
    if weight is not None and type(matched) is int and type(total) is int:
        notes.append(t("prs.blocker.reading", matched=matched, total=total, weight=f"{100 * weight:.2f}"))
        if reading.get("sufficient") is False:
            notes.append(t("prs.blocker.threshold"))
    if not notes or (not reasons and reading.get("sufficient") is not False):
        notes.append(t("prs.compare.insufficient"))
    return " ".join(notes)


def panel_input(row: dict, policy: dict, sex: str | None, population: str | None) -> dict:
    """Select a checked row for this profile without borrowing another model's metadata."""
    male = policy.get("male_model")
    component = policy.get("component_model")
    pid = row.get("pgs_id")
    if not male and (not component or pid != component):
        return row
    if male:
        preferred = male if sex == "male" else policy["general_model"]
    else:
        preferred = policy["direction_models"][0]
    models = dict(row.get("models") or {})
    candidates = models.get("comparison_rows") or []
    if male and sex != "male":
        # Aggregate spread can include a score inapplicable to this profile.
        models.pop("spread_pp", None)
        models.pop("percentiles", None)
        for key in ("comparison_rows", "refused_rows"):
            models[key] = [r for r in models.get(key) or [] if r.get("pgs_id") != male]
        models["pgs_ids"] = [i for i in models.get("pgs_ids") or [] if i != male]
    if pid == preferred:
        return dict(row, models=models)
    base = {k: row[k] for k in ("term", "label", "category") if k in row}
    digest = (row.get("scoring_validation") or {}).get("input_sha256")
    for candidate in candidates:
        if (candidate.get("pgs_id") == preferred and digest and population and row.get("genome_build")
                and (candidate.get("scoring_validation") or {}).get("input_sha256") == digest
                and validate(candidate, expected_build=row["genome_build"], expected_ancestry=population)["reliable"]):
            return dict(candidate, **base, models=models)
    return dict(base, pgs_id=preferred, models=models)


def _panel_agreement(row, agreement, policy):
    from .i18n import t
    if not row.get("reliable") or not agreement:
        return
    pid = row.get("pgs_id")
    ranks = {m["pgs_id"]: m["percentile"] for m in agreement["models"]}
    if pid not in ranks or ranks[pid] != row.get("percentile"):
        return
    if pid == policy.get("male_model") and set(ranks) == {pid, policy["general_model"]}:
        agreement["withheld_label"] = None
        row["panel_summary"] = t("prs.panel.male_waist")
        return
    allowed = set(policy.get("direction_models", []))
    if pid not in allowed or set(ranks) - allowed - {policy.get("component_model")}:
        return
    if agreement["status"] in ("opposite_tails", "across_median", "distinct_outcomes"):
        return
    values = [v for k, v in ranks.items() if k in allowed]
    direction = "above" if min(values) > 50 else "below" if max(values) < 50 else None
    if direction:
        agreement["withheld_label"] = None
        row["panel_summary"] = t("prs.panel.relative_" + direction)
        if policy.get("component_model") in ranks:
            row["component_model"] = policy["component_model"]


def annotate_model_comparisons(tr: dict, population: str | None, policy: dict | None = None) -> None:
    """Attach the verified comparisons and the withdrawal reasons to a current result."""
    from .i18n import t
    from .core import _read_knowledge
    pin = _read_knowledge("prs_models.json").get("models", {}).get(tr.get("term"), {})
    model_range, agreement = reviewed_model_range(tr, pin, population)
    if model_range is not None:
        tr["model_range"] = model_range
        selected = {item["pgs_id"] for item in model_range["models"]
                    if item["role"] == "main" and item["percentile"] is not None}
        if tr.get("pgs_id") not in selected:
            tr.update(percentile=None, percentile_reliable=False, reliable=False)
            tr.pop("model_selection_note", None)
    else:
        agreement = model_agreement(tr, population)
    if agreement:
        if model_range is None:
            _panel_agreement(tr, agreement, policy or {})
        if tr.get("term") == "abdominal aortic aneurysm" and agreement["status"] == "opposite_tails":
            ranks = [model["percentile"] for model in agreement["models"]]
            two_high = len(ranks) == 3 and sum(rank >= 80 for rank in ranks) == 2
            key = "prs.comparison.aaa_two_high" if two_high else "prs.comparison.aaa_opposing"
            group = t("prs.applicability.group." + population) if population in {"EUR", "AFR", "EAS", "SAS", "AMR"} else population
            agreement["patient_note"] = t(key, group=group)
        tr["model_agreement"] = agreement
        if agreement["withheld_label"]:
            tr.update(percentile=None, percentile_reliable=False, reliable=False)
            tr.pop("saved_result", None)
            tr.pop("model_selection_note", None)
    attempted = tr.get("alternative_attempts")
    models = tr.get("models")
    blockers = []
    refused = {}
    if isinstance(models, dict):
        for item in models.get("refused_rows") or ():
            if not isinstance(item, dict) or not item.get("pgs_id") or item.get("pgs_id") == tr.get("pgs_id"):
                continue
            input_digest = (tr.get("scoring_validation") or {}).get("input_sha256")
            if (not input_digest or (item.get("scoring_validation") or {}).get("input_sha256") != input_digest
                    or item.get("genome_build") != tr.get("genome_build")):
                continue
            checked = validate(item, expected_ancestry=population)
            if not checked["reliable"]:
                refused[item["pgs_id"]] = checked
                blockers.append({"pgs_id": item["pgs_id"], "note": refusal_note(checked)})
    if isinstance(attempted, dict):
        operational = {"model_unavailable", "trait_mismatch", "calculation_unavailable"}
        for pid, codes in attempted.items():
            if isinstance(codes, list) and pid != tr.get("pgs_id"):
                notes = [t("prs.blocker." + code) for code in codes if isinstance(code, str) and code in operational]
                if notes:
                    blockers.append({"pgs_id": pid, "note": " ".join(notes)})
    if tr.get("model_selection_note") and isinstance(tr.get("primary_model"), dict):
        blockers = [b for b in blockers if b["pgs_id"] != tr["primary_model"].get("pgs_id")]
    candidates = models.get("pgs_ids") if isinstance(models, dict) else None
    compared_ids = set(attempted) if isinstance(attempted, dict) else set()
    if isinstance(candidates, list):
        compared_ids.update(pid for pid in candidates if isinstance(pid, str))
    detailed = {b["pgs_id"]: b["note"] for b in blockers}
    withdrawn = []
    primary = tr.get("primary_model")
    if tr.get("model_selection_note") and isinstance(primary, dict):
        compared_ids.discard(primary.get("pgs_id"))
    for pid in sorted(compared_ids - {tr.get("pgs_id")}):
        reason = source_conflict({"pgs_id": pid})
        if reason:
            withdrawn.append({"pgs_id": pid, "reason": reason, "note": detailed.pop(pid, None) or t("prs.validation." + reason)})
    if withdrawn:
        tr["withdrawn_comparisons"] = withdrawn
    tr.pop("comparison_blockers", None)
    if detailed:
        tr["comparison_blockers"] = [{"pgs_id": pid, "note": note} for pid, note in detailed.items()]
    if model_range is not None:
        reasons = {**detailed, **{item["pgs_id"]: item["note"] for item in withdrawn}}
        for item in model_range["models"]:
            if item["percentile"] is None and not item.get("reason"):
                pid = item["pgs_id"]
                item["reason"] = reasons.get(pid) or (refusal_note(tr) if pid == tr.get("pgs_id") else t("prs.range.pending"))
        excluded = {"model": 0, "reading": 0, "pending": 0}
        for item in model_range["models"]:
            if item["role"] != "main" or item["percentile"] is not None:
                continue
            pid = item["pgs_id"]
            checked_model = tr if pid == tr.get("pgs_id") else refused.get(pid)
            codes = (checked_model.get("calibration") or {}).get("reasons", []) if checked_model else []
            model_blockers = {"allele_orientation_unresolved", "reference_orientation_unverified",
                              "reference_coverage_invalid", "multiplicative_model",
                              "reference_manifest_formula_mismatch", "calibration_inconsistent"}
            if conflict := source_conflict({"pgs_id": pid}):
                kind = "model"
                if item["reason"] == t("prs.range.pending"):
                    item["reason"] = t("prs.validation." + conflict)
            elif item.get("model_family") or model_blockers.intersection(codes):
                kind = "model"
            elif checked_model and (checked_model.get("reading") or {}).get("sufficient") is False:
                kind = "reading"
            else:
                kind = "model" if checked_model or pid in detailed else "pending"
            item["exclusion_kind"] = kind
            excluded[kind] += 1
        if sum(excluded.values()):
            why = "; ".join(t("prs.range.excluded." + kind, count=count)
                            for kind, count in excluded.items() if count)
            model_range["excluded"] = excluded
            model_range["exclusion_label"] = t("prs.range.excluded", count=sum(excluded.values()), reasons=why)
    comparison = agreement_note(agreement)
    if comparison:
        tr["model_comparison_note"] = comparison


def annotate_model_history(row):
    from .i18n import t
    current = {item["pgs_id"]: item["percentile"] for item in (row.get("model_agreement") or {}).get("models", [])}
    if row.get("reliable") and row.get("pgs_id"):
        current[row["pgs_id"]] = row.get("percentile")
    models = row.get("models")
    candidates = [row, *((models.get("comparison_rows") or []) if isinstance(models, dict) else [])]
    newer = {candidate.get("pgs_id"): (candidate.get("reference_validation") or {}).get("revision")
             for candidate in candidates if isinstance(candidate, dict) and candidate.get("pgs_id")}
    history = []
    prior = row.get("model_history")
    for item in prior if isinstance(prior, list) else []:
        if not isinstance(item, dict) or number(item.get("percentile")) is None or not item.get("pgs_id"):
            continue
        rank = current.get(item["pgs_id"])
        note = t("prs.history.model_current" if rank is not None else "prs.history.model_held",
                 model=item["pgs_id"], old=percentile_label(item["percentile"]), current=percentile_label(rank))
        revision = newer.get(item["pgs_id"])
        changed_reference = bool(revision and revision != item.get("reference_revision"))
        if changed_reference:
            note += " " + t("prs.history.reference_changed")
        history.append(dict(item, note=note, reference_changed=changed_reference))
    if history:
        row["model_history"] = history


def supports_high_rank(row: dict, threshold: float = 80) -> bool:
    """A trait enters the high list only when its comparable checked ranks support it."""
    rank = number(row.get("percentile"))
    if not row.get("reliable") or row.get("outcome_matches_trait") is False or rank is None or rank < threshold:
        return False
    scientific = row.get("model_range")
    if scientific is not None:
        low = number(scientific.get("min"))
        return low is not None and low >= threshold
    agreement = row.get("model_agreement") or {}
    return agreement.get("status") != "distinct_outcomes" and all(
        model["percentile"] >= threshold for model in agreement.get("models", []))


def model_comparison_note(row: dict, population: str | None) -> str | None:
    return agreement_note(model_agreement(row, population))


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
    if "reference_missing_contribution" in (row.get("calibration") or {}).get("reasons", []):
        # The diagnostic centre of a newly uncertain range was never a prior
        # displayed result. Historical snapshots have their own presentation.
        return
    if saved is not None and 0 <= saved <= 100 and not row.get("reliable"):
        conflict = source_conflict(row)
        if "reference_coverage_invalid" in (row.get("calibration") or {}).get("reasons", []):
            conflict = conflict or "reference_coverage_invalid"
        if "reference_quality_excluded" in (row.get("calibration") or {}).get("reasons", []):
            conflict = conflict or "reference_quality_excluded"
        if "reference_orientation_unverified" in (row.get("calibration") or {}).get("reasons", []):
            conflict = conflict or "reference_orientation_unverified"
        if requires_product_score(row) or conflict:
            row["saved_result"] = {"value": saved, "status": "unverified", "recalculation_required": False,
                                   "label": _t("prs.product.withdrawn"),
                                   "withdrawn": True, "note": _t("prs.validation." + (conflict or "multiplicative_model"))}
            return
        pending_orientation = not stale and orientation_unresolved(row)
        revision_changed = "reference_revision_changed" in (row.get("calibration") or {}).get("reasons", [])
        recalibrate = revision_changed or "reference_superseded" in (row.get("calibration") or {}).get("reasons", [])
        required = stale or recalibrate or (not scoring_verified(row) and not pending_orientation)
        row["saved_result"] = {"value": saved, "status": "unverified",
                               "recalculation_required": required,
                               "label": _t("prs.saved.label", value=f"{saved:g}"),
                               "note": _t("prs.validation.reference_revision_changed" if revision_changed else
                                          "prs.validation.reference_superseded" if recalibrate else
                                          "prs.validation.allele_orientation_unresolved" if pending_orientation else
                                          "prs.saved.recalculate" if required else "prs.saved.unverified")}
