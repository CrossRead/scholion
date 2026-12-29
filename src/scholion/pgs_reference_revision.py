"""Checked aggregate just-prs reference scales, independent of sidecar caches."""
from __future__ import annotations

import math
import re
from contextlib import contextmanager

from . import core


def _read_release() -> dict:
    return core._read_json(core.knowledge_path("prs_reference_release.json"))


@contextmanager
def _release_for_reading():
    # Keep one read-only registry snapshot for the lifetime of a report.
    yield _read_release()


def release() -> dict:
    scoped = core.reading_resource(_release_for_reading)
    return _read_release() if scoped is None else scoped


def model(pid: str | None) -> dict:
    return release().get("models", {}).get(pid, {})


def _upstream(row: dict) -> bool:
    receipt = row.get("reference_validation")
    if not isinstance(receipt, dict):
        return False
    return (row.get("reference_panel") == "1000g"
            and receipt.get("kind") != "independent_called_reference"
            and (receipt.get("kind") == "just_prs_reference_revision"
                 or str(receipt.get("library") or "").startswith("just-prs==")
                 or str(receipt.get("source") or "").startswith("just-prs.")))


def _coverage(record: dict) -> tuple | None:
    quality = record.get("quality")
    if not isinstance(quality, list) or len(quality) != 3:
        return None
    status, matched, total = quality
    if (status != "ok" or type(matched) is not int or type(total) is not int
            or not total or not 0.9 <= matched / total <= 1):
        return None
    return matched, total


def _curve(record: dict, row: dict, population: str | None) -> list | None:
    witness = row.get("reference_validation") or {}
    if not isinstance(witness, dict):
        return None
    sex = witness.get("reference_sex") or row.get("reference_sex")
    coding = witness.get("reference_x_coding") or row.get("reference_x_coding")
    if sex or coding:
        if record.get("sex_reference_review_required"):
            return None
        if sex not in ("all", "female", "male") or coding not in ("copies", "dosage_compensation"):
            return None
        sex_registry = core._read_json(core.knowledge_path("prs_reference_sex.json"))
        return sex_registry.get("models", {}).get(row.get("pgs_id"), {}).get(population, {}).get(f"{sex}/{coding}")
    return record.get("ordinary", {}).get(population)


def compatible_formula(row, record, exact):
    """The reference must implement the audited source formula, not just match its rows."""
    from .pgs_scoring import ADDITIVE_FORMULA, DOSAGE_FORMULA
    review = record.get("formula_review")
    formula = exact.get("score_formula")
    witness = row.get("scoring_validation") or {}
    if review:
        if review.get("reference_compatible") is not True:
            return False
        manifest = record.get("manifest") or {}
        if review.get("source_sha256") != manifest.get("scoring_source_sha256"):
            return False
        # Earlier exact additive receipts remain valid when the exact public
        # source has now been audited. A non-additive receipt always needs proof.
        expected = review.get("formula")
        if formula is None and expected == ADDITIVE_FORMULA:
            return (witness.get("score_formula") in (None, ADDITIVE_FORMULA)
                    and not witness.get("source_formula_flags"))
    else:
        expected = formula
    return (expected in (ADDITIVE_FORMULA, DOSAGE_FORMULA) and formula == expected
            and witness.get("score_formula") == expected)


