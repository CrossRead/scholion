"""Score the exact public rows used to construct a reference distribution.

Only public model files and manifests are downloaded. When PyArrow is already
installed, the confirmed calculation streams bounded Parquet batches directly;
otherwise an isolated optional interpreter decodes them. Reading existing
results remains standard-library-only. The manifest never travels with the
package or profile.
"""
from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
import csv
import itertools
import math
from pathlib import Path
import importlib.util
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

from . import net
from .pgs_orientation import ALGORITHM, ModelOrientation
from .pgs_scoring import (ADDITIVE_FORMULA, DOSAGE_COLUMNS, DOSAGE_FORMULA, PRIMARY_CONTIGS,
                          _BASES, _COMPLEMENT, _contig, _open, _sha, active_model_flags,
                          dosage, model_contributions, product_model, weight_formula)

class UnsupportedReferenceFormula(ValueError):
    """The published reference does not implement the source model formula."""


POLICY = "just-prs-v4-matched-rows-v2"
_AUTOSOMES = PRIMARY_CONTIGS - {"X", "Y", "M"}
_COLUMNS = ("pgs_id", "scoring_row", "hm_chr", "hm_pos", "effect_allele", "other_allele", "strand_flipped",
            "panel_chrom", "panel_ref", "panel_alt", "effect_is_alt", "effect_weight", "role")
_PREPARATION_COLUMNS = ("scoring_row", "hm_chr", "hm_pos", "panel_chrom", "panel_ref", "panel_alt")
_DECODER = """
import csv, sys
import pyarrow.parquet as pq
columns = sys.argv[3:]
file = pq.ParquetFile(sys.argv[1])
weight_columns = [column for column in ("effect_weight", "dosage_0_weight", "dosage_1_weight", "dosage_2_weight")
                  if column in file.schema_arrow.names]
if "effect_weight" in columns:
    columns = [column for column in columns if column != "effect_weight"] + weight_columns
with open(sys.argv[2], 'w', newline='', encoding='utf-8') as out:
    writer = csv.DictWriter(out, fieldnames=columns, delimiter='\\t')
    writer.writeheader()
    for batch in file.iter_batches(batch_size=65536, columns=columns):
        writer.writerows(batch.to_pylist())
"""


def descriptor(pid, build):
    from .pgs_reference_revision import model
    record = model(pid)
    manifest = record.get("manifest")
    if build not in ("GRCh37", "GRCh38") or not isinstance(manifest, dict):
        return None
    if (manifest.get("scores_version") != 4 or manifest.get("matched_rows_version") != 2
            or not re.fullmatch(r"PGS[0-9]{6}", pid or "")
            or not all(re.fullmatch(r"[a-f0-9]{64}", manifest.get(k) or "") for k in
                       ("sha256", "scoring_source_sha256", "scoring_file_sha256"))
            or manifest.get("path_in_repo") != f"data/matched_rows/1000g/{pid[:6]}/{pid}.parquet"
            or type(manifest.get("bytes")) is not int or manifest["bytes"] <= 0
            or type(manifest.get("n_rows")) is not int or manifest["n_rows"] <= 0):
        return None
    return manifest


