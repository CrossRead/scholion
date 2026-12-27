"""Installed-package PGS recalculation: local inputs, pinned models, atomic report.

Reading results never starts this operation. Public weights are fetched only
on confirmation; genotypes stay local. Missing calls can be filled from a
matching BAM, one chromosome at a time, without preparing the whole genome.
"""
from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
import shutil
import subprocess
import time
import tempfile
import gzip

from . import core, genome, population, prs, sites
from .i18n import t as _t
from .pgs_orientation import ModelOrientation, _row_bitmap
from .pgs_scoring import ScoringVCF, _open, _row_value, _sha, model_alleles, model_coordinate, reviewed_indels


class Stopped(Exception):
    """Cancellation before publication of a complete profile report."""


def _check(stop):
    from . import container
    container.gate()
    if stop is not None and stop():
        raise Stopped()


def _input():
    """Only explicitly connected paths or paths belonging to the selected profile."""
    named = core.patient_source_env("SCHOLION_PRS_VCF")
    if named:
        return Path(named).expanduser()
    connected = genome.vcf_path()
    old = core.prs_results().get("_meta") or {}
    candidates = []
    if connected:
        previous = old.get("connected_genome")
        changed = previous and (previous.get("path") != str(connected.resolve()) or
                               previous.get("stat") != _stamp(connected))
        if changed:
            return connected
        directory = genome.sites_directory(connected)
        candidates = [str(directory / "scoring_sites.recomputed.vcf.gz"),
                      str(directory / "scoring_sites.vcf.gz")]
    candidates = [old.get("last_recalculation_input_vcf"), old.get("input_vcf"), *candidates]
    if connected:
        candidates.append(str(connected))
    try:
        expected_samples = population.samples(connected) if connected else []
    except (OSError, ValueError, EOFError):
        expected_samples = []
    for name in candidates:
        if name and Path(name).expanduser().is_file() and core.patient_source_allowed("genome_vcf", Path(name).expanduser()):
            path = Path(name).expanduser()
            if connected and path != connected:
                try:
                    if not expected_samples or population.samples(path) != expected_samples:
                        continue
                except (OSError, ValueError, EOFError):
                    continue
            if connected and path != connected and core.managed_patient_sources():
                if not core.patient_source_allowed("genome_vcf", path.parent) or not genome.matching_site_sample(connected, path):
                    continue
            return path
    return None


def _traits(only=None):
    traits, _ = prs._sex_filtered(prs._load_traits())
    if only:
        traits = [t for t in traits if t.get("term") in only]
    return traits


def _update_selection(only):
    """For a reference correction, keep already-checked unrelated traits intact."""
    if only is not None:
        return only
    stored = core.prs_results()
    if stored.get("traits"):
        status = recalculation_status(stored)
        if status.get("reason") == "reference_revision_changed" and status.get("affected_terms"):
            return status["affected_terms"]
    return None


def preflight(only=None, *, cached=False):
    """Cheap readiness, not a full score or an implicit population assignment."""
    path = _input()
    panel = prs.resolve_superpopulation()
    traits = _traits(_update_selection(only))
    pins = prs._pinned_models()
    selected = [t for t in traits if (pins.get(t.get("term")) or {}).get("pgs_id")]
    result = {"status": "ready", "reason": None, "vcf": str(path) if path else None,
              "traits": len(selected), "unavailable_models": [t["term"] for t in traits if t not in selected],
              "reviewed_alternatives": sum(len(prs.alternative_models(pins[t["term"]], panel["value"]))
                                           for t in selected),
              "population": panel, "assembly": None}
    def refuse(reason):
        result.update(status="needs_input", reason=reason, message=_t("prs.recompute." + reason))
        return result
    if path is None or not path.is_file():
        return refuse("no_input")
    try:
        genome.assembly_evidence.cache_clear()
        build = genome.assembly_evidence(str(path)).get("assembly")
        result["assembly"] = build
        if build not in ("GRCh37", "GRCh38"):
            return refuse("build_unknown")
        samples = population.samples(path)
        if len(samples) != 1:
            return refuse("sample_mismatch")
        connected = genome.vcf_path()
        check = core.ancestry_check()
        expected = check.get("samples") or (population.samples(connected) if connected else [])
        if expected and samples != expected:
            return refuse("sample_mismatch")
    except (OSError, ValueError, EOFError):
        return refuse("invalid_vcf")
    if panel["source"] == "default":
        return refuse("population_unknown")
    if not selected:
        return refuse("no_models")
    if not cached and not shutil.which("uvx"):
        return refuse("no_uvx")
    result["message"] = _t("prs.recompute.ready")
    from . import gene_region
    bam, reference = gene_region.bam_path(), gene_region.reference_path()
    if bam:
        req = {"vcf": str(path), "bam": str(bam), "reference": str(reference) if reference else None,
               "bcftools": shutil.which("bcftools")}
        reason = sites.refusal(req)
        result["bam_preparation"] = {"available": reason is None, "reason": reason}
        if reason:
            result["message"] += " " + _t("recompute.why." + reason)
    return result


