"""Local, allele-aware scoring of harmonized PGS files using called genotypes.

No absent position is imputed. Model downloads and reference calibration belong
in prs.py; this module reads local files only. A private disk index bounds RAM
and is discarded after the report. Model weights never enter a profile.
"""
from __future__ import annotations

from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import tempfile

from .pgs_orientation import ALGORITHM, ModelOrientation

_BASES = set("ACGT")
_COMPLEMENT = str.maketrans("ACGT", "TGCA")


PRIMARY_CONTIGS = frozenset(str(i) for i in range(1, 23)) | {"X", "Y", "M"}


def _contig(raw):
    chrom = raw.removeprefix("chr")
    return "M" if chrom == "MT" else chrom


def model_coordinate(row, model):
    """Use the same coordinate and exclusions for BAM preparation and scoring."""
    chrom = _contig(row.get("hm_chr") or "")
    pos = row.get("hm_pos") or ""
    if not chrom or not pos:
        return None, "missing_coordinate"
    if chrom not in PRIMARY_CONTIGS:
        return None, "non_primary_contig"
    if not pos.isascii() or not pos.isdigit() or int(pos) < 1:
        raise ValueError(f"{model}: invalid model coordinate {chrom}:{pos}")
    return (chrom, int(pos)), None


def _open(path):
    with open(path, "rb") as stream:
        compressed = stream.read(2) == b"\x1f\x8b"
    return gzip.open(path, "rt", encoding="utf-8") if compressed else open(path, encoding="utf-8")


def _sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _forward_model_verified(model_hash: str, build: str) -> bool:
    """An exact reviewed model can resolve palindromes; coordinates alone cannot."""
    return ModelOrientation(model_hash, build).whole


def _split_reference_dosage(effect, other, records):
    """Combine disjoint ALT records at one exact REF anchor once.

    A split multiallelic site can have two ALT heterozygotes and therefore
    no REF copies. Treating the two calls independently would say one REF copy.
    Conflicting, overlapping or incomplete calls cannot establish that dosage.
    """
    if len(records) < 2 or any(ref.upper() != effect for ref, _, _ in records):
        return None
    alternates = set()
    alt_copies = 0
    for _, alts, indices in records:
        alleles = [alt.upper() for alt in alts]
        if (not alleles or len(set(alleles)) != len(alleles)
                or any(not a or not set(a) <= _BASES for a in alleles)
                or set(alleles) & alternates or effect in alleles
                or len(indices) != 2 or any(type(i) is not int or i < 0 or i > len(alleles) for i in indices)):
            return None, "conflicting_calls"
        alternates.update(alleles)
        alt_copies += sum(i != 0 for i in indices)
    if other and other not in alternates:
        return None, "allele_not_observed"
    if alt_copies > 2:
        return None, "conflicting_calls"
    copies = 2 - alt_copies
    return copies, "carried" if copies else "zero"


def dosage(effect: str, other: str, records, *, allow_flip=True):
    """Resolve diploid dosage once per model row; never guess an unknown strand.

    Opposite-strand matching requires both non-palindromic SNP alleles. An
    effect-only SNP in a complete forward-strand call can have dose zero.
    Indels require an exact allele match; symbolic/partial calls are excluded.
    Conflicting equally supported rows are excluded rather than picked by order.
    """
    effect = effect.upper()
    other = (other or "").upper()
    if not effect or not set(effect) <= _BASES:
        return None, "unsupported_allele"
    split = _split_reference_dosage(effect, other, records or [])
    if split is not None:
        return split
    complex_pair = bool(other) and (len(effect) > 1 or len(other) > 1)
    candidates = []
    for ref, alts, indices in records or []:
        site = [ref.upper()] + [a.upper() for a in alts]
        if len(indices) != 2 or any(not isinstance(i, int) or i < 0 or i >= len(site) for i in indices):
            continue
        calls = [site[i] for i in indices]
        if any(not c or not set(c) <= _BASES for c in calls):
            continue
        present = set(site) - {".", "<*>", "<NON_REF>"}
        if complex_pair and not {effect, other} <= present:
            # A different called variant at the same anchor does not establish
            # an indel dosage. An explicit reference genotype still can.
            if site[0] not in (effect, other) or any(indices):
                continue
        if effect in present:
            rank = 3 if other in present else 2
            candidates.append((rank, calls.count(effect), "carried" if effect in calls else "zero"))
        elif other and other in present and all(c == other for c in calls):
            candidates.append((2, 0, "zero"))
        elif not other and len(effect) == 1 and all(len(c) == 1 for c in calls):
            candidates.append((1, 0, "zero"))
        if (allow_flip and len(effect) == len(other) == 1 and set(other) <= _BASES
                and effect != other and effect.translate(_COMPLEMENT) != other):
            flipped = {effect.translate(_COMPLEMENT), other.translate(_COMPLEMENT)}
            if flipped <= present:
                candidates.append((3, calls.count(effect.translate(_COMPLEMENT)), "flip"))
    if not candidates:
        return None, "no_call" if records and all(not r[2] for r in records) else "allele_mismatch"
    rank = max(c[0] for c in candidates)
    best = [c for c in candidates if c[0] == rank]
    if len({c[1] for c in best}) != 1:
        return None, "conflicting_calls"
    return best[0][1], best[0][2]


