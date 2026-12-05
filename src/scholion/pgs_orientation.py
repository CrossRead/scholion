"""Strand evidence for an exact public scoring file; no weights or genotypes."""
from __future__ import annotations

from bisect import bisect_right
import hashlib
import json

from . import core

ALGORITHM = "scholion-called-alleles-v3"
PREVIOUS = "scholion-called-alleles-v2"


class ModelOrientation:
    """One-based data row indices are stable only within the exact hashed file."""

    def __init__(self, model_hash, build, pgs_id=None):
        registry = core._read_knowledge("prs_references.json")
        self.whole = False
        self.ranges = {}
        evidence = []
        for ref in (*registry.get("references", ()), *registry.get("orientation_reviews", ())):
            proof = ref.get("allele_orientation") or {}
            if (ref.get("review_required") or (ref.get("model_sha256_by_build") or {}).get(build) != model_hash
                    or (pgs_id and ref.get("pgs_id") != pgs_id) or not proof.get("source")
                    or not proof.get("checked_on") or proof.get("scope") != "all_scoring_alleles"
                    or proof.get("status") != "verified_forward"):
                continue
            self.whole = True
            evidence.append(proof)
        for review in registry.get("row_orientation_reviews", ()):
            if (not pgs_id or review.get("pgs_id") != pgs_id or review.get("genome_build") != build
                    or review.get("model_sha256") != model_hash or review.get("review_required")
                    or not review.get("source") or not review.get("checked_on")):
                continue
            direction = review.get("direction")
            spans = review.get("rows")
            if direction not in ("forward", "reverse") or not isinstance(spans, list) or not spans:
                continue
            if not all(isinstance(span, list) and len(span) == 2 and
                       all(type(x) is int for x in span) and 1 <= span[0] <= span[1] for span in spans):
                continue
            self.ranges.setdefault(direction, []).extend((a, b) for a, b in spans)
            evidence.append(review)
        for direction, spans in self.ranges.items():
            merged = []
            for start, end in sorted(spans):
                if merged and start <= merged[-1][1] + 1:
                    merged[-1][1] = max(merged[-1][1], end)
                else:
                    merged.append([start, end])
            self.ranges[direction] = ([a for a, _ in merged], [b for _, b in merged])
        raw = json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode()
        self.signature = hashlib.sha256(raw).hexdigest()

    def direction(self, index):
        found = {"forward"} if self.whole else set()
        for direction, (starts, ends) in self.ranges.items():
            i = bisect_right(starts, index) - 1
            if i >= 0 and index <= ends[i]:
                found.add(direction)
        if len(found) > 1:
            return "conflict"
        return next(iter(found), None)
