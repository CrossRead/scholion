"""Research-only calibration for a fixed independently defined public row subset.

The registry contains public row indexes and aggregate reference moments only.
No personal reads or reference genotypes travel in the package. Bounds retain
unknown personal contributions, and subset ranks cannot authorize a risk flag.
"""
from __future__ import annotations

import base64
import hashlib
import math
import zlib

METHOD = "phase3_eur_public_fixed_subset_v1"


def decode(descriptor, manifest):
    if not isinstance(descriptor, dict) or descriptor.get("method") != METHOD:
        raise ValueError("Unknown fixed subset reference method")
    n = descriptor.get("model_rows")
    if (type(n) is not int or not 1 <= n <= 10_000_000 or
            descriptor.get("source_sha256") != manifest.get("scoring_source_sha256") or
            descriptor.get("manifest_sha256") != manifest.get("sha256")):
        raise ValueError("Fixed subset source identity mismatch")
    size = (n + 7) // 8
    compressed = base64.b64decode(descriptor["row_bitmap_zlib"], validate=True)
    decoder = zlib.decompressobj()
    bitmap = decoder.decompress(compressed, size + 1)
    if (len(bitmap) != size or not decoder.eof or decoder.unused_data or
            hashlib.sha256(bitmap).hexdigest() != descriptor.get("row_bitmap_sha256") or
            (n % 8 and bitmap[-1] >> (n % 8)) or
            sum(byte.bit_count() for byte in bitmap) != descriptor.get("subset_rows")):
        raise ValueError("Fixed subset row bitmap differs from reference")
    return bitmap


class FixedSubset:
    def __init__(self, descriptor, manifest):
        self.descriptor = descriptor
        self.bitmap = decode(descriptor, manifest)
        self.visited = self.called = 0
        self.values = []
        self.lower = []
        self.upper = []
        self.total_mass = self.read_mass = 0.0

    def includes(self, index):
        return 0 <= index < self.descriptor["model_rows"] and bool(self.bitmap[index // 8] & (1 << (index % 8)))

    def observe(self, weight, copies, is_alt):
        self.visited += 1
        self.total_mass += abs(weight)
        if copies is None:
            self.lower.append(min(0.0, 2 * weight))
            self.upper.append(max(0.0, 2 * weight))
        else:
            self.called += 1
            self.read_mass += abs(weight)
            self.values.append(weight * (copies if is_alt else 2 - copies))

    def receipt(self, source_rows):
        if source_rows != self.descriptor["model_rows"] or self.visited != self.descriptor["subset_rows"]:
            raise ValueError("Fixed subset selected rows differ from reference")
        value = math.fsum(self.values)
        return {"method": METHOD, "row_bitmap_sha256": self.descriptor["row_bitmap_sha256"],
                "manifest_sha256": self.descriptor["manifest_sha256"], "source_sha256": self.descriptor["source_sha256"],
                "rows": self.visited, "called": self.called,
                "weight_coverage": min(1.0, self.read_mass / self.total_mass) if self.total_mass else 0.0,
                "score": value, "bounds": [math.fsum([value, *self.lower]), math.fsum([value, *self.upper])]}


def displayed(row, population):
    """Return a qualified comparison from the exact published public subset."""
    from .pgs_reference_revision import model
    from .core import _read_knowledge
    from .pgs_validation import number, percentile_label
    from .i18n import t
    pid = row.get("pgs_id")
    if population != "EUR" or pid in _read_knowledge("prs_references.json").get("source_conflicts", {}):
        return None
    ref = model(pid).get("fixed_subset_reference")
    witness = row.get("scoring_validation") or {}
    proof = witness.get("fixed_subset_reference")
    if (not isinstance(ref, dict) or not isinstance(proof, dict) or witness.get("genome_build") != "GRCh38"
            or not isinstance(witness.get("input_sha256"), str) or len(witness["input_sha256"]) != 64):
        return None
    if (ref.get("method") != METHOD or proof.get("method") != METHOD or
            any(ref.get(key) != proof.get(key) for key in ("row_bitmap_sha256", "manifest_sha256", "source_sha256")) or
            witness.get("model_sha256") != ref.get("source_sha256") or proof.get("rows") != ref.get("subset_rows") or
            ref.get("model_rows") != witness.get("variants_total")):
        return None
    total, called = proof.get("rows"), proof.get("called")
    mass, original_mass = number(proof.get("weight_coverage")), number(ref.get("weight_coverage"))
    mean, sd = number(ref.get("mean")), number(ref.get("std"))
    bounds = proof.get("bounds")
    score = number(proof.get("score"))
    if (type(total) is not int or type(called) is not int or total < 1 or not 0 <= called <= total or
            mass is None or original_mass is None or not 0 <= mass <= 1 or not 0 <= original_mass <= 1.0001 or
            mean is None or sd is None or sd <= 0 or score is None or not isinstance(bounds, list) or len(bounds) != 2 or
            any(number(value) is None for value in bounds) or not bounds[0] <= score <= bounds[1] or
            type(ref.get("samples")) is not int or ref["samples"] < 100 or not ref.get("source")):
        return None
    coverage = called / ref["model_rows"]
    weight_coverage = mass * original_mass
    result = {"status": "insufficient" if min(coverage, weight_coverage) < .9 else "bounded",
              "rows": called, "reference_rows": total, "model_rows": ref["model_rows"], "samples": ref["samples"],
              "weight_coverage": weight_coverage, "population": population, "source": ref["source"]}
    if result["status"] == "insufficient":
        result["note"] = t("prs.range.subset_insufficient", called=called, total=ref["model_rows"])
        return result
    ranks = [50 * math.erfc(-((value - mean) / sd) / math.sqrt(2)) for value in bounds]
    result["percentile_bounds"] = ranks
    result["label"] = (percentile_label(ranks[0]) if called == total else
                       t("prs.range.span", low=percentile_label(ranks[0]), high=percentile_label(ranks[1])))
    result["note"] = t("prs.range.subset_research", estimate=result["label"], called=called,
                       total=ref["model_rows"], samples=ref["samples"])
    return result