def _ambiguous(effect, other, records):
    if len(effect) != 1 or len(other) > 1 or effect not in _BASES:
        return False
    complement = effect.translate(_COMPLEMENT)
    if other == complement:
        return True
    for ref, alts, _ in records:
        observed = {ref.upper(), *(a.upper() for a in alts)} - {".", "<*>", "<NON_REF>"}
        if observed in ({"A", "T"}, {"C", "G"}) or {effect, complement} <= observed:
            return True
    return False


def _strand_doses(effect, records):
    """Count both possible effect alleles in the same fully called diploid SNP."""
    calls = set()
    for ref, alts, indices in records:
        if not indices:
            continue
        site = [ref.upper(), *(a.upper() for a in alts)]
        if len(indices) != 2 or any(i >= len(site) or site[i] not in _BASES for i in indices):
            return None
        calls.add(tuple(sorted(site[i] for i in indices)))
    if len(calls) != 1:
        return None
    genotype = calls.pop()
    return genotype.count(effect), genotype.count(effect.translate(_COMPLEMENT))


def model_alleles(row):
    other = (row.get("other_allele") or row.get("hm_inferOtherAllele") or "").upper()
    # A list of alternative alleles does not establish a single strand.
    return row["effect_allele"].upper(), other if set(other) <= _BASES else ""


def _row_value(effect, other, records, contributions, review, index):
    """Return a contribution, the match, strand decision and unresolved dose alternatives."""
    direction = review.direction(index) if review.whole or review.ranges else None
    if direction == "conflict":
        return None, "strand_ambiguous", "conflicting_reviews", None
    if direction == "reverse":
        if len(effect) != 1 or len(other) > 1:
            return None, "unsupported_allele", None, None
        effect = effect.translate(_COMPLEMENT)
        # A harmonized inferred other allele can already be on the target
        # strand while the original effect allele is still on the source strand.
        if index not in review.target_other_rows:
            other = other.translate(_COMPLEMENT)
    dose, status = dosage(effect, other, records, allow_flip=direction is None)
    ambiguous = _ambiguous(effect, other, records)
    if status == "allele_mismatch" and ambiguous and direction is None and len(other) <= 1:
        # A third allele can make only the reverse model pair directly match.
        # That alone is insufficient to certify its contribution.
        dose, status = dosage(effect.translate(_COMPLEMENT), other.translate(_COMPLEMENT),
                              records, allow_flip=False)
    if dose is None:
        return None, status, None, None
    if not ambiguous:
        return contributions[dose], status, None, None
    if direction:
        method = "whole_model_forward" if review.whole else "reviewed_rows_" + direction
        return contributions[dose], status, method, None
    doses = _strand_doses(effect, records) if len(other) <= 1 else None
    if doses is not None and dose in doses and contributions[doses[0]] == contributions[doses[1]]:
        return contributions[dose], status, "invariant_contribution", None
    reason = "model_pair_unresolved" if other == effect.translate(_COMPLEMENT) else "observed_site_unresolved"
    return None, "strand_ambiguous", reason, doses if doses and dose in doses else None