def matched_reference(row: dict, record: dict | None = None) -> dict | None:
    """The personal sum and the published scale must name the same rows."""
    from .pgs_manifest import POLICY
    from .pgs_validation import number
    record = model(row.get("pgs_id")) if record is None else record
    manifest = record.get("manifest")
    witness = row.get("scoring_validation")
    if not isinstance(witness, dict):
        return None
    exact = witness.get("matched_reference")
    if not isinstance(exact, dict) or not isinstance(manifest, dict):
        return None
    build = row.get("genome_build")
    if build == "GRCh38":
        source_matches = witness.get("model_sha256") == manifest.get("scoring_source_sha256")
    elif build == "GRCh37":
        source_matches = (exact.get("reference_build") == "GRCh38" and exact.get("personal_model_sha256") == witness.get("model_sha256")
                          and bool(re.fullmatch(r"[a-f0-9]{64}", exact.get("cross_build_mapping_sha256") or "")))
    else:
        source_matches = False
    if (not compatible_formula(row, record, exact) or exact.get("policy") != POLICY or not source_matches
            or any(exact.get(k) != manifest.get(k) for k in ("sha256", "scoring_source_sha256", "scoring_file_sha256", "scores_version", "matched_rows_version"))
            or exact.get("scored_rows") != record.get("quality", [None, None])[1]
            or exact.get("manifest_records") != manifest.get("n_rows")
            or exact.get("strand_flipped") != manifest.get("variants_strand_flipped")
            or exact.get("sex_ploidy_unverified") != 0
            or exact.get("read_scored_rows") != row.get("variants_matched")
            or row.get("variants_matched") != witness.get("variants_matched")
            or row.get("variants_total") != witness.get("variants_total")
            or not re.fullmatch(r"[a-f0-9]{64}", exact.get("read_rows_sha256") or "")
            or type(exact.get("read_records")) is not int or not 0 <= exact["read_records"] <= exact["manifest_records"]):
        return None
    quality = record.get("quality")
    if not isinstance(quality, list) or len(quality) != 3:
        return None
    _, matched, total = quality
    if type(matched) is not int or type(total) is not int or not total or not 0 <= matched <= total:
        return None
    reported_rate = number(row.get("match_rate"))
    read_scored = exact.get("read_scored_rows")
    if (type(read_scored) is not int or not 0 <= read_scored <= matched
            or row.get("variants_total") != total or reported_rate is None
            or not math.isclose(reported_rate, read_scored / total, abs_tol=1e-8)
            or exact["read_records"] < read_scored or witness.get("absent_positions_imputed") != 0):
        return None
    bounds = exact.get("missing_score_bounds")
    value = number(row.get("score"))
    if (value is None or not isinstance(bounds, list) or len(bounds) != 2 or any(number(x) is None for x in bounds)
            or not bounds[0] <= value <= bounds[1]):
        return None
    return exact


def _rank_bounds(exact, mean, sd):
    bounds = [50 * math.erfc(-((value - mean) / sd) / math.sqrt(2)) for value in exact["missing_score_bounds"]]
    stable = bounds[1] <= 20 or bounds[0] > 20 and bounds[1] < 80 or bounds[0] >= 80
    return bounds, stable


def issue(row: dict) -> str | None:
    """An upstream rank remains current only with its exact checked reference."""
    receipt = row.get("reference_validation") or {}
    if (row.get("reference_panel") not in (None, "1000g") or not isinstance(receipt, dict)
            or receipt.get("kind") == "independent_called_reference"):
        return None
    data = release()
    record = data.get("models", {}).get(row.get("pgs_id"), {})
    if record.get("audit_error_codes"):
        return "reference_quality_excluded"
    if not _upstream(row) and row.get("reference_panel") != "1000g":
        return None
    if not record:
        return "reference_revision_changed"
    review = record.get("formula_review") or {}
    if review.get("reference_compatible") is False:
        return "reference_manifest_formula_mismatch"
    coverage = _coverage(record)
    if coverage is None:
        return "reference_coverage_invalid"
    exact = matched_reference(row, record)
    if exact is None or receipt.get("kind") != "just_prs_reference_revision":
        return "reference_revision_changed"
    if exact.get("reference_sex"):
        from .core import profile_sex
        if (profile_sex() != exact["reference_sex"] or receipt.get("reference_sex") != exact["reference_sex"]
                or receipt.get("reference_x_coding") != exact.get("reference_x_coding")):
            return "reference_revision_changed"
    curve = _curve(record, row, row.get("reference_panel_ancestry"))
    sex_curve = any(receipt.get(key) or row.get(key) for key in ("reference_sex", "reference_x_coding"))
    matched, total = coverage
    if (not curve or row.get("variants_total") != total
            or row.get("reference_mean") != curve[0] or row.get("reference_std") != curve[1]):
        return "reference_revision_changed"
    artifacts = data.get("artifacts", {})
    name = "1000g_distributions_by_sex.parquet" if sex_curve else "1000g_distributions.parquet"
    manifest = record["manifest"]
    bounds, stable = _rank_bounds(exact, curve[0], curve[1])
    required = {"revision": data["_meta"]["reference_revision"], "distribution_sha256": artifacts[name]["sha256"],
                "quality_sha256": artifacts["1000g_quality.parquet"]["sha256"],
                "audit_sha256": artifacts["1000g_distribution_quality_issues.parquet"]["sha256"],
                "reference_matched": matched, "reference_total": total,
                "matched_rows_sha256": manifest["sha256"], "personal_matched_rows_sha256": exact["read_rows_sha256"],
                "manifest_index_sha256": artifacts["1000g_matched_rows_index.parquet"]["sha256"],
                "scorer_commit": manifest["just_prs_commit"], "scorer_version": manifest["just_prs_version"],
                "scoring_source_sha256": manifest["scoring_source_sha256"], "scoring_file_sha256": manifest["scoring_file_sha256"],
                "cross_build_mapping_sha256": exact.get("cross_build_mapping_sha256"), "personal_model_sha256": exact.get("personal_model_sha256"),
                "scores_version": manifest["scores_version"], "matched_rows_version": manifest["matched_rows_version"],
                "missing_percentile_bounds": bounds, "missing_contribution_stable": stable}
    if exact.get("score_formula") and exact["score_formula"] != "additive_dosage_v1":
        required["score_formula"] = exact["score_formula"]
    if any(receipt.get(k) != v for k, v in required.items()):
        return "reference_revision_changed"
    return None


