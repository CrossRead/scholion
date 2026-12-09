"""Research-only empirical ranks for incomplete male mortality scores."""
import hashlib
import json
import math
import statistics
import tarfile
from bisect import bisect_left, bisect_right
from http.client import HTTPException
from pathlib import Path

from . import container, core, pgs_matched_reference as ref
from .pgs_validation import _incomplete_reviewed_reading, called_alleles_verified, number

METHOD = "paired-male-eur-v1"


def _ranks(values):
    ordered = sorted(values)
    return [50 * (bisect_left(ordered, x) + bisect_right(ordered, x) - 1) /
            (len(values) - 1) for x in values]


def _empirical(values, score):
    return 100 * sum((v < score) + 0.5 * (v == score) for v in values) / len(values)


def _band(rank):
    return -1 if rank <= 20 else 1 if rank >= 80 else 0


def assess(full, masked, groups, score):
    """Paired ranks, local full-score neighbours and EUR subgroup sensitivity."""
    a, b = _ranks(full), _ranks(masked)
    if min(a) == max(a) or min(b) == max(b):
        return {"stable": False}
    rank = _empirical(masked, score)
    shifts = sorted(abs(x - y) for x, y in zip(a, b))
    local = [x for x, y in zip(a, b) if abs(y - rank) <= 5]
    held = [_empirical([s for s, g in zip(masked, groups) if g != group], score)
            for group in sorted(set(groups))]
    rho = statistics.correlation(a, b)
    q95 = shifts[math.ceil(0.95 * len(shifts)) - 1]
    stable = (rho >= .98 and q95 <= 8 and len(local) >= 10 and
              all(_band(x) == _band(rank) for x in local + held) and
              max(abs(x - rank) for x in held) <= 5)
    result = {"stable": stable, "spearman": rho, "shift95_pp": q95,
              "nearby": len(local), "subgroup_range": [min(held), max(held)]}
    if stable:
        result["rank"] = rank
    return result


def _eligible(row, population):
    witness = row.get("scoring_validation")
    if row.get("pgs_id") != ref.MODEL or population != "EUR" or not isinstance(witness, dict):
        return False
    matched = witness.get("variants_matched")
    coverage = number(row.get("weight_mass_coverage"))
    return (witness.get("model_sha256") == ref.MODEL_HASH and witness.get("genome_build") == "GRCh38"
            and type(matched) is int and .95 * ref.ROWS <= matched < ref.ROWS
            and witness.get("variants_total") == row.get("variants_total") == ref.ROWS
            and matched == row.get("variants_matched") and coverage is not None and .95 <= coverage <= 1
            and number(row.get("score")) is not None and core.profile_sex() == "male"
            and core.ancestry()["value"] == "EUR" and called_alleles_verified(row)
            and _incomplete_reviewed_reading(row, population))


def _binding(row, population):
    if not _eligible(row, population):
        return None
    witness = row["scoring_validation"]
    missing = witness.get("missing_model_rows")
    if (not isinstance(missing, list) or len(missing) != ref.ROWS - row["variants_matched"]
            or not all(type(i) is int and 1 <= i <= ref.ROWS for i in missing)
            or missing != sorted(set(missing))):
        return None
    data = [METHOD, ref.MATRIX_HASH, container.identity()["profile"], population, witness["input_sha256"],
            ref.MODEL_HASH, witness["allele_orientation"]["review_signature"], row["score"],
            row["weight_mass_coverage"], missing]
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def needs_recalculation(row, population):
    """Offer one recalculation to older eligible profiles and a retry after a failed download."""
    if not _eligible(row, population):
        return False
    saved = row.get("matched_research")
    return (not isinstance(saved, dict) or saved.get("status") not in {"stable", "unstable"}
            or saved.get("binding") != _binding(row, population))


def compute(row, population, model: Path, cache: Path):
    binding = _binding(row, population)
    if not binding:
        return None
    try:
        # Read and pin the same bytes from which the local scorer took the weights.
        raw = model.read_bytes()
        if hashlib.sha256(raw).hexdigest() != ref.MODEL_HASH:
            return None
        rows = ref.decode_model(raw)
        matrix = ref.load(cache / "matched-references", rows)
        missing = set(row["scoring_validation"]["missing_model_rows"])
        full, masked = [0.] * ref.N, [0.] * ref.N
        for i, component in enumerate(rows, 1):
            w = float(component["effect_weight"])
            dose = (0., 0., w) if component["is_recessive"].lower() == "true" else (0., w, 2*w)
            block = matrix[i*ref.N:(i+1)*ref.N]
            include = i not in missing
            for j, d in enumerate(block):
                full[j] += dose[d]
                if include:
                    masked[j] += dose[d]
        assessment = assess(full, masked, matrix[:ref.N], row["score"])
    except (OSError, EOFError, HTTPException, tarfile.TarError, TypeError, ValueError, IndexError, KeyError):
        return {"status": "reference_unavailable", "binding": binding}
    return {"status": "stable" if assessment["stable"] else "unstable", "binding": binding,
            "method": METHOD, "samples": ref.N, **assessment}


def displayed(row, population, stale):
    saved = row.pop("matched_research", None)
    if stale or row.get("term") != "all-cause mortality (male)" or not isinstance(saved, dict):
        return None
    binding = _binding(row, population)
    if not binding or saved.get("binding") != binding:
        return None
    if saved.get("status") in ("unstable", "reference_unavailable"):
        return {"reason": saved["status"]}
    rank = saved.get("rank")
    if (saved.get("status") == "stable" and saved.get("stable") is True
            and saved.get("method") == METHOD and saved.get("samples") == ref.N
            and isinstance(rank, (float, int)) and 0 <= rank <= 100):
        return {"rank": round(rank), "rows": row["variants_matched"], "samples": ref.N}
    return None
