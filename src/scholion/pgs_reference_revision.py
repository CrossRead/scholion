"""Checked aggregate just-prs reference scales, independent of sidecar caches."""
from __future__ import annotations

import math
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


def issue(row: dict) -> str | None:
    """An old upstream curve can remain current only if the reviewed evidence agrees."""
    receipt = row.get("reference_validation") or {}
    if (row.get("reference_panel") not in (None, "1000g") or not isinstance(receipt, dict)
            or receipt.get("kind") == "independent_called_reference"):
        return None
    data = release()
    record = data.get("models", {}).get(row.get("pgs_id"), {})
    if record.get("audit_error_codes"):
        return "reference_quality_excluded"
    if not _upstream(row):
        return None
    if not data:
        return "reference_revision_changed"
    curve = _curve(record, row, row.get("reference_panel_ancestry"))
    sex_curve = any(receipt.get(key) or row.get(key) for key in ("reference_sex", "reference_x_coding"))
    if not record or not curve:
        return "reference_revision_changed"
    coverage = _coverage(record)
    if coverage is None:
        return "reference_coverage_invalid"
    matched, total = coverage
    if row.get("variants_total") != total:
        return "reference_revision_changed"
    if row.get("reference_mean") != curve[0] or row.get("reference_std") != curve[1]:
        return "reference_revision_changed"
    if receipt.get("kind") == "just_prs_reference_revision":
        artifacts = data.get("artifacts", {})
        name = ("1000g_distributions_by_sex.parquet" if sex_curve
                else "1000g_distributions.parquet")
        if (receipt.get("revision") != data["_meta"]["reference_revision"]
                or receipt.get("distribution_sha256") != artifacts[name]["sha256"]
                or receipt.get("quality_sha256") != artifacts["1000g_quality.parquet"]["sha256"]
                or receipt.get("audit_sha256") != artifacts["1000g_distribution_quality_issues.parquet"]["sha256"]
                or receipt.get("reference_matched") != matched
                or receipt.get("reference_total") != total):
            return "reference_revision_changed"
    elif record.get("quality_changed") or record.get("ordinary_changed") or record.get("audit_changed") or (sex_curve and record.get("sex_changed")):
        # The old scorer did not publish a matched-row manifest. An equal
        # aggregate mean alone cannot certify a revised set of scored rows.
        return "reference_revision_changed"
    return None


def calibration(row: dict, population: str) -> dict | None:
    """Calibrate a checked additive sum against the exact published population curve.

    The ordinary 1000G curve is an aggregate reference. A sex-specific curve
    needs separately verified coding and karyotype, and cannot be substituted
    just because the profile says male/female.
    """
    from .pgs_validation import number, scoring_verified
    if not scoring_verified(row) or row.get("build_mismatch"):
        return None
    data = release()
    record = data.get("models", {}).get(row.get("pgs_id"), {})
    if record.get("audit_error_codes"):
        return None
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
    mean, std, n, _ = curve
    if not math.isfinite(mean) or not math.isfinite(std) or std <= 0 or n < 100:
        return None
    mr, mass = number(row.get("match_rate")), number(row.get("weight_mass_coverage"))
    reliable = (mr is not None and mass is not None and .9 <= mr <= 1.0001 and .9 <= mass <= 1.0001)
    z = (score - mean) / std
    a = data["artifacts"]
    return {"method": "reference_panel", "percentile": 50 * math.erfc(-z / math.sqrt(2)),
            "z_score": z, "reference_mean": mean, "reference_std": std,
            "reference_panel": "1000g", "reference_panel_ancestry": population,
            "reliable": reliable, "validation": {
                "kind": "just_prs_reference_revision", "checked": True,
                "quality": "passed", "scale_accepted": reliable,
                "source": data["_meta"]["source"] + "/tree/" + data["_meta"]["reference_revision"],
                "revision": data["_meta"]["reference_revision"], "samples": n,
                "distribution_sha256": a["1000g_distributions.parquet"]["sha256"],
                "quality_sha256": a["1000g_quality.parquet"]["sha256"],
                "audit_sha256": a["1000g_distribution_quality_issues.parquet"]["sha256"],
                "reference_matched": matched, "reference_total": total}}


def reuse_complete_score(row, source, model_file, build, population):
    """Reuse only an unchanged, checked, complete set under the current dosage policy.

    The upstream tables do not contain a matched-row manifest. Full matching
    on both sides is the only set equality that can be established here.
    Older calculations without the current policy witness are rescored locally.
    """
    from .pgs_orientation import ALGORITHM
    from .pgs_scoring import _sha
    from .pgs_validation import reference_snapshot, scoring_verified, validate
    witness = row.get("scoring_validation") or {}
    record = model(row.get("pgs_id"))
    coverage = _coverage(record)
    if (not coverage or witness.get("algorithm") != ALGORITHM
            or not scoring_verified(row) or witness.get("genome_build") != build
            or witness.get("input_sha256") != source.sha256 or witness.get("sample") != source.sample
            or row.get("reference_panel_ancestry") != population
            or row.get("reference_validation", {}).get("kind") == "independent_called_reference"):
        return None
    matched, total = coverage
    if (matched != total or witness.get("variants_matched") != total
            or witness.get("variants_total") != total
            or row.get("variants_matched") != total or row.get("variants_total") != total
            or row.get("weight_mass_coverage") != 1.0
            or record.get("sex_specific") or witness.get("absent_positions_imputed") != 0
            or issue(row) != "reference_revision_changed"):
        return None
    try:
        if _sha(model_file) != witness.get("model_sha256"):
            return None
    except OSError:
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