def download_public(url, output, check=None, expected_size=None):
    """Complete a public HTTP object, including servers returning partial ranges."""
    import http.client
    total = expected_size
    for _ in range(5):
        if check:
            check()
        offset = output.tell()
        request = urllib.request.Request(url, headers={"Range": f"bytes={offset}-"} if offset else {})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                status = getattr(response, "status", 200)
                headers = getattr(response, "headers", {})
                content_range = headers.get("Content-Range")
                content_length = headers.get("Content-Length")
                if status == 206:
                    match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", content_range or "")
                    if not match or int(match[1]) != offset or not offset <= int(match[2]) < int(match[3]):
                        raise ValueError("Invalid public file content range")
                    reported = int(match[3])
                    if total is not None and total != reported:
                        raise ValueError("Public file size mismatch")
                    total = reported
                elif status == 200:
                    if offset:
                        output.seek(0)
                        output.truncate()
                    if content_length is not None:
                        reported = int(content_length)
                        if total is not None and total != reported:
                            raise ValueError("Public file size mismatch")
                        total = reported
                else:
                    raise ValueError("Unexpected public file response")
                while chunk := response.read(1024 * 1024):
                    if check:
                        check()
                    output.write(chunk)
                    if total is not None and output.tell() > total:
                        raise ValueError("Public file size mismatch")
                if total is None or output.tell() == total:
                    return
        except urllib.error.HTTPError as exc:
            exc.close()
            if check:
                check()
            # Retrying the same missing or forbidden public object cannot
            # repair it. Keep the existing resume budget for transient errors.
            if exc.code in (400, 401, 403, 404, 410):
                raise ValueError(f"Public score file unavailable (HTTP {exc.code})") from exc
        except (OSError, http.client.IncompleteRead):
            if check:
                check()
    raise ValueError("Incomplete public file download")


def local_file(pid, manifest, cache, check=None):
    from .pgs_reference_revision import release
    from .prs import _cache_child
    if not isinstance(pid, str) or not re.fullmatch(r"PGS[0-9]{6}", pid):
        raise ValueError("Invalid PGS manifest ID")
    model_id = f"PGS{int(pid[3:]):06d}"
    relative = f"data/matched_rows/1000g/{model_id[:6]}/{model_id}.parquet"
    if manifest.get("path_in_repo") != relative:
        raise ValueError("Reference manifest path does not match score ID")
    revision = release()["_meta"]["reference_revision"]
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Invalid PGS reference revision")
    path = _cache_child(Path(cache), "scholion-manifests", revision, model_id + ".parquet")
    def valid(p):
        return p.is_file() and p.stat().st_size == manifest["bytes"] and _sha(p) == manifest["sha256"]
    if valid(path):
        return path
    if net.offline():
        raise ValueError("Checked reference manifest unavailable offline")
    path.parent.mkdir(parents=True, exist_ok=True)
    url = ("https://huggingface.co/datasets/just-dna-seq/prs-percentiles/resolve/" + revision
           + "/" + relative)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        temporary = Path(out.name)
        try:
            download_public(url, out, check, manifest["bytes"])
            out.close()
            if not valid(temporary):
                raise ValueError("Reference manifest checksum mismatch")
            os.replace(temporary, path)
        finally:
            out.close()
            temporary.unlink(missing_ok=True)
    return path


def _native_reader(path):
    try:
        import pyarrow.parquet as parquet  # type: ignore[import-not-found, import-untyped]
    except (ImportError, OSError):
        return None
    return parquet.ParquetFile(path)


def _native_rows(reader, check, *, preparation=False):
    weight_columns = [name for name in ("effect_weight", *DOSAGE_COLUMNS)
                      if name in reader.schema_arrow.names]
    columns = list(_PREPARATION_COLUMNS) if preparation else [name for name in _COLUMNS if name != "effect_weight"] + weight_columns
    for batch in reader.iter_batches(batch_size=8192, columns=columns):
        if check:
            check()
        for row in batch.to_pylist():
            # Match csv.DictReader's representation in the isolated decoder.
            yield {key: "" if value is None else str(value) for key, value in row.items()}