def calibration(row: dict, population: str) -> dict | None:
    """Calibrate a checked additive sum against the exact published population curve.

    The ordinary 1000G curve is an aggregate reference. A sex-specific curve
    needs separately verified coding and karyotype, and cannot be substituted
    just because the profile says male/female.
    """
    from .pgs_validation import number, scoring_verified
    from .pgs_scoring import product_model
    if product_model(row.get("pgs_id"), row.get("model_weight_type")):
        return None
    if not scoring_verified(row) or row.get("build_mismatch"):
        return None
    data = release()
    record = data.get("models", {}).get(row.get("pgs_id"), {})
    if record.get("audit_error_codes"):
        return None
    exact = matched_reference(row, record)
    if exact is None:
        return None
    sex = exact.get("reference_sex") if exact else None
    coding = exact.get("reference_x_coding") if exact else None
    if exact and exact.get("sex_records") and (sex not in ("male", "female") or coding != "copies"):
        return None
    if sex:
        from .core import profile_sex
        if profile_sex() != sex:
            return None
        curve = _curve(record, {"pgs_id": row.get("pgs_id"), "reference_sex": sex, "reference_x_coding": coding}, population)
    else:
        curve = record.get("ordinary", {}).get(population)
    coverage = _coverage(record)
    score = number(row.get("score"))
    build = row.get("genome_build")
    if (curve is None or coverage is None or score is None
            or build not in ("GRCh37", "GRCh38")
            or any(row.get(k) != build for k in ("detected_genome_build", "model_harmonized_build"))):
        return None
    matched, total = coverage
    if row.get("variants_total") != total:
        return None
    mean, std, n = curve[:3]
    if not math.isfinite(mean) or not math.isfinite(std) or std <= 0 or n < 100:
        return None
    mr, mass = number(row.get("match_rate")), number(row.get("weight_mass_coverage"))
    reliable = (mr is not None and mass is not None and .9 <= mr <= 1.0001 and .9 <= mass <= 1.0001)
    z = (score - mean) / std
    a = data["artifacts"]
    provenance = {}
    if exact:
        manifest = record["manifest"]
        bounds, stable = _rank_bounds(exact, mean, std)
        provenance = {"matched_rows_sha256": manifest["sha256"], "scoring_source_sha256": manifest["scoring_source_sha256"],
                      "scoring_file_sha256": manifest["scoring_file_sha256"], "matched_rows_version": manifest["matched_rows_version"],
                      "scores_version": manifest["scores_version"], "scorer_version": manifest["just_prs_version"],
                      "scorer_commit": manifest["just_prs_commit"], "missing_percentile_bounds": bounds,
                      "personal_matched_rows_sha256": exact["read_rows_sha256"],
                      "manifest_index_sha256": a["1000g_matched_rows_index.parquet"]["sha256"]}
        if exact.get("score_formula"):
            provenance["score_formula"] = exact["score_formula"]
        if sex:
            provenance.update(reference_sex=sex, reference_x_coding=coding)
        if exact.get("cross_build_mapping_sha256"):
            provenance.update(cross_build_mapping_sha256=exact["cross_build_mapping_sha256"], reference_build="GRCh38", personal_model_sha256=exact["personal_model_sha256"])
        # A partial sum can be ranked against the same set of reference rows.
        # If unread contributions can cross either screening boundary, retain
        # the range for review and withhold the categorical personal result.
        provenance["missing_contribution_stable"] = stable
        reliable = reliable and stable
    return {"method": "reference_panel", "percentile": 50 * math.erfc(-z / math.sqrt(2)),
            "z_score": z, "reference_mean": mean, "reference_std": std,
            "reference_panel": "1000g", "reference_panel_ancestry": population,
            "reliable": reliable, "validation": {
                "kind": "just_prs_reference_revision", "checked": True,
                "quality": "passed", "scale_accepted": reliable,
                "source": data["_meta"]["source"] + "/tree/" + data["_meta"]["reference_revision"],
                "revision": data["_meta"]["reference_revision"], "samples": n,
                "distribution_sha256": a["1000g_distributions_by_sex.parquet" if sex else "1000g_distributions.parquet"]["sha256"],
                "quality_sha256": a["1000g_quality.parquet"]["sha256"],
                "audit_sha256": a["1000g_distribution_quality_issues.parquet"]["sha256"],
                "reference_matched": matched, "reference_total": total, **provenance}}