class ScoringVCF:
    """A single-sample VCF, indexed locally once for an entire report."""

    def __init__(self, path):
        self.path = Path(path)
        self.temp = tempfile.TemporaryDirectory(prefix="scholion-pgs-")
        self.db = sqlite3.connect(str(Path(self.temp.name) / "calls.sqlite"))
        self.db.execute("CREATE TABLE calls (chrom TEXT, pos TEXT, record TEXT)")
        self.db.execute("PRAGMA journal_mode=OFF")
        self.sample = None
        self.sha256 = None
        try:
            before = self.path.stat()
            batch = []
            with _open(self.path) as stream:
                for line in stream:
                    if line.startswith("#CHROM"):
                        fields = line.rstrip().split("\t")
                        if len(fields) != 10:
                            raise ValueError("PGS scoring requires exactly one VCF sample")
                        self.sample = fields[9]
                    elif line.startswith("#") or not line.strip():
                        continue
                    else:
                        fields = line.rstrip("\n").split("\t")
                        if self.sample is None or len(fields) != 10:
                            raise ValueError("Invalid single-sample VCF record")
                        fmt = dict(zip(fields[8].split(":"), fields[9].split(":")))
                        gt = re.split(r"[/|]", fmt.get("GT", "."))
                        indices = [int(v) for v in gt] if len(gt) == 2 and all(v.isdigit() for v in gt) else []
                        if fields[6] not in ("PASS", ".") or fmt.get("FT", "PASS") not in ("PASS", "."):
                            indices = []
                        record = json.dumps((fields[3], fields[4].split(","), indices))
                        batch.append((_contig(fields[0]), fields[1], record))
                        if len(batch) >= 10000:
                            self.db.executemany("INSERT INTO calls VALUES (?,?,?)", batch)
                            batch = []
            if self.sample is None:
                raise ValueError("Missing VCF sample header")
            self.db.executemany("INSERT INTO calls VALUES (?,?,?)", batch)
            self.db.execute("CREATE INDEX coordinate ON calls(chrom,pos)")
            self.db.commit()
            self.sha256 = _sha(self.path)
            if (before.st_size, before.st_mtime_ns) != (self.path.stat().st_size, self.path.stat().st_mtime_ns):
                raise ValueError("VCF changed while scoring")
            self.stat = (before.st_size, before.st_mtime_ns)
        except Exception:
            self.close()
            raise

    def close(self):
        self.db.close()
        self.temp.cleanup()

    def get(self, chrom, pos):
        return [json.loads(r[0]) for r in self.db.execute(
            "SELECT record FROM calls WHERE chrom=? AND pos=?", (chrom, pos))]

    def score(self, model, build, *, expected_id=None):
        """Return a score, both coverage measures and a reproducible input witness."""
        path = Path(model)
        model_stat = path.stat()
        model_hash = _sha(path)
        orientation_counts = Counter()
        unresolved_examples = []
        lower_terms, upper_terms = [], []
        review = None
        called_rows = set() if expected_id == "PGS000319" else None
        variants = matched = 0
        parts, total_mass, matched_mass = [], 0.0, 0.0
        reasons = Counter()
        metadata, header = {}, None
        with _open(path) as stream:
            for line in stream:
                if line.startswith("#"):
                    if "=" in line:
                        k, v = line.lstrip("#").strip().split("=", 1)
                        metadata[k] = v
                    continue
                fields = line.rstrip("\n").split("\t")
                if header is None:
                    if expected_id and metadata.get("pgs_id") not in (None, expected_id):
                        raise ValueError("Scoring file ID differs from the requested model")
                    review = ModelOrientation(model_hash, build, metadata.get("pgs_id") or expected_id)
                    header = fields
                    if metadata.get("HmPOS_build") != build:
                        raise ValueError("Harmonized model coordinates do not match the genome build")
                    if not {"hm_chr", "hm_pos", "effect_allele"} <= set(header):
                        raise ValueError("Missing harmonized scoring columns")
                    continue
                variants += 1
                row = dict(zip(header, fields))
                try:
                    per_dose = all(f"dosage_{d}_weight" in row for d in range(3))
                    weights = [float(row[f"dosage_{d}_weight"]) for d in range(3)] if per_dose else [float(row["effect_weight"])]
                    if not all(math.isfinite(w) for w in weights):
                        raise ValueError("Non-finite weight")
                    mass = max(abs(w) for w in weights)
                except (KeyError, ValueError):
                    reasons["unsupported_weight"] += 1
                    continue
                total_mass += mass
                coordinate, exclusion = model_coordinate(row, metadata.get("pgs_id") or path.name)
                if coordinate is None:
                    reasons[exclusion] += 1
                    continue
                chrom, pos = coordinate
                records = self.get(chrom, str(pos))
                if not records:
                    reasons["missing_position"] += 1
                    continue
                effect, other = model_alleles(row)
                dominant = row.get("is_dominant", "False").lower() in ("true", "1")
                recessive = row.get("is_recessive", "False").lower() in ("true", "1")
                if dominant and recessive:
                    reasons["unsupported_weight"] += 1
                    continue
                if per_dose:
                    contributions = weights
                elif dominant:
                    contributions = (0.0, weights[0], weights[0])
                elif recessive:
                    contributions = (0.0, 0.0, weights[0])
                else:
                    contributions = (0.0, weights[0], 2 * weights[0])
                value, status, method, doses = _row_value(effect, other, records, contributions, review, variants)
                if method:
                    orientation_counts[method] += 1
                if value is None:
                    if doses is not None:
                        low, high = sorted((contributions[doses[0]], contributions[doses[1]]))
                        lower_terms.append(low)
                        upper_terms.append(high)
                    if status == "strand_ambiguous" and len(unresolved_examples) < 25:
                        unresolved_examples.append({"model_row": variants, "chromosome": chrom, "position": pos,
                                                    "effect_allele": row["effect_allele"], "other_allele": other,
                                                    "reason": method,
                                                    "effect_copies_by_strand": list(doses) if doses else None})
                    reasons[status] += 1
                    continue
                if called_rows is not None:
                    called_rows.add(variants)
                parts.append(value)
                matched_mass += mass
                matched += 1
                reasons[status] += 1
        if (model_stat.st_size, model_stat.st_mtime_ns) != (path.stat().st_size, path.stat().st_mtime_ns):
            raise ValueError("Model changed while scoring")
        after = self.path.stat()
        if self.stat != (after.st_size, after.st_mtime_ns):
            raise ValueError("VCF changed while scoring")
        if review is None or not variants:
            raise ValueError("Empty scoring model")
        score = math.fsum(parts)
        bounds = None
        if lower_terms and len(lower_terms) == reasons["strand_ambiguous"] and not reasons["unsupported_weight"]:
            bounds = {"lower": math.fsum([score, *lower_terms]), "upper": math.fsum([score, *upper_terms]),
                      "measured_rows": matched + len(lower_terms), "model_rows": variants}
        witness = {"checked": not (reasons["unsupported_weight"] or reasons["strand_ambiguous"]), "algorithm": ALGORITHM,
                   "input_sha256": self.sha256, "input_vcf": str(self.path.resolve()),
                   "model_sha256": model_hash,
                   "allele_orientation": {"model_forward_verified": review.whole,
                                          "pgs_id": metadata.get("pgs_id") or expected_id,
                                          "review_signature": review.signature,
                                          "decisions": dict(orientation_counts),
                                          "measured_score_bounds": bounds,
                                          "unresolved_examples": unresolved_examples,
                                          "unresolved_rows": reasons["strand_ambiguous"]},
                   "sample": self.sample, "genome_build": build,
                   "input_stat": {"size": self.stat[0], "mtime_ns": self.stat[1]},
                   "model_stat": {"size": model_stat.st_size, "mtime_ns": model_stat.st_mtime_ns},
                   "counts": dict(reasons), "variants_total": variants,
                   "variants_matched": matched, "absent_positions_imputed": 0}
        if called_rows is not None:
            witness["missing_model_rows"] = sorted(set(range(1, variants + 1)) - called_rows)
        return {"score": score, "variants_total": variants, "variants_matched": matched,
                "match_rate": matched / variants if variants else 0.0,
                "weight_mass_total": total_mass, "weight_mass_matched": matched_mass,
                "weight_mass_coverage": matched_mass / total_mass if total_mass else 0.0,
                "scoring_validation": witness, "model_harmonized_build": metadata.get("HmPOS_build"),
                "model_original_build": metadata.get("genome_build"),
                "genome_build": build, "detected_genome_build": build}