@contextmanager
def decoded(path, manifest, check=None, *, preparation=False):
    reader = _native_reader(path) if importlib.util.find_spec("pyarrow") is not None else None
    if reader is not None:
        try:
            if _sha(path) != manifest["sha256"]:
                raise ValueError("Reference manifest changed while decoding")
            yield _native_rows(reader, check, preparation=preparation)
        finally:
            reader.close()
        if _sha(path) != manifest["sha256"]:
            raise ValueError("Reference manifest changed while decoding")
        return
    with tempfile.TemporaryDirectory(prefix="scholion-pgs-manifest-") as folder:
        target = Path(folder) / "rows.tsv"
        columns = _PREPARATION_COLUMNS if preparation else _COLUMNS
        args = ["-c", _DECODER, str(path), str(target), *columns]
        if importlib.util.find_spec("pyarrow") is not None:
            command = [sys.executable, *args]
        else:
            command = ["uv", "run", "--no-project", "--python", "3.13", "--with", "pyarrow==25.0.1"]
            if net.offline():
                command.append("--offline")
            command += ["python", *args]
        with (Path(folder) / "decoder.log").open("wb") as err:
            with subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=err) as process:
                deadline = time.monotonic() + 300
                try:
                    while process.poll() is None:
                        if check:
                            check()
                        if time.monotonic() > deadline:
                            raise subprocess.TimeoutExpired(command, 300)
                        try:
                            process.wait(timeout=0.25)
                        except subprocess.TimeoutExpired:
                            continue
                    if process.returncode:
                        raise ValueError("Reference manifest decoding failed")
                finally:
                    if process.poll() is None:
                        process.kill()
                        process.wait()
        if _sha(path) != manifest["sha256"]:
            raise ValueError("Reference manifest changed while decoding")
        with target.open(encoding="utf-8", newline="") as handle:
            yield csv.DictReader(handle, delimiter="\t")


def _boolean(raw):
    if raw not in ("True", "False"):
        raise ValueError("Invalid manifest boolean")
    return raw == "True"


def _source_rows(model, build, pid):
    with _open(model) as stream:
        metadata = {}
        for line in stream:
            if not line.startswith("#"):
                if metadata.get("pgs_id") != pid or metadata.get("HmPOS_build") != build:
                    raise ValueError("Model identity does not match manifest")
                try:
                    metadata["scholion_formula"] = weight_formula(line.rstrip("\r\n").split("\t"))
                except ValueError as error:
                    raise UnsupportedReferenceFormula(str(error)) from error
                yield metadata
                yield from csv.DictReader(itertools.chain([line], stream), delimiter="\t")
                return
            if "=" in line:
                k, v = line.lstrip("#").strip().split("=", 1)
                metadata[k] = v
        raise ValueError("Empty scoring source")


def _par_bounds(build):
    return ((10001, 2781479), (155701383, 156030895)) if build == "GRCh38" else ((60001, 2699520), (154931044, 155260560))


def _reference_coordinate(row):
    """The reference labels X pseudoautosomal rows PAR1/PAR2, at X positions."""
    chrom = _contig(row["hm_chr"])
    panel = _contig(row["panel_chrom"])
    pos = int(row["hm_pos"])
    if panel in ("PAR1", "PAR2"):
        start, end = _par_bounds("GRCh38")[int(panel[-1]) - 1]
        if chrom != "X" or not start <= pos <= end:
            raise ValueError("Manifest pseudoautosomal coordinate mismatch")
    elif panel != chrom:
        raise ValueError("Manifest panel contig mismatch")
    if not chrom or pos <= 0:
        raise ValueError("Invalid manifest coordinate")
    return chrom, str(pos)


