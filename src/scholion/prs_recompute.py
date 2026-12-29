"""Installed-package PGS recalculation: local inputs, pinned models, atomic report.

Reading results never starts this operation. Public weights are fetched only
on confirmation; genotypes stay local. Missing calls can be filled from a
matching BAM, with bounded independent chromosome workers, without preparing the whole genome.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from functools import lru_cache
from itertools import islice
import os
from pathlib import Path
import shutil
import subprocess
import time
import tempfile
from threading import Event
import gzip
import json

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
        changed = previous and _connected_changed(connected, previous)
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
        if status.get("required", True) and status.get("affected_terms"):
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
    if connected and previous and _connected_changed(connected, previous):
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
        changed_input = bool(path and witness.get("input_stat") and Path(path).is_file()
                             and _content_changed(Path(path), witness["input_stat"], witness.get("input_sha256")))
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


def _file_identity(path):
    return core.file_revision(path)

def _stable_digest(path, *, fresh=False):
    path = Path(path).resolve()
    before = _file_identity(path)
    digest = (_sha(path) if fresh or before[2] <= core.SMALL_FILE_DIGEST_LIMIT
              else _model_digest(path, before))
    if before != _file_identity(path):
        raise ValueError("Genomic source changed while its content was verified")
    return digest


def _content_changed(path, prior_stat, prior_digest):
    stamp = _stamp(path)
    if stamp == prior_stat and (not prior_digest or not stamp or
                                stamp["size"] > core.SMALL_FILE_DIGEST_LIMIT):
        return False
    if not prior_digest or not stamp or not prior_stat or stamp["size"] != prior_stat.get("size"):
        return True
    try:
        return _stable_digest(path, fresh=True) != prior_digest
    except (OSError, ValueError):
        return True


def _connected_changed(path, witness):
    if path is None:
        return True
    if str(path.resolve()) == witness.get("path"):
        try:
            identity = witness.get("identity")
            if identity is not None and tuple(identity) != _file_identity(path):
                return not witness.get("sha256") or _stable_digest(path, fresh=True) != witness["sha256"]
        except (OSError, ValueError, TypeError):
            return True
        return _content_changed(path, witness.get("stat"), witness.get("sha256"))
    # A moved file needs independent byte-level identity even when the timestamps match.
    try:
        return not witness.get("sha256") or _stable_digest(path, fresh=True) != witness["sha256"]
    except (OSError, ValueError):
        return True


def _connected_witness(path):
    identity = _file_identity(path)
    digest = _stable_digest(path, fresh=True)
    if identity != _file_identity(path):
        raise ValueError("Connected genome changed while its content was verified")
    return {"path": str(path.resolve()), "stat": {"size": identity[2], "mtime_ns": identity[3]},
            "sha256": digest, "identity": list(identity)}


# Stable preparation is reusable independently of the report and the release.
# A policy change to BAM calling or target selection must change this version.
_PREPARED_POLICY = 1


def _preparation_sources(connected, base, build):
    from . import container, cram, gene_region
    bam, reference = gene_region.bam_path(), gene_region.reference_path()
    executable = shutil.which("bcftools")
    if not connected or not bam or not reference or not executable:
        return None
    indexes = [path for path in cram.indexes(bam) if path.is_file()]
    reference_index = Path(str(reference) + ".fai")
    if not indexes or not reference_index.is_file():
        return None
    paths = [Path(bam), Path(reference), reference_index, *indexes, Path(executable)]
    try:
        return {
            "policy": _PREPARED_POLICY,
            "profile": container.capture()["profile"],
            "connected": _connected_witness(connected),
            "base": _connected_witness(base),
            "sample": population.samples(base),
            "build": build, "sex": core.profile_sex(),
            "sources": {str(path.resolve()): list(_file_identity(path)) for path in paths},
        }
    except (OSError, ValueError, EOFError):
        return None


def _preparation_models(models, build):
    from . import pgs_manifest, pgs_preparation_cache
    from .pgs_orientation import ALGORITHM
    result = []
    for path in models:
        pid = Path(path).name.split("_")[0]
        checksum = _stable_digest(path)
        manifest = pgs_manifest.preparation_manifest(path, build, pid, checksum)
        review = ModelOrientation(checksum, build, pid)
        result.append(pgs_preparation_cache.key([pid, checksum, review.signature, (manifest or {}).get("sha256")]))
    return {"algorithm": ALGORITHM, "models": sorted(result)}


def _prepared_receipt_path():
    return core.profile_dir() / ".pgs-prepared-sites.json"


def _prepared_target(target, sources):
    connected = genome.vcf_path()
    if connected is None or _connected_changed(connected, sources["connected"]):
        return None
    target = Path(target).resolve()
    directory = genome.sites_directory(connected).resolve()
    index = Path(str(target) + ".tbi")
    if (target.parent.parent != directory or not core.patient_source_allowed("genome_vcf", target)
            or not core.patient_source_allowed("genome_vcf", index) or not index.is_file()
            or target.name != "scoring_sites.recomputed.vcf.gz"
            or population.samples(target) != sources["sample"]
            or not genome.matching_site_sample(connected, target)
            or genome.assembly_evidence(str(target)).get("assembly") != sources["build"]):
        return None
    witness = _connected_witness(target)
    if target.parent.name != "pgs-scoring-" + witness["sha256"]:
        return None
    return {"vcf": witness, "index": _connected_witness(index)}


def _save_preparation(sources, models, target, missing_count):
    if not sources or not models:
        return False
    try:
        base = Path(sources["base"]["path"])
        connected = genome.vcf_path()
        if _preparation_sources(connected, base, sources["build"]) != sources:
            return False
        result = _prepared_target(target, sources)
        if result is None:
            return False
        path = _prepared_receipt_path()
        with core.profile_write_lock():
            if path.is_symlink():
                return False
            core.write_json(path, {"sources": sources, "models": models, "target": result,
                                   "missing_count": missing_count})
        return True
    except (OSError, ValueError, EOFError):
        return False


def _resume_preparation(sources, models):
    if not sources or not models:
        return None
    try:
        path = _prepared_receipt_path()
        if path.is_symlink():
            return None
        receipt = json.loads(path.read_text(encoding="utf-8"))
        before = receipt["sources"]
        expected = receipt["target"]
        actual_base = sources["base"]
        if (receipt["models"] != models or not isinstance(receipt["missing_count"], int)
                or receipt["missing_count"] < 0):
            return None
        if actual_base not in (before["base"], expected["vcf"]):
            return None
        if {**sources, "base": before["base"]} != before:
            return None
        target = Path(expected["vcf"]["path"])
        if _prepared_target(target, sources) != expected:
            return None
        return target, receipt["missing_count"]
    except (OSError, ValueError, EOFError, TypeError, KeyError, AttributeError):
        return None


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
        return _stable_digest(path) != witness["model_sha256"]
    except (OSError, ValueError):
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


def _model_file(pid, build, stop, *, transfer=None):
    path, legacy = prs._model_cache_paths(pid, build)
    from . import net
    from .pgs_manifest import descriptor, download_public
    manifest = descriptor(pid, build) if build == "GRCh38" else None
    expected = manifest.get("scoring_source_sha256") if manifest else None
    old_digest = _stable_digest(path) if path.is_file() and expected and not net.offline() else None
    refresh = old_digest is not None and old_digest != expected
    if path.is_file() and not refresh:
        if expected and old_digest != expected and not _complete_model(path, expected):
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
                def check_download():
                    _check(stop)
                    if transfer:
                        transfer(output.tell())
                download_public(url, output, check_download)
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
        def transfer(size, index=i, model=pid):
            if progress:
                progress(index, len(requested), _t("prs.recompute.download", id=model,
                                                    mb=f"{size / 1000000:.1f}"))
        try:
            path = _model_file(pid, build, stop, transfer=transfer)
        except (OSError, ValueError, EOFError):
            if pid in primary:
                raise
            continue
        paths.append(path)
    return paths


class _VerifiedInput:
    """Read the input identity immediately; build its index only for a new score."""

    def __init__(self, run, path):
        self.run = run
        self.index = None
        self.path = Path(path)
        run.observe(self.path)
        self.sha256 = _stable_digest(self.path)
        samples = population.samples(self.path)
        if len(samples) != 1:
            raise ValueError("PGS recalculation requires exactly one VCF sample")
        self.sample = samples[0]
        self.stat = (self.path.stat().st_size, self.path.stat().st_mtime_ns)
        run.verify()

    def _source(self):
        if self.index is None:
            source = self.run.get(self.path)
            if source.sha256 != self.sha256 or source.sample != self.sample:
                raise ValueError("Scoring VCF changed after identity verification")
            self.index = source
        return self.index

    def get(self, *args, **kwargs):
        return self._source().get(*args, **kwargs)

    def get_many(self, *args, **kwargs):
        return self._source().get_many(*args, **kwargs)

    def score(self, *args, **kwargs):
        return self._source().score(*args, **kwargs)


class _ScoringRun:
    """Own one disposable index per operation. A BAM snapshot is a new input."""

    def __init__(self, stop, progress):
        self.stop = stop
        self.progress = progress
        self.source: ScoringVCF | None = None
        self.identities: dict[Path, tuple] = {}

    def observe(self, path):
        path = Path(path)
        current = _file_identity(path)
        if self.identities.setdefault(path, current) != current:
            raise ValueError(_t("prs.recompute.input_changed_during"))

    def verify(self):
        for path in self.identities:
            self.observe(path)

    def _batch(self, count):
        _check(self.stop)
        if self.progress and count % 100000 == 0:
            self.progress(0, 0, _t("prs.recompute.index", count=count))

    def get(self, path):
        self.verify()
        self.observe(path)
        if self.source is None or self.source.path != Path(path):
            self.close()
            self._batch(0)
            self.source = ScoringVCF(path, on_batch=self._batch)
            self.verify()
            _check(self.stop)
        return self.source

    def lazy(self, path):
        self.verify()
        if self.source is not None and self.source.path == Path(path):
            return self.get(path)
        return _VerifiedInput(self, path)

    def close(self):
        if self.source is not None:
            self.source.close()
            self.source = None


def _complete_preparation_witness(row, input_digest, sample, build, model_hash, reference, review, sex):
    """A fully measured prior score proves that this input already has every required call."""
    from .pgs_manifest import POLICY
    from .pgs_orientation import ALGORITHM
    if not isinstance(row, dict):
        return False
    witness = row.get("scoring_validation")
    if not isinstance(witness, dict) or not (
            witness.get("checked") is True and witness.get("algorithm") == ALGORITHM
            and witness.get("input_sha256") == input_digest and witness.get("sample") == sample
            and witness.get("genome_build") == build and witness.get("model_sha256") == model_hash
            and witness.get("absent_positions_imputed") == 0):
        return False
    orientation = witness.get("allele_orientation") or {}
    if (not isinstance(orientation, dict) or orientation.get("review_signature") != review.signature
            or orientation.get("unresolved_rows") != 0):
        return False
    exact = witness.get("matched_reference")
    if reference is not None:
        return bool(isinstance(exact, dict) and exact.get("policy") == POLICY
                    and exact.get("sha256") == reference.get("sha256")
                    and exact.get("scoring_source_sha256") == model_hash
                    and exact.get("manifest_records") == reference.get("n_rows")
                    and exact.get("read_records") == reference.get("n_rows")
                    and type(exact.get("scored_rows")) is int and exact["scored_rows"] > 0
                    and exact.get("scored_rows") == exact.get("read_scored_rows")
                    and exact.get("sex_ploidy_unverified") == 0
                    and (not exact.get("sex_records") or exact.get("reference_sex") == sex))
    total = witness.get("variants_total")
    return bool(exact is None and type(total) is int and total > 0
                and witness.get("variants_matched") == total)


def _missing(vcf, models, build, stop, progress=None, optional=(), checkpoint_path=None, *, run_index=None, saved_scores=None):
    from . import pgs_manifest, pgs_preparation_cache
    from .pgs_orientation import ALGORITHM
    missing = set()
    source: ScoringVCF | None = None
    checkpoint: pgs_preparation_cache.MissingPositions | None = None
    input_digest = input_sample = None
    try:
        if checkpoint_path is not None:
            input_digest = _stable_digest(vcf)
            samples = population.samples(vcf)
            if len(samples) != 1:
                raise ValueError("PGS preparation requires exactly one VCF sample")
            input_sample = samples[0]
            input_key = pgs_preparation_cache.key([input_digest, input_sample, build, core.profile_sex(), ALGORITHM])
            checkpoint = pgs_preparation_cache.MissingPositions(checkpoint_path, input_key)
        for i, path in enumerate(models):
            _check(stop)
            file_pid = Path(path).name.split("_")[0]
            if progress:
                progress(i, len(models), _t("prs.recompute.scan", id=file_pid))
            model_key = None
            review = None
            reference = model_hash = None
            if checkpoint is not None:
                try:
                    model_hash = _stable_digest(path)
                    reference = pgs_manifest.preparation_manifest(path, build, file_pid, model_hash)
                    review = ModelOrientation(model_hash, build, file_pid)
                    model_key = pgs_preparation_cache.key([file_pid, model_hash, review.signature,
                                                           (reference or {}).get("sha256")])
                except (OSError, ValueError):
                    model_key = None
                if model_key is not None:
                    previous = (saved_scores or {}).get(file_pid)
                    if _complete_preparation_witness(previous, input_digest, input_sample, build, model_hash,
                                                     reference, review, core.profile_sex()):
                        checkpoint.put(model_key, set())
                        continue
                    saved = checkpoint.get(model_key)
                    if saved is not None:
                        missing.update(saved)
                        continue
            if source is None:
                source = run_index.get(vcf) if run_index else ScoringVCF(vcf)
                if run_index and progress:
                    progress(i, len(models), _t("prs.recompute.scan", id=file_pid))
                if checkpoint is not None and (source.sha256 != input_digest or source.sample != input_sample):
                    raise ValueError("Scoring VCF changed during preparation")
            targets = pgs_manifest.missing_targets(source, path, build, file_pid, prs._cache_root(), lambda: _check(stop))
            if targets is not None:
                missing.update(targets)
                if checkpoint is not None and model_key is not None and _stable_digest(path) == model_hash:
                    checkpoint.put(model_key, targets)
                continue
            review = None
            pending = set()
            try:
                rows = _model_rows(path, build)
                while batch := list(islice(rows, 512)):
                    _check(stop)
                    if review is None:
                        review = ModelOrientation(_sha(path), build, batch[0][4])
                    calls = source.get_many(((chrom, str(pos)) for chrom, pos, *_ in batch),
                                            allow_haploid=False)
                    for chrom, pos, row, index, _pid in batch:
                        records = calls.get((chrom, str(pos)), [])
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
            # An unavailable exact manifest may become available on a later
            # run. Only cache raw scans when no exact manifest applies.
            if (checkpoint is not None and model_key is not None and
                    reference is None and _stable_digest(path) == model_hash):
                checkpoint.put(model_key, pending)
        if input_digest is not None and _stable_digest(vcf) != input_digest:
            raise ValueError("Scoring VCF changed during preparation")
    finally:
        if checkpoint is not None:
            checkpoint.close()
        if source is not None and run_index is None:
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


def _protect_sex_conflicts(vcf, by_chrom, build, sex, run_index=None):
    """Do not force a haploid call over discordant existing heterozygous reads."""
    if sex != "male" or not {"X", "Y"}.intersection(by_chrom):
        return
    from .pgs_manifest import _ploidy
    source = run_index.get(vcf) if run_index else ScoringVCF(vcf)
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
        if run_index is None:
            source.close()


def _augment(vcf, missing, build, progress, stop, run=None, indels=None, *, run_index=None):
    """Only missing model positions, all-site calling, verified sample/build."""
    from . import container, gene_region, fastalite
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
    native = run is None
    abort = Event()
    def cancelled():
        return abort.is_set() or (stop is not None and stop())
    run = run or (lambda commands: _run_cancellable(commands, cancelled))
    pin = container.capture()
    per_chrom = {}
    for chrom, pos in missing:
        actual = alignment["prefix"] + chrom
        if actual not in alignment["contigs"] or actual not in fa.index or pos > fa.index[actual][0]:
            raise ValueError(_t("prs.recompute.build_mismatch"))
        per_chrom.setdefault(chrom, []).append(pos)
    sex = core.profile_sex()
    _protect_sex_conflicts(vcf, per_chrom, build, sex, run_index)
    samples = population.samples(vcf)
    def execute(commands):
        _check(cancelled)
        result = run(commands)
        _check(cancelled)
        if result.get("rc"):
            raise ValueError(str(result.get("stderr") or "PGS genotyping failed")[-600:])
    with tempfile.TemporaryDirectory(prefix=".pgs-sites-", dir=directory) as folder:
        work = Path(folder)
        base = work / "base.vcf.gz"
        excluded = work / "replaced.bed"
        replacements = []
        parts = []
        chroms = sorted(per_chrom, key=lambda c: int(c) if c.isdigit() else {"X": 23, "Y": 24, "M": 25}[c])
        def read_chromosome(chrom):
            with container.pinned(dict(pin)):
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
                execute([["bcftools", "index", "-t", str(part)]])
                return str(part), [(chrom, pos) for pos in positions]

        # BAM and reference are read-only, each worker owns its chromosome's
        # files. Keep two native workers at most; preserve the serial path for
        # injected runners and small machines.
        workers = min(2, len(chroms), (os.cpu_count() or 1) // 2) if native else 1
        completed = {}
        if workers <= 1:
            for i, chrom in enumerate(chroms):
                if progress:
                    progress(i, len(chroms), _t("prs.recompute.chromosome", chrom=chrom))
                completed[chrom] = read_chromosome(chrom)
        else:
            if progress:
                progress(0, len(chroms), _t("prs.recompute.chromosomes", workers=workers))
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {pool.submit(read_chromosome, chrom): chrom for chrom in chroms}
                try:
                    for future in as_completed(futures):
                        completed[futures[future]] = future.result()
                        if progress:
                            progress(len(completed), len(chroms), _t("prs.recompute.chromosomes", workers=workers))
                except BaseException:
                    abort.set()
                    for future in futures:
                        future.cancel()
                    raise
        # Merge in the former deterministic chromosome order, independent of
        # the order in which the workers completed.
        for chrom in chroms:
            part_path, positions = completed[chrom]
            parts.append(part_path)
            replacements.extend(positions)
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


class _CompletedScores:
    """Private resumable scores. A later run still validates every reused row."""

    MAX_BYTES = 16 * 1024 * 1024

    def __init__(self, source, build, population_group):
        self.path = core.profile_dir() / ".pgs-completed-scores.json"
        self.identity = [source.sha256, source.sample, build, population_group, core.profile_sex()]
        self.rows = {}
        self.loaded = {}
        try:
            if not self.path.is_symlink() and self.path.stat().st_size <= self.MAX_BYTES:
                saved = json.loads(self.path.read_text(encoding="utf-8"))
                if saved.get("input") == self.identity and isinstance(saved.get("rows"), dict):
                    self.loaded = {pid: row for pid, row in saved["rows"].items()
                                   if isinstance(row, dict) and row.get("pgs_id") == pid}
                    self.rows = dict(self.loaded)
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def record(self, row):
        from .pgs_validation import scoring_verified
        witness = row.get("scoring_validation") or {}
        if (not row.get("reliable") or not scoring_verified(row)
                or witness.get("input_sha256") != self.identity[0]
                or witness.get("sample") != self.identity[1]
                or row.get("reference_panel_ancestry") != self.identity[3]
                or not row.get("pgs_id")):
            return
        if self.rows.get(row["pgs_id"]) == row:
            return
        self.rows[row["pgs_id"]] = dict(row)
        document = {"input": self.identity, "rows": self.rows}
        try:
            if len(json.dumps(document, indent=2).encode("utf-8")) > self.MAX_BYTES - 1024:
                self.rows.pop(row["pgs_id"], None)
                return
            with core.profile_write_lock():
                if not self.path.is_symlink():
                    core.write_json(self.path, document)
        except (OSError, ValueError):
            # The final report remains atomic even if this optional cache cannot
            # be written, and a restart can safely recompute the missing work.
            pass


def _reusable_traits(traits, pins, previous_traits, prepared, build, population_group,
                     connected, previous_connected, run_index, stop):
    """Keep a complete comparison on its exact previously verified input.

    Different snapshots must never be mixed within one comparison. Newly added
    alternatives or new scientific row sets are sent to the normal calculation.
    """
    from .pgs_reference_revision import reuse_complete_score
    from .pgs_validation import model_matches_outcome
    if not connected or not previous_connected or _connected_changed(connected, previous_connected):
        return {}
    expected_samples = population.samples(connected)
    previous = {item.get("term"): item for item in previous_traits}
    reused = {}
    for trait in traits:
        _check(stop)
        term = trait["term"]
        pin = pins[term]
        old = previous.get(term, {})
        required = {pin["pgs_id"]: pin.get("trait_id"), **prs.alternative_models(pin, population_group)}
        candidates = [old, old.get("primary_model"), *((old.get("models") or {}).get("comparison_rows") or [])]
        saved = {item.get("pgs_id"): item for item in candidates if isinstance(item, dict)}
        if not all(pid in saved and pid in prepared for pid in required):
            continue
        rows = {}
        input_id = None
        for pid, outcome in required.items():
            row = saved[pid]
            witness = row.get("scoring_validation") or {}
            path = witness.get("input_vcf")
            if not path or not core.patient_source_allowed("genome_vcf", Path(path)):
                break
            try:
                source = run_index.lazy(Path(path))
            except (OSError, ValueError, EOFError):
                break
            if [source.sample] != expected_samples or not genome.matching_site_sample(connected, Path(path)):
                break
            if input_id is not None and source.sha256 != input_id:
                break
            input_id = source.sha256
            result = reuse_complete_score(row, source, prepared[pid], build, population_group)
            if not result or not result.get("reliable") or (outcome and not model_matches_outcome(result, outcome)):
                break
            rows[pid] = result
        if len(rows) == len(required):
            reused[term] = rows
    return reused


def calculate(confirm=False, only=None, progress=None, stop=None):
    """Complete local operation. Failed/cancelled work never replaces the report."""
    from . import container, pgs_results
    with container.pinned(), closing(_ScoringRun(stop, progress)) as run_index:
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
            run_index.observe(vcf)
            connected = genome.vcf_path()
            original_genome = _connected_witness(connected) if connected else None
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
            old_report = core.prs_results()
            previous_traits = old_report.get("traits", [])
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
            checkpoint_path = core.profile_dir() / ".pgs-preparation.sqlite"
            prepared = {p.name.split("_")[0]: p for p in models}
            reused_traits = _reusable_traits(traits, pins, previous_traits, prepared, build,
                                             plan["population"]["value"], connected,
                                             (old_report.get("_meta") or {}).get("connected_genome"),
                                             run_index, stop)
            sources = _preparation_sources(connected, vcf, build)
            preparation_models = _preparation_models(models_to_prepare, build) if sources else None
            resumed = _resume_preparation(sources, preparation_models)
            preparation = "reused_scoring_vcf"
            if not resumed and reused_traits:
                needed = {pid for trait in traits if trait["term"] not in reused_traits
                          for pid in (pins[trait["term"]]["pgs_id"],
                                      *prs.alternative_models(pins[trait["term"]], plan["population"]["value"]))}
                models_to_prepare = [p for p in models_to_prepare if p.name.split("_")[0] in needed]
                preparation_models = _preparation_models(models_to_prepare, build) if sources else None
                resumed = _resume_preparation(sources, preparation_models)
            if resumed:
                vcf, missing_count = resumed
                preparation = "reused_prepared_bam"
            else:
                missing = _missing(vcf, models_to_prepare, build, stop, progress, optional, checkpoint_path,
                                   run_index=run_index, saved_scores=saved_scores)
                missing_count = len(missing)
                if missing:
                    indels = _reviewed_indel_targets(models_to_prepare, build, missing)
                    vcf, preparation = _augment(vcf, missing, build, progress, stop, indels=indels,
                                                run_index=run_index)
                    if preparation == "targeted_bam":
                        _save_preparation(sources, preparation_models, vcf, missing_count)
            connected = genome.vcf_path()
            if original_genome and _connected_changed(connected, original_genome):
                raise ValueError(_t("prs.recompute.input_changed_during"))
            if preparation == "no_usable_bam_calls" and connected and vcf.resolve() == connected.resolve():
                return {"ok": False, "status": "sites_required", "message": _t("prs.compare.sites_required")}
            _check(stop)
            def tick(done, total, item=None):
                _check(stop)
                if progress:
                    progress(done, total, item)
            completed = _CompletedScores(run_index.lazy(vcf), build, plan["population"]["value"])
            saved_scores.update(completed.loaded)
            raw = prs.report(str(vcf), traits=traits, normalize=False, progress=tick, stop=stop,
                             available_alternatives=set(prepared), previous_models=previous_models,
                             saved_scores=saved_scores, prepared_models=prepared, run_index=run_index,
                             reused_traits=reused_traits, record_score=completed.record)
            _check(stop)
            run_index.verify()
            if original_genome:
                connected = genome.vcf_path()
                if _connected_changed(connected, original_genome):
                    raise ValueError(_t("prs.recompute.input_changed_during"))
                raw["connected_genome"] = _connected_witness(connected)
            result = pgs_results.save(raw, pins, stop=stop)
            result.update(preparation=preparation, missing_before=missing_count,
                          reused_traits=len(reused_traits),
                          message=_t("prs.recompute.written") if result["ok"] else _t("prs.recompute.stopped"))
            return result
        except (Stopped, prs.PrsCancelled):
            return {"ok": False, "status": "stopped", "message": _t("prs.recompute.stopped")}
        except (OSError, ValueError, RuntimeError, EOFError) as exc:
            return {"ok": False, "status": "failed", "error": str(exc),
                    "message": _t("prs.recompute.failed")}