def recalculation_status(data):
    """A changed input/population, not an application version, invalidates reuse."""
    from .pgs_results import _checked_alternative
    from .pgs_validation import recalculation_status as scoring_status, validate
    rows = data.get("traits", [])
    pins = prs._pinned_models()
    applicable = [row for row in rows if (pins.get(row.get("term")) or {}).get("pgs_id")]
    meta = data.get("_meta") or {}
    result = scoring_status(applicable, meta.get("superpopulation"))
    connected = genome.vcf_path()
    selected = {t["term"] for t in _traits() if (pins.get(t.get("term")) or {}).get("pgs_id")} if connected else set()
    if not rows and selected:
        return {"required": True, "traits": len(selected), "reason": "not_calculated"}
    new_terms = selected - {row.get("term") for row in rows}
    previous = meta.get("connected_genome")
    if connected and previous and (str(connected.resolve()) != previous.get("path") or
                                   _stamp(connected) != previous.get("stat")):
        return {"required": True, "traits": len(rows), "reason": "input_changed"}
    panel = prs.resolve_superpopulation()
    if (meta.get("superpopulation") and panel["source"] != "default"
            and meta["superpopulation"] != panel["value"]):
        return {"required": True, "traits": len(rows), "reason": "population_changed"}
    changed_terms = set(result["affected_terms"])
    stale_terms = set()
    search_terms = set()
    for row in applicable:
        term = row["term"]
        witness = row.get("scoring_validation")
        witness = witness if isinstance(witness, dict) else {}
        build = witness.get("genome_build")
        primary = pins[term]["pgs_id"]
        alternatives = prs.alternative_models(pins[term], panel["value"])
        used = row.get("pgs_id")
        alternate_used = row.get("model_selection") == "reviewed_alternative"
        changed_model = used != primary and (
            not alternate_used or used not in alternatives or
            not _checked_alternative(row, row.get("primary_model"), pins[term], panel["value"],
                                     allow_reference_refresh=True))
        if build in ("GRCh37", "GRCh38") and not changed_model:
            try:
                model = prs._model_path(row["pgs_id"], build)
                changed_model = _model_file_changed(model, witness)
            except (OSError, ValueError, RuntimeError):
                changed_model = True
        path = witness.get("input_vcf")
        changed_input = path and witness.get("input_stat") and Path(path).is_file() and _stamp(Path(path)) != witness["input_stat"]
        if used == "PGS000319" and not changed_model and not changed_input:
            from .pgs_matched_rank import needs_recalculation
            if needs_recalculation(row, panel["value"]):
                if not result.get("reason"):
                    result["reason"] = "matched_reference"
                changed_terms.add(term)
        if changed_model or changed_input:
            changed_terms.add(term)
            stale_terms.add(term)
            result["reason"] = "model_changed" if changed_model else "input_changed"
        if (set(row.get("alternative_attempts") or {}) != set(alternatives)
                and (pins[term].get("scientific_review") or
                     not validate(row, expected_ancestry=panel["value"])["reliable"])):
            search_terms.add(term)
    if not changed_terms:
        if search_terms:
            result["reason"] = "reviewed_alternatives"
        elif new_terms:
            result["reason"] = "new_traits"
    changed_terms.update(search_terms | new_terms)
    if changed_terms:
        result.update(required=True, traits=len(changed_terms), affected_terms=sorted(changed_terms),
                      stale_terms=sorted(stale_terms))
    return result