def _entry(row, original, pid, weight, review, index):
    """Verify each row against the exact source, including the reference allele."""
    if isinstance(weight, tuple) and ("effect_weight" in row or not all(column in row for column in DOSAGE_COLUMNS)):
        raise UnsupportedReferenceFormula("The additive effect weight manifest does not implement genotype-specific weights")
    _reference_coordinate(row)
    ref, alt = row["panel_ref"], row["panel_alt"]
    effect = original["effect_allele"].upper()
    flipped, effect_is_alt = _boolean(row["strand_flipped"]), _boolean(row["effect_is_alt"])
    role = row["role"]
    if (row["pgs_id"] != pid or _contig(row["hm_chr"]) != _contig(original["hm_chr"])
            or int(row["hm_pos"]) != int(original["hm_pos"]) or int(row["hm_pos"]) <= 0
            or role not in ("scored", "other_alt_subtracted") or not ref or not alt or ref == alt
            or not set(ref + alt) <= _BASES or row["effect_allele"].upper() != effect):
        raise ValueError("Manifest row differs from scoring source")
    if flipped and (len(effect) != 1 or len(ref) != 1 or len(alt) != 1
                    or role == "scored" and ref.translate(_COMPLEMENT) == alt):
        raise ValueError("Invalid reverse-strand manifest row")
    target = effect.translate(_COMPLEMENT) if flipped else effect
    if isinstance(weight, tuple):
        if role != "scored" or "effect_weight" in row or not all(column in row for column in DOSAGE_COLUMNS):
            raise UnsupportedReferenceFormula("The additive effect weight manifest does not implement genotype-specific weights")
        w = tuple(float(row[column]) for column in DOSAGE_COLUMNS)
        if any(not math.isfinite(actual) or not math.isclose(actual, expected, abs_tol=1e-12, rel_tol=1e-12)
               for actual, expected in zip(w, weight)):
            raise ValueError("Manifest genotype-specific weight differs from scoring source")
    else:
        if any(column in row for column in DOSAGE_COLUMNS) or "effect_weight" not in row:
            raise UnsupportedReferenceFormula("Manifest and source weight formulas differ")
        w = float(row["effect_weight"])
        if not math.isfinite(w) or not math.isclose(w, weight if role == "scored" else -weight, abs_tol=1e-12, rel_tol=1e-12):
            raise ValueError("Manifest weight differs from scoring source")
    if role == "other_alt_subtracted":
        if not effect_is_alt or target != ref:
            raise ValueError("Invalid additional ALT subtraction")
    elif target != (alt if effect_is_alt else ref):
        raise ValueError("Manifest effect allele does not match panel")
    # True palindromes are still uncertain unless the original direction was
    # independently reviewed or the genotype contribution is invariant.
    palindrome = len(ref) == len(alt) == 1 and ref.translate(_COMPLEMENT) == alt
    direction = review.direction(index + 1)
    conflict = direction == "conflict" or (direction == "reverse" and not flipped) or (direction == "forward" and flipped)
    # An authored other allele is stronger than an inferred target-side letter.
    other = (original.get("other_allele") or "").upper()
    if other and set(other) <= _BASES and role == "scored":
        oriented = other.translate(_COMPLEMENT) if flipped else other
        if oriented != (ref if effect_is_alt else alt):
            conflict = True
    return ref, alt, effect_is_alt, w, palindrome and direction is None, role, flipped, conflict


def _ploidy(chrom, pos, sex, build="GRCh38"):
    if chrom in _AUTOSOMES or chrom == "X" and any(low <= int(pos) <= high for low, high in _par_bounds(build)):
        return 2, False
    if chrom == "X" and sex in ("male", "female"):
        return (1 if sex == "male" else 2), True
    if chrom == "Y" and sex == "male":
        return 1, True
    return None, True