def reuse_complete_score(row, source, model_file, build, population):
    """Reuse a checked sum only if the input, source and exact set are unchanged."""
    from .pgs_orientation import ALGORITHM
    from .pgs_scoring import _sha
    from .pgs_validation import reference_snapshot, scoring_verified, validate
    witness = row.get("scoring_validation")
    if not isinstance(witness, dict):
        return None
    if (witness.get("algorithm") != ALGORITHM
            or not scoring_verified(row) or witness.get("genome_build") != build
            or witness.get("input_sha256") != source.sha256 or witness.get("sample") != source.sample
            or row.get("reference_panel_ancestry") != population
            or witness.get("absent_positions_imputed") != 0):
        return None
    exact = witness.get("matched_reference") or {}
    if exact.get("sex_records") and exact.get("reference_sex") != core.profile_sex():
        return None
    try:
        if _sha(model_file) != witness.get("model_sha256"):
            return None
    except OSError:
        return None
    # A currently verified percentile and exact input/source need no new allele
    # reading. This also covers independent reference and non-manifest models.
    current = validate(row, expected_build=build, expected_ancestry=population)
    if current.get("reliable") and issue(row) is None:
        out = dict(current)
        out["reference_validation"] = dict(out["reference_validation"], score_reused=True)
        # Score reuse is provenance, not part of the scientific snapshot.
        return out
    record = model(row.get("pgs_id"))
    coverage = _coverage(record)
    if not coverage or row.get("reference_validation", {}).get("kind") == "independent_called_reference":
        return None
    # Reuse a partial sum only when its input and precise scored set agree.
    if not matched_reference(row, record):
        return None
    if issue(row) not in (None, "reference_revision_changed"):
        return None
    result = calibration(row, population)
    if not result or not result["reliable"]:
        return None
    out = dict(row)
    for k in ("calibration", "diagnostic_percentile", "reliable", "integrity_note",
              "calibration_error", "saved_result", "models", "historical_percentile", "previous_result"):
        out.pop(k, None)
    for k in ("percentile", "z_score", "reference_mean", "reference_std",
              "reference_panel", "reference_panel_ancestry"):
        out[k] = result[k]
    out["percentile_method"] = result["method"]
    out["percentile_reliable"] = True
    out["reference_validation"] = dict(result["validation"], snapshot_sha256=reference_snapshot(out),
                                       score_reused=True)
    return validate(out, expected_build=build, expected_ancestry=population)