def _stamp(path):
    try:
        stat = path.stat()
    except OSError:
        return None
    return {"size": stat.st_size, "mtime_ns": stat.st_mtime_ns}


@lru_cache(maxsize=256)
def _model_digest(path, identity):
    # The cache key includes the file identity so revisiting a card is cheap.
    return _sha(path)


def _model_file_changed(path, witness):
    prior = witness.get("model_stat")
    if not prior:
        return False
    try:
        stat = path.stat()
    except FileNotFoundError:
        # A cache eviction alone does not invalidate a previously checked score.
        return False
    except OSError:
        return True
    if stat.st_size != prior.get("size"):
        return True
    if stat.st_mtime_ns == prior.get("mtime_ns"):
        return False
    if not witness.get("model_sha256"):
        return True
    try:
        identity = (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
        return _model_digest(path, identity) != witness["model_sha256"]
    except OSError:
        return True


def _model_rows(path, build):
    meta, header = {}, None
    index = 0
    with _open(path) as stream:
        for line in stream:
            if line.startswith("#"):
                if "=" in line:
                    key, val = line.lstrip("#").strip().split("=", 1)
                    meta[key] = val
                continue
            if header is None:
                header = line.rstrip().split("\t")
                if meta.get("HmPOS_build") != build or not {"hm_chr", "hm_pos", "effect_allele"} <= set(header):
                    raise ValueError("Model coordinates are not verified for " + build)
                continue
            index += 1
            row = dict(zip(header, line.rstrip("\n").split("\t")))
            coordinate, _ = model_coordinate(row, meta.get("pgs_id") or Path(path).name)
            if coordinate is not None:
                yield coordinate[0], coordinate[1], row, index, meta.get("pgs_id")
    if header is None:
        raise ValueError("Empty model file")


def _complete_model(path, expected=None):
    """A short gzip prefix is not a scoring file, even when its header parses."""
    if expected and _sha(path) == expected:
        return True
    try:
        with gzip.open(path, "rb") as stream:
            while stream.read(1024 * 1024):
                pass
        return True
    except (OSError, EOFError):
        return False


def _model_file(pid, build, stop):
    path, legacy = prs._model_cache_paths(pid, build)
    from . import net
    from .pgs_manifest import descriptor, download_public
    manifest = descriptor(pid, build) if build == "GRCh38" else None
    expected = manifest.get("scoring_source_sha256") if manifest else None
    old_digest = _sha(path) if path.is_file() and expected and not net.offline() else None
    refresh = old_digest is not None and old_digest != expected
    if path.is_file() and not refresh:
        if expected and not _complete_model(path, expected):
            raise ValueError("Cached scoring file is incomplete; recalculate with network access")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    url = (f"https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/{pid}/ScoringFiles/"
           f"Harmonized/{pid}_hmPOS_{build}.txt.gz")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temp = Path(output.name)
        try:
            # Older releases kept the exact file in the sidecar cache. Copy it
            # before the upgraded sidecar replaces its gzip with a parquet.
            if legacy.is_file() and not refresh and (net.offline() or expected is None or _sha(legacy) == expected):
                with legacy.open("rb") as response:
                    shutil.copyfileobj(response, output)
            elif net.offline():
                raise ValueError(_t("prs.recompute.model_missing", id=pid))
            else:
                download_public(url, output, lambda: _check(stop))
            output.close()
            if not _complete_model(temp, expected):
                raise ValueError("Incomplete public scoring file")
            if next(iter(_model_rows(temp, build)), None) is None:
                raise ValueError("Empty downloaded model")
            if refresh:
                if _sha(temp) != expected:
                    if not _complete_model(path, expected):
                        raise ValueError("Cached scoring file is incomplete and the updated source differs")
                    return path  # retain the old source, which cannot match the new reference
                history = prs._cache_child(path.parent, "history", f"{pid}_{build}_{old_digest}.txt.gz")
                history.parent.mkdir(parents=True, exist_ok=True)
                if not history.is_file():
                    shutil.copyfile(path, history)
            os.replace(temp, path)
        except (OSError, ValueError):
            if not refresh or not _complete_model(path, expected):
                raise
            return path
        finally:
            output.close()
            temp.unlink(missing_ok=True)
    return path


def _models(traits, build, progress, stop, alternatives=None):
    """Fetch only public files. A missing optional model leaves the panel usable."""
    pins = prs._pinned_models()
    primary = {pins[t["term"]]["pgs_id"] for t in traits if t["term"] in pins}
    alternate = set(alternatives or ())
    paths = []
    requested = sorted(primary) + sorted(alternate - primary)
    for i, pid in enumerate(requested):
        _check(stop)
        if progress:
            progress(i, len(requested), _t("prs.recompute.model", id=pid))
        try:
            path = _model_file(pid, build, stop)
        except (OSError, ValueError, EOFError):
            if pid in primary:
                raise
            continue
        paths.append(path)
    return paths


def _missing(vcf, models, build, stop, progress=None, optional=()):
    missing = set()
    source = ScoringVCF(vcf)
    try:
        for i, path in enumerate(models):
            _check(stop)
            file_pid = Path(path).name.split("_")[0]
            if progress:
                progress(i, len(models), _t("prs.recompute.scan", id=file_pid))
            from .pgs_manifest import missing_targets
            targets = missing_targets(source, path, build, file_pid, prs._cache_root(), lambda: _check(stop))
            if targets is not None:
                missing.update(targets)
                continue
            review = None
            pending = set()
            try:
                for chrom, pos, row, index, pid in _model_rows(path, build):
                    if review is None:
                        review = ModelOrientation(_sha(path), build, pid)
                    records = source.get(chrom, str(pos))
                    if not records:
                        pending.add((chrom, pos))
                        continue
                    effect, other = model_alleles(row)
                    _, status, _, _ = _row_value(effect, other, records, (0, 1, 2), review, index)
                    if status in ("no_call", "allele_mismatch", "allele_not_observed", "conflicting_calls"):
                        pending.add((chrom, pos))
            except (OSError, ValueError, EOFError):
                if file_pid not in optional:
                    raise
                continue
            missing.update(pending)
    finally:
        source.close()
    return missing


def _run_cancellable(commands, stop):
    """Bounded local subprocesses; no stdout/stderr pipe can fill unnoticed."""
    processes, errors = [], []
    try:
        for i, argv in enumerate(commands):
            _check(stop)
            err = tempfile.TemporaryFile()
            errors.append(err)
            previous = processes[-1] if processes else None
            process = subprocess.Popen(argv, stdin=previous.stdout if previous else subprocess.DEVNULL,
                                       stdout=subprocess.PIPE if i < len(commands) - 1 else subprocess.DEVNULL,
                                       stderr=err)
            if previous and previous.stdout is not None:
                previous.stdout.close()
            processes.append(process)
        while any(p.poll() is None for p in processes):
            _check(stop)
            time.sleep(0.1)
        tails = []
        for err in errors:
            err.seek(0)
            tails.append(err.read()[-600:].decode("utf-8", "replace"))
        return {"rc": next((p.returncode for p in processes if p.returncode), 0),
                "stderr": "\n".join(tails)}
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
        for err in errors:
            err.close()


def _reviewed_indel_targets(models, build, missing):
    """Return exact sequence pairs only for source-reviewed model rows."""
    registry = core._read_knowledge("prs_references.json")
    anchors = registry.get("indel_anchor_reviews", ())
    ids = {review.get("pgs_id") for review in
           (*registry.get("indel_reference_reviews", ()), *anchors)}
    targets = {}
    conflicts = set()
    for path in models:
        pid = Path(path).name.split("_")[0]
        if pid not in ids:
            continue
        digest = _sha(path)
        proof = reviewed_indels(pid, build, digest)
        bitmaps = []
        for review in anchors:
            if (review.get("pgs_id") == pid and review.get("genome_build") == build
                    and review.get("model_sha256") == digest and review.get("source")
                    and review.get("checked_on") and review.get("reference_allele_field") == "other_allele"):
                bits = _row_bitmap(review)
                if bits:
                    bitmaps.append(bits)
        for chrom, pos, row, index, _ in _model_rows(path, build):
            if (chrom, pos) not in missing:
                continue
            if index in proof:
                claim = proof[index]
                pair = claim["ref"], claim["alt"]
                if ((claim.get("chromosome"), claim.get("position")) != (chrom, pos)
                        or set(pair) != set(model_alleles(row))):
                    continue
            elif any((index - 1) // 8 < len(bits) and bits[(index - 1) // 8] & (1 << ((index - 1) % 8))
                     for bits in bitmaps):
                alt, ref = model_alleles(row)
                if not alt or not ref or len(alt) == len(ref) or not set(alt + ref) <= set("ACGT"):
                    continue
                pair = ref, alt
            else:
                continue
            if (chrom, pos) in targets and targets[chrom, pos] != pair:
                conflicts.add((chrom, pos))
            targets[chrom, pos] = pair
    return {key: pair for key, pair in targets.items() if key not in conflicts}


def _recall_indels(part, chrom, actual, targets, fa, bam, reference, work, execute):
    """Re-call exact reviewed alleles when all-site calling produced a short REF.

    Preserve any normal alternate call. Only a complete REF-only call can be
    replaced here, and the constrained output must pass the same quality gate.
    """
    if not targets or not shutil.which("bgzip") or not shutil.which("tabix"):
        return part
    normal = work / f"{chrom}.normal.tsv"
    execute([["bcftools", "query", "-f", "%POS\t%REF\t%ALT[\t%GT]\n", "-o", str(normal), str(part)]])
    calls = {}
    for line in normal.read_text(encoding="utf-8").splitlines():
        pos, ref, alt, gt = line.split("\t")
        calls.setdefault(int(pos), []).append((ref, alt, gt))
    planned = {}
    for pos, (ref, alt) in targets.items():
        records = calls.get(pos, [])
        if (len(records) == 1 and records[0][1] == "." and records[0][2] in ("0/0", "0|0")
                and ref.startswith(records[0][0]) and pos + len(ref) - 1 <= fa.index[actual][0]
                and fa.fetch(actual, pos, pos + len(ref) - 1) == ref):
            planned[pos] = ref, alt
    if not planned:
        return part
    target_file = work / f"{chrom}.alleles.tsv"
    target_bed = work / f"{chrom}.alleles.bed"
    target_file.write_text("".join(f"{actual}\t{pos}\t{ref},{alt}\n"
                                   for pos, (ref, alt) in sorted(planned.items())), encoding="utf-8")
    target_bed.write_text("".join(f"{actual}\t{pos-1}\t{pos}\n" for pos in sorted(planned)), encoding="utf-8")
    execute([["bgzip", "-f", str(target_file)]])
    compressed = str(target_file) + ".gz"
    execute([["tabix", "-s", "1", "-b", "2", "-e", "2", compressed]])
    forced = work / f"{chrom}.exact.vcf.gz"
    execute([["bcftools", "mpileup", "-q", "20", "-Q", "20", "-R", str(target_bed), "-f", str(reference),
              "-a", "FORMAT/DP", "-Ou", str(bam)],
             ["bcftools", "call", "-m", "-C", "alleles", "-T", compressed, "-A", "-f", "GQ", "-Ou"],
             ["bcftools", "view", "-i", f'FMT/DP>={genome._MIN_DEPTH} && (FMT/GQ>=20 || (GT="RR" && QUAL>=30))',
              "-Oz", "-o", str(forced)]])
    if population.samples(forced) != population.samples(part):
        raise ValueError(_t("prs.recompute.sample_mismatch"))
    accepted_file = work / f"{chrom}.accepted.tsv"
    execute([["bcftools", "query", "-f", "%POS\t%REF\t%ALT\n", "-o", str(accepted_file), str(forced)]])
    candidates = {}
    for line in accepted_file.read_text(encoding="utf-8").splitlines():
        pos, ref, alt = line.split("\t")
        candidates.setdefault(int(pos), []).append((ref, alt))
    accepted = {pos for pos, pairs in candidates.items() if pairs == [planned.get(pos)]}
    if not accepted:
        return part
    exclude = work / f"{chrom}.exact-replacements.bed"
    exclude.write_text("".join(f"{actual}\t{pos-1}\t{pos}\n" for pos in sorted(accepted)), encoding="utf-8")
    selected = work / f"{chrom}.accepted.vcf.gz"
    execute([["bcftools", "view", "-T", str(exclude), "-Oz", "-o", str(selected), str(forced)]])
    rest = work / f"{chrom}.rest.vcf.gz"
    execute([["bcftools", "view", "-T", "^" + str(exclude), "-Oz", "-o", str(rest), str(part)]])
    execute([["bcftools", "index", "-t", str(rest)]])
    execute([["bcftools", "index", "-t", str(selected)]])
    merged = work / f"{chrom}.combined.vcf.gz"
    execute([["bcftools", "concat", "-a", "-Ou", str(rest), str(selected)],
             ["bcftools", "sort", "-Oz", "-o", str(merged)]])
    return merged


def _sex_calling_args(work, chrom, actual, length, build, samples, sex):
    """Use explicit sample ploidy for BAM calls on sex chromosomes."""
    if sex not in ("male", "female") or chrom not in ("X", "Y"):
        return []
    if len(samples) != 1 or any(ch.isspace() for ch in samples[0]):
        raise ValueError(_t("prs.recompute.sample_mismatch"))
    from .pgs_manifest import _par_bounds
    (first_start, first_end), (second_start, second_end) = _par_bounds(build)
    ranges = [(1, length, 1 if sex == "male" else 0)] if chrom == "Y" else (
        [(1, first_start - 1, 1), (first_end + 1, second_start - 1, 1), (second_end + 1, length, 1)] if sex == "male" else [])
    tag = "M" if sex == "male" else "F"
    ploidy = work / f"{chrom}.ploidy"
    ploidy.write_text("".join(f"{actual}\t{start}\t{min(end, length)}\t{tag}\t{copies}\n"
                              for start, end, copies in ranges if start <= min(end, length))
                       + f"*\t*\t*\t{tag}\t2\n", encoding="utf-8")
    sample_file = work / f"{chrom}.sample"
    sample_file.write_text(f"{samples[0]}\t{tag}\n", encoding="utf-8")
    return ["--ploidy-file", str(ploidy), "--samples-file", str(sample_file)]


def _protect_sex_conflicts(vcf, by_chrom, build, sex):
    """Do not force a haploid call over discordant existing heterozygous reads."""
    if sex != "male" or not {"X", "Y"}.intersection(by_chrom):
        return
    from .pgs_manifest import _ploidy
    source = ScoringVCF(vcf)
    try:
        for chrom in ("X", "Y"):
            if chrom not in by_chrom:
                continue
            positions = by_chrom[chrom]
            calls = source.get_many([(chrom, str(pos)) for pos in positions])
            by_chrom[chrom] = [pos for pos in positions if _ploidy(chrom, pos, sex, build)[0] != 1 or not any(
                len(gt) == 2 and gt[0] != gt[1] for _, _, gt in calls.get((chrom, str(pos)), []))]
            if not by_chrom[chrom]:
                del by_chrom[chrom]
    finally:
        source.close()


def _augment(vcf, missing, build, progress, stop, run=None, indels=None):
    """Only missing model positions, all-site calling, verified sample/build."""
    from . import gene_region, fastalite
    bam, reference = gene_region.bam_path(), gene_region.reference_path()
    if bam is None:
        # A VCF-only user still gets the measured score with its actual coverage.
        return vcf, "vcf_only"
    req = {"vcf": str(vcf), "bam": str(bam), "reference": str(reference) if reference else None,
           "bcftools": shutil.which("bcftools")}
    reason = sites.refusal(req)
    if reason:
        raise ValueError(_t("recompute.why." + reason))
    alignment = sites.alignment_build(str(bam))
    fa = fastalite.Fasta(reference)
    ref_build = sites._CHR1.get((fa.index.get("chr1") or fa.index.get("1") or (0,))[0])
    if alignment["assembly"] != build or ref_build != build:
        raise ValueError(_t("prs.recompute.build_mismatch"))
    directory = genome.sites_directory(genome.vcf_path() or vcf)
    directory.mkdir(parents=True, exist_ok=True)
    run = run or (lambda commands: _run_cancellable(commands, stop))
    per_chrom = {}
    for chrom, pos in missing:
        actual = alignment["prefix"] + chrom
        if actual not in alignment["contigs"] or actual not in fa.index or pos > fa.index[actual][0]:
            raise ValueError(_t("prs.recompute.build_mismatch"))
        per_chrom.setdefault(chrom, []).append(pos)
    sex = core.profile_sex()
    _protect_sex_conflicts(vcf, per_chrom, build, sex)
    samples = population.samples(vcf)
    def execute(commands):
        _check(stop)
        result = run(commands)
        _check(stop)
        if result.get("rc"):
            raise ValueError(str(result.get("stderr") or "PGS genotyping failed")[-600:])
    with tempfile.TemporaryDirectory(prefix=".pgs-sites-", dir=directory) as folder:
        work = Path(folder)
        base = work / "base.vcf.gz"
        excluded = work / "replaced.bed"
        replacements = []
        parts = []
        chroms = sorted(per_chrom, key=lambda c: int(c) if c.isdigit() else {"X": 23, "Y": 24, "M": 25}[c])
        for i, chrom in enumerate(chroms):
            if progress:
                progress(i, len(chroms), _t("prs.recompute.chromosome", chrom=chrom))
            bed = work / f"{chrom}.bed"
            bed.write_text("".join(f"{alignment['prefix']}{chrom}\t{pos-1}\t{pos}\n" for pos in sorted(per_chrom[chrom])), encoding="utf-8")
            part = work / f"{chrom}.vcf.gz"
            actual = alignment["prefix"] + chrom
            ploidy = _sex_calling_args(work, chrom, actual, fa.index[actual][0], build, samples, sex)
            # Apply the quality gate only to new BAM calls. A missing replacement
            # must leave an existing input record available to other models.
            execute([["bcftools", "mpileup", "-q", "20", "-Q", "20", "-R", str(bed), "-f", str(reference),
                      "-a", "FORMAT/DP", "-Ou", str(bam)],
                     ["bcftools", "call", "-m", "-f", "GQ", *ploidy, "-Ou"],
                     ["bcftools", "view", "-i", f'FMT/DP>={genome._MIN_DEPTH} && (FMT/GQ>=20 || (GT="ref" && QUAL>=30))',
                      "-Oz", "-o", str(part)]])
            if population.samples(part) != samples:
                raise ValueError(_t("prs.recompute.sample_mismatch"))
            exact = {pos: pair for (c, pos), pair in (indels or {}).items() if c == chrom}
            part = _recall_indels(part, chrom, alignment['prefix'] + chrom, exact,
                                  fa, bam, reference, work, execute)
            called = work / f"{chrom}.called"
            execute([["bcftools", "query", "-f", "%POS\n", "-o", str(called), str(part)]])
            positions = [int(value) for value in called.read_text(encoding="ascii").split()]
            replacements.extend((chrom, pos) for pos in positions)
            execute([["bcftools", "index", "-t", str(part)]])
            parts.append(str(part))
        if not replacements:
            return vcf, "no_usable_bam_calls"
        excluded.write_text("".join(f"{prefix}{chrom}\t{pos-1}\t{pos}\n"
                                    for chrom, pos in sorted(set(replacements)) for prefix in ("", "chr")), encoding="utf-8")
        execute([["bcftools", "view", "-T", "^" + str(excluded), "-Oz", "-o", str(base), str(vcf)]])
        execute([["bcftools", "index", "-t", str(base)]])
        parts.insert(0, str(base))
        snapshot = work / "snapshot"
        snapshot.mkdir()
        merged = snapshot / "scoring_sites.recomputed.vcf.gz"
        execute([["bcftools", "concat", "-a", "-Ou"] + parts,
                 ["bcftools", "sort", "-Oz", "-o", str(merged)]])
        execute([["bcftools", "index", "-t", str(merged)]])
        # Saved traits keep their own input witness. A later partial calculation
        # must never replace the VCF or index used by an earlier result.
        fingerprint = _sha(merged)
        published = directory / f"pgs-scoring-{fingerprint}"
        target = published / merged.name
        try:
            os.rename(snapshot, published)
        except OSError:
            if (not target.is_file() or _sha(target) != fingerprint
                    or not target.with_suffix(target.suffix + ".tbi").is_file()):
                raise
    return target, "targeted_bam"


def calculate(confirm=False, only=None, progress=None, stop=None):
    """Complete local operation. Failed/cancelled work never replaces the report."""
    from . import container, pgs_results
    with container.pinned():
        only = _update_selection(only)
        plan = preflight(only)
        if not confirm:
            return {"ok": False, "status": "not_confirmed", "plan": plan}
        if plan["status"] != "ready":
            return {"ok": False, **plan}
        try:
            pins = prs._pinned_models()
            traits = [t for t in _traits(only) if (pins.get(t["term"]) or {}).get("pgs_id")]
            vcf, build = Path(plan["vcf"]), plan["assembly"]
            alternatives = {pid for t in traits
                            for pid in prs.alternative_models(pins[t["term"]], plan["population"]["value"])}
            models = _models(traits, build, progress, stop, alternatives)
            primary = {pins[t["term"]]["pgs_id"] for t in traits}
            optional = alternatives - primary
            bam = plan.get("bam_preparation")
            if bam and not bam["available"]:
                # Optional new sites cannot make a working saved panel require a BAM repair.
                models_to_prepare = [p for p in models if p.name.split("_")[0] in primary]
            else:
                models_to_prepare = models
            missing = _missing(vcf, models_to_prepare, build, stop, progress, optional)
            preparation = "reused_scoring_vcf"
            if missing:
                indels = _reviewed_indel_targets(models_to_prepare, build, missing)
                if indels:
                    vcf, preparation = _augment(vcf, missing, build, progress, stop, indels=indels)
                else:
                    vcf, preparation = _augment(vcf, missing, build, progress, stop)
            connected = genome.vcf_path()
            if preparation == "no_usable_bam_calls" and connected and vcf.resolve() == connected.resolve():
                return {"ok": False, "status": "sites_required", "message": _t("prs.compare.sites_required")}
            _check(stop)
            def tick(done, total, item=None):
                _check(stop)
                if progress:
                    progress(done, total, item)
            prepared = {p.name.split("_")[0] for p in models}
            previous_traits = core.prs_results().get("traits", [])
            previous_models = {t["term"]: t.get("pgs_id") for t in previous_traits
                               if t.get("model_selection") == "reviewed_alternative"}
            saved_scores = {}
            for trait in previous_traits:
                candidates = [trait, trait.get("primary_model")]
                comparisons = trait.get("models") or {}
                candidates.extend(comparisons.get("comparison_rows") or [])
                for candidate in candidates:
                    if isinstance(candidate, dict) and candidate.get("pgs_id"):
                        saved_scores.setdefault(candidate["pgs_id"], candidate)
            raw = prs.report(str(vcf), traits=traits, normalize=False, progress=tick, stop=stop,
                             available_alternatives=prepared, previous_models=previous_models,
                             saved_scores=saved_scores)
            _check(stop)
            if connected:
                raw["connected_genome"] = {"path": str(connected.resolve()), "stat": _stamp(connected)}
            result = pgs_results.save(raw, pins, stop=stop)
            result.update(preparation=preparation, missing_before=len(missing),
                          message=_t("prs.recompute.written") if result["ok"] else _t("prs.recompute.stopped"))
            return result
        except (Stopped, prs.PrsCancelled):
            return {"ok": False, "status": "stopped", "message": _t("prs.recompute.stopped")}
        except (OSError, ValueError, RuntimeError, EOFError) as exc:
            return {"ok": False, "status": "failed", "error": str(exc),
                    "message": _t("prs.recompute.failed")}