def _panel_dosage(ref, alt, records, ploidy, *, allow_other_snp=False):
    exact = [r for r in records if r[0] == ref]
    if not exact:
        return None, "allele_mismatch" if records else "missing_position"
    if ploidy == 2:
        if len(exact) == 1 and len(ref) == len(alt) == 1 and ref in _BASES and alt in _BASES and ref != alt:
            _, alts, gt = exact[0]
            if tuple(alts) == (alt,) and len(gt) == 2 and all(type(i) is int and i in (0, 1) for i in gt):
                dose = gt.count(1)
                return dose, "carried" if dose else "zero"
        dose, reason = dosage(alt, ref, exact, allow_flip=False)
        if dose is not None or not allow_other_snp or len(ref) != 1 or len(alt) != 1:
            return dose, reason
        # A complete, single SNP genotype proves zero copies of a different
        # SNP allele at that exact site. Split or conflicting records do not.
        distinct = {(r, tuple(a), tuple(g)) for r, a, g in records}
        if len(distinct) == 1:
            r, alts, gt = next(iter(distinct))
            site = (r, *alts)
            if (r == ref and len(gt) == 2 and all(0 <= i < len(site) for i in gt)
                    and all(len(site[i]) == 1 and site[i] in _BASES for i in gt)):
                return sum(site[i] == alt for i in gt), "read"
        return None, reason
    if ploidy != 1:
        return None, "sex_ploidy_unverified"
    calls = set()
    for r, alts, indices in exact:
        if len(indices) != 1:
            return None, "sex_ploidy_unverified"
        n, why = dosage(alt, ref, [(r, alts, [indices[0], indices[0]])], allow_flip=False)
        if n is None:
            return None, why
        calls.add(n // 2)
    return (next(iter(calls)), "read") if len(calls) == 1 else (None, "conflicting_calls")


def _manifest_groups(source, rows, *, strict_quality=False):
    groups = itertools.groupby(rows, key=lambda x: int(x["scoring_row"]))
    while True:
        batch = []
        for index, group in itertools.islice(groups, 512):
            batch.append((index, list(group)))
        if not batch:
            return
        coordinates = [_reference_coordinate(g[0]) for _, g in batch]
        primary = [key for key in coordinates if key[0] in PRIMARY_CONTIGS]
        if hasattr(source, "get_many"):
            calls = source.get_many(primary, strict_quality=True) if strict_quality else source.get_many(primary)
        else:
            calls = {key: source.get(*key, allow_haploid=True, strict_quality=True) if strict_quality
                     else source.get(*key, allow_haploid=True) for key in primary}
        for (index, group), key in zip(batch, coordinates):
            yield index, group, calls.get(key, [])


def score(source, model, build, pid, manifest, rows, quality, check=None, reference_model=None, subset_reference=None):
    """Calculate an exact reference subset and bounds for unread contributions."""
    reference_model = reference_model or model
    if _sha(reference_model) != manifest["scoring_source_sha256"]:
        raise ValueError("Reference scoring file checksum mismatch")
    stamp = model.stat()
    model_hash = _sha(model) if build != "GRCh38" else manifest["scoring_source_sha256"]
    reference_stamp = reference_model.stat()
    read_model = _source_rows(reference_model, "GRCh38", pid)
    metadata = next(read_model)
    formula = metadata["scholion_formula"]
    genotype_specific = formula == DOSAGE_FORMULA
    if product_model(pid, metadata.get("weight_type")):
        raise UnsupportedReferenceFormula("Multiplicative source requires its own reference formula")
    cross_build = build == "GRCh37"
    subset = None
    if subset_reference and not cross_build and formula == ADDITIVE_FORMULA:
        from .pgs_subset_reference import FixedSubset
        subset = FixedSubset(subset_reference, manifest)
    strict_quality = genotype_specific or subset is not None
    mapping_digest = hashlib.sha256()
    if cross_build:
        personal = _source_rows(model, build, pid)
        local_metadata = next(personal)
        if any(local_metadata.get(key) != metadata.get(key) for key in ("pgs_id", "genome_build", "weight_type", "scholion_formula")):
            raise ValueError("Cross-build model metadata differs")
        originals = itertools.zip_longest(read_model, personal)
    else:
        originals = ((row, row) for row in read_model)
    from .core import profile_sex
    sex = profile_sex()
    sex_records = sex_read = 0
    review = ModelOrientation(model_hash, build, pid)
    counts = Counter(); parts = []; low = []; high = []; total_mass = matched_mass = 0.0
    group_iter = ((index, list(group), []) for index, group in itertools.groupby(rows, key=lambda x: int(x["scoring_row"]))) if cross_build else _manifest_groups(source, rows, strict_quality=strict_quality)
    group = next(group_iter, None)
    total = matched = manifest_count = scored_count = flipped_count = 0
    original_mass = read_primary_mass = 0.0
    read_digest = hashlib.sha256()
    for index, (original, personal_row) in enumerate(originals):
        if original is None or personal_row is None:
            raise ValueError("Cross-build model row counts differ")
        if cross_build and {k: v for k, v in original.items() if not k.startswith("hm_")} != {k: v for k, v in personal_row.items() if not k.startswith("hm_")}:
            raise ValueError("Cross-build original scoring row differs")
        if check and index % 4096 == 0:
            check()
        total += 1
        # Check *every* original term, including rows the upstream matcher omitted.
        # A matched-row receipt alone cannot establish formula compatibility.
        if active_model_flags(original):
            raise UnsupportedReferenceFormula("Original model contains terms unsupported by the published reference formula")
        contributions, mass = model_contributions(original)
        original_mass += mass
        if group is None or group[0] > index:
            continue
        if group[0] != index:
            raise ValueError("Manifest row indices are not ordered")
        weight = contributions if genotype_specific else float(original["effect_weight"])
        entries = [_entry(row, original, pid, weight, review, index) for row in group[1]]
        in_subset = subset is not None and subset.includes(index)
        if in_subset and (len(entries) != 1 or entries[0][5] != "scored" or
                          len(entries[0][0]) != 1 or len(entries[0][1]) != 1 or
                          entries[0][0].translate(_COMPLEMENT) == entries[0][1]):
            raise ValueError("Fixed subset contains an unsupported reference row")
        manifest_count += len(entries)
        primary = [e for e in entries if e[5] == "scored"]
        if len(primary) != 1 or len({(e[0], e[1]) for e in entries}) != len(entries) or len({e[0] for e in entries}) != 1:
            raise ValueError("Manifest has duplicate or missing scored row")
        scored_count += 1
        flipped_count += int(primary[0][6])
        chrom, pos = _contig(personal_row.get("hm_chr") or ""), str(personal_row.get("hm_pos") or "")
        if cross_build:
            # Both authoritative harmonized files must identify the same original
            # variant. Use the local build's coordinates and require the exact
            # forward panel alleles; ambiguous or changed anchors remain unread.
            mapping_digest.update(f"{index}:{original['hm_chr']}:{original['hm_pos']}:{chrom}:{pos}\n".encode())
            same_rs = not original.get("hm_rsID") or original.get("hm_rsID") == personal_row.get("hm_rsID")
            identified = bool(original.get("rsID") or original.get("chr_name") and original.get("chr_position") or original.get("hm_rsID") and same_rs)
            if not identified or chrom != _contig(original["hm_chr"]) or not same_rs or not pos.isdigit() or int(pos) < 1:
                records = []
            else:
                records = (source.get(chrom, pos, allow_haploid=True, strict_quality=True) if genotype_specific
                           else source.get(chrom, pos, allow_haploid=True))
        else:
            records = group[2]
        primary_contig = chrom in PRIMARY_CONTIGS
        ploidy, sex_specific = _ploidy(chrom, pos, sex, build) if primary_contig and pos.isdigit() else (None, False)
        if genotype_specific and sex_specific:
            raise UnsupportedReferenceFormula("Genotype-specific reference ploidy is not verified for sex-linked terms")
        if sex_specific:
            sex_records += len(entries)
        known_panel = {allele for e in entries for allele in e[:2]}
        novel_ref_effect = False
        if not primary[0][2]:
            for ref, alts, gt in records:
                if ref != primary[0][0]:
                    continue
                alleles = [ref, *alts]
                if any(0 <= i < len(alleles) and alleles[i] not in known_panel for i in gt):
                    novel_ref_effect = True
        resolved = True
        for ref, alt, is_alt, w, ambiguous, _role, _, conflict in entries:
            per_dose_mass = max(map(abs, w)) if genotype_specific else abs(w)
            total_mass += per_dose_mass
            copies, why = _panel_dosage(ref, alt, records, ploidy, allow_other_snp=not novel_ref_effect) if primary_contig else (None, "non_primary_contig")
            if novel_ref_effect:
                copies, why = None, "unsupported_personal_alt"
            wrong_ploidy = [gt for _, _, gt in records if gt and len(gt) != ploidy] if sex_specific else []
            if sex_specific and (ploidy is None or wrong_ploidy):
                # A duplicated homozygous VCF call cannot prove a haploid dose.
                # Keep its full possible contribution as missing. A discordant
                # genotype or no explicit sex-specific reads blocks the scale.
                duplicated = ploidy == 1 and wrong_ploidy and all(len(gt) == 2 and gt[0] == gt[1] for gt in wrong_ploidy)
                copies, why = None, "sex_ploidy_unread" if duplicated else "sex_ploidy_unverified"
            invariant = (genotype_specific and ploidy == 2 and copies is not None and w[copies] == w[2 - copies])
            if conflict or (copies is not None and ambiguous and (ploidy != 2 or copies != 1) and not invariant):
                copies, why = None, "strand_ambiguous"
            if in_subset:
                if chrom not in _AUTOSOMES or ploidy != 2:
                    raise ValueError("Fixed subset contains a non-autosomal term")
                subset.observe(w, copies, is_alt)
            if copies is None:
                counts[why] += 1
                possible = w if genotype_specific else (0.0, (ploidy or 2) * w)
                # Include the upstream missing-call baseline 0 as well as every possible called genotype.
                low.append(min(0.0, *possible)); high.append(max(0.0, *possible)); resolved = False
            else:
                dose = copies if is_alt else ploidy - copies
                parts.append(w[dose] if genotype_specific else w * dose)
                if sex_specific:
                    sex_read += 1
                matched_mass += per_dose_mass
                counts["read_manifest_record"] += 1
                read_digest.update(f"{index}:{ref}:{alt}:{_role}\n".encode())
        matched += int(resolved)
        if resolved:
            read_primary_mass += mass
        group = next(group_iter, None)
    if (group is not None or total != quality[2] or scored_count != quality[1]
            or manifest_count != manifest["n_rows"] or flipped_count != manifest["variants_strand_flipped"]):
        raise ValueError("Manifest row counts differ from reference quality record")
    after = model.stat(); current = source.path.stat(); ref_after = reference_model.stat()
    if (stamp.st_size, stamp.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or source.stat != (current.st_size, current.st_mtime_ns) or (reference_stamp.st_size, reference_stamp.st_mtime_ns) != (ref_after.st_size, ref_after.st_mtime_ns):
        raise ValueError("Scoring input changed during manifest calculation")
    value = math.fsum(parts)
    evidence = {"policy": POLICY, "score_formula": formula, "sha256": manifest["sha256"], "scoring_source_sha256": manifest["scoring_source_sha256"],
                "scoring_file_sha256": manifest["scoring_file_sha256"], "scored_rows": scored_count,
                "manifest_records": manifest_count, "read_records": counts["read_manifest_record"], "read_rows_sha256": read_digest.hexdigest(),
                "read_scored_rows": matched, "reference_weight_coverage": matched_mass / total_mass if total_mass else 0.0,
                "sex_ploidy_unverified": counts["sex_ploidy_unverified"] + int(bool(sex_records and not sex_read)),
                "sex_records": sex_records, "sex_read_records": sex_read,
                "reference_sex": sex if sex_records and sex_read else None,
                "reference_x_coding": "copies" if sex_records and sex_read else None,
                "strand_flipped": flipped_count, "missing_score_bounds": [math.fsum([value, *low]), math.fsum([value, *high])],
                "scores_version": manifest["scores_version"], "matched_rows_version": manifest["matched_rows_version"]}
    if cross_build:
        evidence.update(personal_model_sha256=model_hash, cross_build_mapping_sha256=mapping_digest.hexdigest(), reference_build="GRCh38")
    witness = {"checked": not counts["strand_ambiguous"], "score_formula": formula, "algorithm": ALGORITHM,
               "input_sha256": source.sha256, "input_vcf": str(source.path.resolve()), "model_sha256": model_hash,
               "sample": source.sample, "genome_build": build, "input_stat": {"size": source.stat[0], "mtime_ns": source.stat[1]},
               "model_stat": {"size": stamp.st_size, "mtime_ns": stamp.st_mtime_ns}, "counts": dict(counts), "variants_total": total,
               "variants_matched": matched, "absent_positions_imputed": 0, "matched_reference": evidence,
               "allele_orientation": {"model_forward_verified": review.whole, "pgs_id": pid, "review_signature": review.signature,
                                       "decisions": {"reference_manifest_flips": flipped_count}, "unresolved_rows": counts["strand_ambiguous"],
                                       "unresolved_examples": [], "measured_score_bounds": None}}
    if subset is not None:
        witness["fixed_subset_reference"] = subset.receipt(total)
    return {"score": value, "variants_total": total, "variants_matched": matched,
            "match_rate": matched / total, "weight_mass_total": original_mass, "weight_mass_matched": read_primary_mass,
            "weight_mass_coverage": min(read_primary_mass / original_mass, matched_mass / total_mass) if original_mass and total_mass else 0.0, "scoring_validation": witness,
            "model_harmonized_build": build, "model_original_build": metadata.get("genome_build"),
            "genome_build": build, "detected_genome_build": build}


def score_model(source, model, build, pid, cache, check=None):
    from .pgs_reference_revision import model as reference_model
    manifest = descriptor(pid, build)
    if manifest is None:
        return None
    if build == "GRCh37":
        from .prs_recompute import _model_file
        model38 = _model_file(pid, "GRCh38", None)
    else:
        model38 = model
    if _sha(model38) != manifest["scoring_source_sha256"]:
        return None
    path = local_file(pid, manifest, cache, check)
    with decoded(path, manifest, check) as rows:
        record = reference_model(pid)
        return score(source, model, build, pid, manifest, rows, record["quality"], check, model38,
                     record.get("fixed_subset_reference"))


def preparation_manifest(model, build, pid, model_hash=None):
    """Select the exact target set used by both preparation and its checkpoint."""
    from .core import _read_knowledge
    manifest = descriptor(pid, build)
    if build != "GRCh38" or manifest is None or (model_hash or _sha(model)) != manifest["scoring_source_sha256"]:
        return None
    if any(ref.get("pgs_id") == pid and not ref.get("review_required")
           and (ref.get("model_sha256_by_build") or {}).get(build) == manifest["scoring_source_sha256"]
           for ref in _read_knowledge("prs_references.json").get("references", [])):
        return None
    return manifest


def missing_targets(source, model, build, pid, cache, stop=None):
    """Prepare only loci used by the exact published scale, when available."""
    from .core import profile_sex
    manifest = preparation_manifest(model, build, pid)
    if manifest is None:
        return None
    try:
        path = local_file(pid, manifest, cache, stop)
        pending = set()
        sex = profile_sex()
        source_rows = _source_rows(model, build, pid)
        try:
            formula = next(source_rows)["scholion_formula"]
        finally:
            source_rows.close()
        with decoded(path, manifest, stop, preparation=True) as rows:
            for i, (_, group, records) in enumerate(_manifest_groups(source, rows, strict_quality=formula == DOSAGE_FORMULA)):
                if stop and i % 512 == 0:
                    stop()
                first = group[0]
                chrom, pos = _reference_coordinate(first)
                if chrom not in PRIMARY_CONTIGS:
                    continue
                ploidy, _ = _ploidy(chrom, pos, sex)
                if ploidy is None:
                    continue
                for row in group:
                    dose, reason = _panel_dosage(row["panel_ref"], row["panel_alt"], records, ploidy)
                    if dose is None and (reason != "sex_ploidy_unverified" or ploidy == 1 and not any(
                            len(gt) == 2 and gt[0] != gt[1] for _, _, gt in records)):
                        pending.add((chrom, int(pos)))
                        break
        return pending
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return None
