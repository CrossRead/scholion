"""Independently checked aggregate calibrations, tied to exact scoring models.

These references establish a score's population scale, never clinical accuracy
or absolute disease probability. No weights, genotypes or network are used here.
"""
from __future__ import annotations

import hashlib
import json
import math

from .pgs_orientation import ModelOrientation
from .pgs_scoring import PRODUCT_FORMULA, product_model
from .pgs_validation import number, scoring_verified

HISTOGRAM_ESTIMATION = "empirical_histogram_v1"
HISTOGRAM_STEP_Z = 0.001


def histogram_percentile(ref: dict, z: float) -> tuple[float, str] | None:
    """Population rank from aggregate counts on a fixed standardized grid."""
    bins = ref.get("histogram")
    samples = ref.get("samples")
    if (type(samples) is not int or samples < 1 or not isinstance(bins, list)
            or not bins or len(bins) > samples or not math.isfinite(z)):
        return None
    previous = None
    n = low = equal = 0
    scaled_z = z / HISTOGRAM_STEP_Z
    target = round(scaled_z) if math.isfinite(scaled_z) else scaled_z
    for pair in bins:
        if (not isinstance(pair, list) or len(pair) != 2 or type(pair[0]) is not int
                or type(pair[1]) is not int or pair[1] <= 0 or (previous is not None and pair[0] <= previous)):
            return None
        index, count = pair
        previous = index
        n += count
        if index < target:
            low += count
        elif index == target:
            equal += count
    if n != samples:
        return None
    digest = hashlib.sha256(json.dumps(bins, separators=(",", ":")).encode()).hexdigest()
    if digest != ref.get("distribution_sha256"):
        return None
    return 100 * (low + equal / 2) / n, digest


def _original_build_matches(row: dict, ref: dict) -> bool:
    reference_build = ref.get("reference_coordinate_build")
    if reference_build not in ("GRCh37", "GRCh38"):
        return False
    declared = ref.get("model_original_build", reference_build)
    if declared == "NR":
        # The model's reported build remains unknown. The file hash checked
        # below binds its harmonized coordinates to this cross-build audit.
        source_hash = ref.get("original_file_sha256")
        if not isinstance(source_hash, str) or len(source_hash) != 64:
            return False
    elif declared != reference_build:
        # A reviewed cross-build reference must identify both scoring files
        # and the independently repeated cohort genotypes. The harmonized
        # file digest itself is checked by both callers.
        if (ref.get("reviewed_harmonized_build") not in ("GRCh37", "GRCh38")
                or ref["reviewed_harmonized_build"] != row.get("model_harmonized_build")
                or any(not isinstance(ref.get(k), str) or len(ref[k]) != 64
                       for k in ("original_file_sha256", "crosscheck_called_sites_sha256"))):
            return False
    return row.get("model_original_build") == declared


def superseded_scale(row: dict, population: str | None) -> bool:
    """Withdraw prior or partial calibrations for specifically re-audited files."""
    from .core import _read_knowledge, profile_sex
    evidence = row.get("scoring_validation") or {}
    receipt = row.get("reference_validation") or {}
    build = row.get("genome_build")
    for ref in _read_knowledge("prs_references.json").get("references", []):
        if ref.get("pgs_id") != row.get("pgs_id"):
            continue
        if ref.get("applies_to_sex") and (
                ref.get("review_required") or profile_sex() != ref["applies_to_sex"]
                or population != ref.get("population") or not isinstance(evidence, dict)
                or not isinstance(receipt, dict) or not evidence.get("model_sha256")
                or (ref.get("model_sha256_by_build") or {}).get(build) != evidence["model_sha256"]):
            return True
        if build not in ("GRCh37", "GRCh38") or not isinstance(evidence, dict) or not isinstance(receipt, dict):
            continue
        if (ref.get("supersedes_other_scales") is not True or ref.get("review_required")
                or ref.get("pgs_id") != row.get("pgs_id") or ref.get("population") != population):
            continue
        digest = (ref.get("model_sha256_by_build") or {}).get(build)
        if not digest or digest != evidence.get("model_sha256"):
            continue
        return not (receipt.get("kind") == "independent_called_reference"
                    and receipt.get("model_sha256") == digest
                    and receipt.get("called_sites_sha256") == ref.get("reference_called_sites_sha256")
                    and receipt.get("sample_list_sha256") == ref.get("reference_sample_list_sha256")
                    and (not ref.get("orientation_signature") or
                         receipt.get("orientation_signature") == ref["orientation_signature"] ==
                         ModelOrientation(digest, build, row.get("pgs_id")).signature)
                    and receipt.get("reference_coordinate_build") == ref.get("reference_coordinate_build")
                    and evidence.get("variants_matched") == evidence.get("variants_total") == ref.get("model_variants")
                    and row.get("reference_mean") == ref.get("mean") and row.get("reference_std") == ref.get("std")
                    and receipt.get("score_formula") == ref.get("score_formula")
                    and receipt.get("distribution_sha256") == ref.get("distribution_sha256")
                    and _original_build_matches(row, ref))
    return False


def has_product_reference(row: dict) -> bool:
    from .core import _read_knowledge
    witness = row.get("scoring_validation") or {}
    if not isinstance(witness, dict):
        return False
    digest = witness.get("model_sha256")
    if not isinstance(digest, str) or len(digest) != 64:
        return False
    return any(ref.get("pgs_id") == row.get("pgs_id")
               and ref.get("population") == row.get("reference_panel_ancestry")
               and ref.get("score_formula") == PRODUCT_FORMULA
               and not ref.get("review_required")
               and (ref.get("model_sha256_by_build") or {}).get(row.get("genome_build")) == digest
               for ref in _read_knowledge("prs_references.json").get("references", []))


def has_independent_reference(pid: str, build: str, population: str, model_hash: str | None = None) -> bool:
    from .core import _read_knowledge
    return any(ref.get("pgs_id") == pid and ref.get("population") == population
               and build in (ref.get("model_sha256_by_build") or {}) and not ref.get("review_required")
               and (model_hash is None or ref["model_sha256_by_build"][build] == model_hash)
               for ref in _read_knowledge("prs_references.json").get("references", []))


def independent_receipt(row: dict, population: str | None) -> dict | None:
    """Reproduce the exact calibration before accepting a saved special scale."""
    if not population:
        return None
    current = calibration_for(row, population)
    receipt = row.get("reference_validation") or {}
    if not current or not isinstance(receipt, dict):
        return None
    expected = current["validation"]
    if (all(receipt.get(key) == value for key, value in expected.items())
            and all(row.get(key) == current[key] for key in
                    ("reference_mean", "reference_std", "reference_panel", "reference_panel_ancestry"))):
        return current
    return None


def product_receipt_valid(row: dict, population: str | None) -> bool:
    current = independent_receipt(row, population)
    return bool(current and current["validation"].get("score_formula") == PRODUCT_FORMULA)


def calibration_for(row: dict, population: str) -> dict | None:
    """Use a curated reference only for a verified score of the identical model.

    An upstream quarantine is not overridden generically. A separately checked
    reference must cover this model, effective coordinate build and population.
    """
    from .core import _read_knowledge, profile_sex
    if not scoring_verified(row) or row.get("build_mismatch"):
        return None
    build = row.get("genome_build")
    if build not in ("GRCh37", "GRCh38") or any(
            row.get(key) != build for key in ("detected_genome_build", "model_harmonized_build")):
        return None
    score = number(row.get("score"))
    if score is None:
        return None
    witness = row["scoring_validation"]
    if witness.get("genome_build") != build:
        return None
    for ref in _read_knowledge("prs_references.json").get("references", []):
        if ref.get("review_required") or ref.get("pgs_id") != row.get("pgs_id") or ref.get("population") != population:
            continue
        if ref.get("applies_to_sex") and profile_sex() != ref["applies_to_sex"]:
            continue
        if product_model(row.get("pgs_id"), row.get("model_weight_type")):
            if ref.get("score_formula") != PRODUCT_FORMULA or witness.get("score_formula") != PRODUCT_FORMULA:
                continue
        elif ref.get("score_formula") is not None:
            continue
        model_hash = (ref.get("model_sha256_by_build") or {}).get(build)
        mean, sd = number(ref.get("mean")), number(ref.get("std"))
        n, variants = number(ref.get("samples")), number(ref.get("model_variants"))
        if (not model_hash or witness.get("model_sha256") != model_hash
                or not _original_build_matches(row, ref)
                or mean is None or sd is None or sd <= 0 or n is None or n < 100
                or variants is None or variants <= 0
                or ref.get("minimum_called_positions") != variants
                or witness.get("variants_total") != variants
                or witness.get("variants_matched") != variants
                or ref.get("estimation") not in ("normal_mean_sd", HISTOGRAM_ESTIMATION)
                or not ref.get("source") or not ref.get("validation")
                or any(not isinstance(ref.get(key), str) or len(ref[key]) != 64 for key in
                       ("reference_sample_list_sha256", "reference_called_sites_sha256"))):
            continue
        orientation = ModelOrientation(model_hash, build, row.get("pgs_id"))
        if (("reverse" in orientation.ranges or ref.get("orientation_signature"))
                and ref.get("orientation_signature") != orientation.signature):
            continue
        z = (score - mean) / sd
        distribution = {}
        percent = 50 * math.erfc(-z / math.sqrt(2))
        if ref["estimation"] == HISTOGRAM_ESTIMATION:
            result = histogram_percentile(ref, z)
            if result is None:
                continue
            percent, digest = result
            distribution = {"distribution_sha256": digest}
        return {"method": "reference_panel", "percentile": percent,
                "z_score": z, "reference_mean": mean, "reference_std": sd,
                "reference_panel": ref["panel"], "reference_panel_ancestry": population,
                "reliable": True, "validation": {
                    "checked": True, "quality": "passed", "source": ref["source"],
                    "kind": "independent_called_reference", "samples": int(n),
                    "orientation_signature": ref.get("orientation_signature"),
                    "variants": int(variants), "model_sha256": model_hash,
                    "reference_coordinate_build": ref["reference_coordinate_build"],
                    **({"crosscheck_called_sites_sha256": ref["crosscheck_called_sites_sha256"]}
                       if ref.get("crosscheck_called_sites_sha256") else {}),
                    "estimation": ref["estimation"], "updated": ref.get("updated"),
                    "sample_list_sha256": ref["reference_sample_list_sha256"],
                    "called_sites_sha256": ref["reference_called_sites_sha256"],
                "publication": ref.get("source_publication"),
                **distribution,
                **({"score_formula": PRODUCT_FORMULA} if ref.get("score_formula") == PRODUCT_FORMULA else {})}}
    return None
