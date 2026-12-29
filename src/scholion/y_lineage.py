"""Conservative local Y-chromosome placement on a pinned, licensed YFull tree."""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
from uuid import uuid4

from . import core, gene_region, mitochondria, net
from .i18n import t

RESULT = "y_lineage.json"
JOB = ".y-lineage-job.json"
TREE = "YFull YTree 13.05.0"
DATA_COMMIT = "79315bdc02c77e6b719b39fc54f44c8b7b7b6e7a"
DATA_URL = f"https://raw.githubusercontent.com/tpinotti/ybyra/{DATA_COMMIT}/trees/yfull/"
SOURCE = "https://github.com/YFullTeam/YTree"
ADAPTED_SOURCE = f"https://github.com/tpinotti/ybyra/tree/{DATA_COMMIT}/trees/yfull"
LICENSE = "CC BY 4.0"
FILES = {
    "LICENSE.txt": "9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411",
    "yFull.13.complete.tree": "6c35bc388a182c1fc9364154d517dc9bdbfe3fb2986f6f0b8c063dc290a50e8d",
    "hg37/yFull.13.hg37.tsv": "32c706878031aad7d1c9cbea74f5e89f9562716bc45367e1ae5d2f76966eb71c",
    "hg38/yFull.13.hg38.tsv": "5ddf75aca5bf7f75cdde72a9a928800d6b95a9d692e71ceb7884e5cb73c98fd4",
    "hg38/version.tsv": "004d4117c069fa61870694945804c900e6bbe9cddeb7969feb0cba23347b78f9",
}
ASSEMBLY = {"GRCh37": (249250621, 59373566, "hg37/yFull.13.hg37.tsv"),
            "GRCh38": (248956422, 57227415, "hg38/yFull.13.hg38.tsv")}
# Assembly-specific pseudoautosomal boundaries (1-based inclusive), excluded
# from haploid Y placement. Only the between-PAR interval is usable.
NON_PAR = {'GRCh37': (2699521, 59034049), 'GRCh38': (2781480, 56887902)}
MIN_DEPTH = 10
MIN_MAJORITY = .90
MIN_ORIENTATION = 2
MIN_BRANCH_MARKERS = 2
MIN_PATH_MARKERS = 3
ROOT = "ybyra"
FLAGS = 0xf04
METHOD = 2


class Refused(ValueError):
    pass


def _folder() -> Path:
    configured = os.environ.get("SCHOLION_YDNA_DATA")
    return Path(configured).expanduser() if configured else core.repo_dir() / "yDNA-data" / "yfull-13.05.0"


def _sha(path: Path) -> str:
    return mitochondria._digest(str(path), mitochondria._witness(path))


def _file_status(folder: Path) -> str:
    if any(not (folder / name).is_file() for name in FILES):
        return "needs_data"
    if any(_sha(folder / name) != digest for name, digest in FILES.items()):
        return "data_mismatch"
    return "ready"


def prepare() -> dict:
    """Only fixed, licensed public reference assets; no personal data is sent."""
    folder = _folder()
    if net.offline():
        return {**report(), "status": "offline", "message": t("y.status.offline")}
    with tempfile.TemporaryDirectory(prefix="scholion-y-reference-") as tmp:
        stage = Path(tmp)
        try:
            for name, expected in FILES.items():
                target = folder / name
                if target.is_file() and _sha(target) == expected:
                    continue
                value = net.get_text(DATA_URL + name, timeout=60)
                if value is None:
                    raise Refused("download_failed")
                payload = value.encode("utf-8")
                if hashlib.sha256(payload).hexdigest() != expected:
                    raise Refused("data_mismatch")
                source = stage / name
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_bytes(payload)
            for name in FILES:
                source = stage / name
                if source.is_file():
                    target = folder / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    # Atomic, same-filesystem publication of public data.
                    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as local:
                        local.write(source.read_bytes())
                        cache = Path(local.name)
                    try:
                        os.replace(cache, target)
                    finally:
                        cache.unlink(missing_ok=True)
        except (OSError, Refused) as exc:
            status = str(exc) if isinstance(exc, Refused) else "download_failed"
            return {**report(), "status": status, "message": t("y.status." + status)}
    return report()


def _identity(bam: Path, index: Path, fasta: Path) -> list[str]:
    return [*mitochondria._source_witness(bam, index), mitochondria._witness(fasta),
            mitochondria._witness(Path(str(fasta) + ".fai"))]


def _inputs():
    bam, index = mitochondria._alignment()
    fasta = gene_region.reference_path()
    if not bam:
        return "needs_bam", bam, index, fasta
    if not index:
        return "needs_index", bam, index, fasta
    if not fasta or not Path(str(fasta) + ".fai").is_file():
        return "needs_reference", bam, index, fasta
    try:
        import pysam  # noqa: F401 -- optional genome extra
    except ImportError:
        return "needs_tools", bam, index, fasta
    return "ready", bam, index, fasta


def _job() -> dict:
    from .recompute import _alive
    try:
        value = json.loads((core.profile_dir() / JOB).read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            return {}
        if value.get("status") == "running" and not _alive(value.get("pid")):
            value["status"] = "interrupted"
        return value
    except (ValueError, OSError, AttributeError):
        return {}


def _progress(stage: str) -> None:
    with core.profile_write_lock():
        job = _job()
        if job.get("status") == "running":
            if job.get("cancel_requested"):
                raise Refused("cancelled")
            if stage != job.get("stage"):
                core.write_json(core.profile_dir() / JOB, {**job, "stage": stage})


def _method() -> dict:
    return {"revision": METHOD, "tree": TREE, "source_commit": DATA_COMMIT, "files": FILES,
            "thresholds": {"depth": MIN_DEPTH, "majority": MIN_MAJORITY,
                           "each_orientation": MIN_ORIENTATION, "branch_markers": MIN_BRANCH_MARKERS,
                           "path_markers": MIN_PATH_MARKERS, "map_quality": 30, "base_quality": 30}}


@core.in_reading
def report() -> dict:
    status, bam, index, fasta = _inputs()
    folder = _folder()
    try:
        data_status = _file_status(folder)
    except OSError:
        data_status = "data_mismatch"
    if status == "ready":
        status = data_status
    try:
        saved = core.read_profile_json(core.profile_dir() / RESULT)
        result = {key: value for key, value in saved.items() if key != "source"} if saved else None
        current = bool(saved and bam and index and fasta and status == "ready"
                       and saved.get("source") == _identity(bam, index, fasta) and saved.get("method") == _method())
    except (OSError, ValueError, TypeError, AttributeError):
        result, current, status = None, False, "unreadable"
    if result:
        result["explanation"] = _explanation(result, current)
    job = _job()
    can_analyze = status == "ready"
    if job.get("status") == "running":
        status = "running"
    return {"status": status, "message": t("y.status." + status), "can_analyze": can_analyze,
            "data_status": data_status, "current": current, "result": result, "job": job,
            "tree": TREE, "source": SOURCE, "adapted_source": ADAPTED_SOURCE, "license": LICENSE,
            "limits": [t("y.limit.lineage"), t("y.limit.resolution")]}


def _table(folder: Path, assembly: str) -> tuple[dict, dict[int, tuple[str, str, str]], dict]:
    if _file_status(folder) != "ready":
        raise Refused("data_mismatch")
    with (folder / "yFull.13.complete.tree").open(encoding="utf-8", newline="") as stream:
        parents = {row["id"]: row["parent"] for row in csv.DictReader(stream)}
    paths: dict[str, tuple[str, ...] | None] = {ROOT: ()}
    for node in parents:
        route = []
        cursor = node
        while cursor not in paths and cursor in parents and cursor not in route:
            route.append(cursor)
            cursor = parents[cursor]
        prefix = paths.get(cursor)
        for child in reversed(route):
            prefix = (*prefix, child) if prefix is not None else None
            paths[child] = prefix
    markers = {}
    excluded = 0
    excluded_par = 0
    non_par = NON_PAR[assembly]
    with (folder / ASSEMBLY[assembly][2]).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        for item in reader:
            pos, ancestor, derived, node = int(item["position"]), item["anc"], item["der"], item["id"]
            if (len(ancestor) != 1 or len(derived) != 1 or ancestor not in "ACGT" or derived not in "ACGT"
                    or ancestor == derived or not 1 <= pos <= ASSEMBLY[assembly][1]):
                excluded += 1
                continue
            if not non_par[0] <= pos <= non_par[1]:
                excluded_par += 1
                continue
            if pos in markers or parents.get(node) != item["parent"]:
                raise Refused("data_mismatch")
            markers[pos] = (ancestor, derived, node)
    return paths, markers, {"excluded_non_snp": excluded, "excluded_par": excluded_par, "unlinked_nodes": sum(p is None for p in paths.values())}


def _reference(bam: Path, fasta: Path):
    import pysam
    options = {"reference_filename": str(fasta)} if bam.suffix.lower() == ".cram" else {}
    mode = "rc" if options else "rb"
    with pysam.AlignmentFile(str(bam), mode, require_index=True, **options) as alignment:
        header = alignment.header.to_dict()
        chromosomes = header.get("SQ", [])
        y = [row for row in chromosomes if row["SN"] in ("Y", "chrY")]
        if not y:
            raise Refused("no_y_reads")
        if len(y) != 1 or len({item["SM"] for item in header.get("RG", []) if item.get("SM")}) > 1:
            raise Refused("source_mismatch")
        nuclear = [row["LN"] for row in chromosomes if row["SN"] in ("1", "chr1")]
        builds = [k for k, (one, length, _) in ASSEMBLY.items() if nuclear == [one] and y[0]["LN"] == length]
        if len(builds) != 1:
            raise Refused("source_mismatch")
        with pysam.FastaFile(str(fasta)) as reference:
            # BAM and reference may spell chrY differently; do not confuse two
            # competing contigs or two versions with the same name.
            contigs = [name for name in reference.references if name in ("Y", "chrY")]
            if len(contigs) != 1 or reference.get_reference_length(contigs[0]) != y[0]["LN"]:
                raise Refused("source_mismatch")
            one = [name for name in reference.references if name in ("1", "chr1")]
            if len(one) != 1 or reference.get_reference_length(one[0]) != nuclear[0]:
                raise Refused("source_mismatch")
            sequence = reference.fetch(contigs[0]).upper()
        checksum = hashlib.md5(sequence.encode("ascii")).hexdigest()
        if y[0].get("M5") and y[0]["M5"].lower() != checksum:
            raise Refused("source_mismatch")
        verification = "md5" if y[0].get("M5") else "lengths_and_marker_reference"
        return builds[0], y[0]["SN"], sequence, verification, checksum


def _column_counts(bam: Path, fasta: Path, contig: str, markers: dict):
    import pysam
    # Visit each bounded interval once; 100 kb windows avoid a random indexed
    # seek for each of the hundreds of thousands of marker positions.
    window = 100_000
    windows = sorted({(pos-1)//window for pos in markers})
    mode = "rc" if bam.suffix.lower() == ".cram" else "rb"
    options = {"reference_filename": str(fasta)} if mode == "rc" else {}
    with pysam.AlignmentFile(str(bam), mode, require_index=True, **options) as alignment:
        length = alignment.get_reference_length(contig)
        for block in windows:
            _progress("reads")
            for col in alignment.pileup(contig, block*window, min(length, (block+1)*window), truncate=True,
                                        stepper="samtools", min_mapping_quality=30, min_base_quality=30,
                                        flag_filter=FLAGS, max_depth=10000, ignore_overlaps=True,
                                        ignore_orphans=True, compute_baq=False):
                pos = col.reference_pos + 1
                if pos in markers:
                    yield pos, Counter(col.get_query_sequences(add_indels=False, mark_matches=False))


def _observations(bam: Path, fasta: Path, contig: str, sequence: str, markers: dict) -> tuple[dict, dict]:
    states: dict[str, Counter[str]] = {"derived": Counter(), "ancestral": Counter()}
    usable = {pos: info for pos, info in markers.items() if sequence[pos-1] in info[:2]}
    counts = Counter(reference_mismatch=len(markers)-len(usable))
    for pos, pile in _column_counts(bam, fasta, contig, usable):
        depth = sum(pile[b] + pile[b.lower()] for b in "ACGT")
        if depth < MIN_DEPTH:
            continue
        anc, der, node = usable[pos]
        available = []
        for state, allele in (("ancestral", anc), ("derived", der)):
            forward, reverse = pile[allele], pile[allele.lower()]
            if ((forward + reverse) / depth >= MIN_MAJORITY and min(forward, reverse) >= MIN_ORIENTATION):
                available.append(state)
        if len(available) == 1:
            status = available[0]
            states[status][node] += 1
            counts[status] += 1
        else:
            counts["uncertain"] += 1
    quality = {"markers": len(markers), "checked_reference": len(usable),
               "reference_mismatch": counts["reference_mismatch"],
               "derived": counts["derived"], "ancestral": counts["ancestral"],
               "uncertain": counts["uncertain"],
               "not_read": len(usable)-counts["derived"]-counts["ancestral"]-counts["uncertain"]}
    return states, quality


def _placement(paths: dict, state: dict) -> dict:
    derived, ancestral = state["derived"], state["ancestral"]
    unlinked = sum(count for node, count in derived.items() if not paths.get(node))
    if unlinked:
        return {"status": "unlinked_markers", "name": None, "unlinked_derived": unlinked, "path": []}
    if not derived:
        return {"status": "insufficient_coverage", "name": None, "path": []}
    # A reported clade must have positive evidence on every claimed path, and
    # never assume absence of a marker means an ancestral allele. Separate
    # branches with positive support force a conservative shared placement.
    routes = sorted((paths[node] for node in derived), key=len)
    # The shallowest positive branch is often an ancestor of all others. Use
    # maximal routes only so ancestral positive markers never shorten the path.
    maximal = [route for route in routes if not any(other[:len(route)] == route and len(other)>len(route)
                                                    for other in routes)]
    shared = []
    for values in zip(*maximal):
        if len(set(values)) != 1:
            break
        shared.append(values[0])
    path = []
    terminal = None
    total = 0
    for node in shared:
        if ancestral[node]:
            break
        total += derived[node]
        path.append({"name": node, "derived": derived[node], "ancestral": ancestral[node]})
        if derived[node] >= MIN_BRANCH_MARKERS and total >= MIN_PATH_MARKERS:
            terminal = node
    if not terminal:
        status = "ambiguous" if len(maximal) > 1 or any(ancestral[n] for n in shared) else "insufficient_coverage"
        return {"status": status, "name": None, "path": path}
    index = next(i for i, item in enumerate(path) if item["name"] == terminal)
    proven = path[:index+1]
    status = "classified" if len(maximal) == 1 and terminal == maximal[0][-1] else "partial"
    return {"status": status, "name": terminal, "path": proven,
            "supporting_markers": sum(item["derived"] for item in proven),
            "unresolved_derived_markers": sum(derived.values()) - sum(item["derived"] for item in proven)}


def _branch_diagnostics(paths: dict, states: dict) -> list[dict]:
    """Rank explanatory candidate paths; these counts never confer a placement."""
    derived = states["derived"]
    ancestral = states["ancestral"]
    total = sum(derived.values())
    candidates = []
    for node, count in derived.items():
        route = paths.get(node)
        if not route or count < MIN_BRANCH_MARKERS:
            continue
        supporting = sum(derived[n] for n in route)
        if supporting < MIN_PATH_MARKERS:
            continue
        conflicts = sum(ancestral[n] for n in route)
        candidates.append({"name": node, "path": list(route), "supporting": supporting,
                           "terminal_supporting": count, "ancestral_conflicts": conflicts,
                           "derived_elsewhere": total - supporting,
                           "branch_evidence": [{"name": n, "derived": derived[n], "ancestral": ancestral[n]}
                                               for n in route if derived[n] or ancestral[n]]})
    candidates.sort(key=lambda c: (c["ancestral_conflicts"] + c["derived_elsewhere"],
                                   -c["terminal_supporting"], -len(c["path"]), c["name"]))
    # Exclude nested alternatives so the report compares distinct branches.
    alternatives: list[dict] = []
    for candidate in candidates:
        route = candidate["path"]
        if any(route[:len(a["path"])] == a["path"] or a["path"][:len(route)] == route
               for a in alternatives):
            continue
        alternatives.append(candidate)
        if len(alternatives) == 3:
            break
    return alternatives


def _explanation(result: dict, current: bool) -> dict:
    placement, quality = result["placement"], result["quality"]
    status = placement["status"]
    name = placement.get("name")
    if name:
        conclusion = t("y.explain." + status, name=name)
    else:
        conclusion = t("y.explain." + status)
    read = quality["derived"] + quality["ancestral"]
    candidates = result.get("branch_diagnostics") or []
    leading = None
    if current and status in ("ambiguous", "partial") and candidates:
        first = candidates[0]
        score = first["supporting"] - first["ancestral_conflicts"]
        second = candidates[1] if len(candidates) > 1 else None
        if score > 0 and (second is None or score > second["supporting"] - second["ancestral_conflicts"]):
            leading = first
    return {
        "candidate_summary": t("y.explain.leading", name=leading["name"]) if leading else None,
        "conclusion": conclusion,
        "current": current,
        "read": read,
        "total": quality["markers"],
        "quality_summary": t("y.explain.coverage", read=read, total=quality["markers"],
                             uncertain=quality["uncertain"], not_read=quality["not_read"],
                             mismatch=quality["reference_mismatch"]),
        "action": t("y.explain.recompute" if "branch_diagnostics" not in result else
                    "y.explain.resolved" if status == "classified" else
                    "y.explain.review" if result["branch_diagnostics"] else "y.explain.no_candidates"),
        "candidates": candidates,
        "path": [row["name"] for row in placement["path"]],
    }


def _analyze() -> dict:
    status, bam, index, fasta = _inputs()
    if status != "ready" or not bam or not index or not fasta:
        return report()
    folder = _folder()
    try:
        witness = _identity(bam, index, fasta)
        _progress("reference")
        assembly, contig, sequence, verification, checksum = _reference(bam, fasta)
        paths, markers, extra_quality = _table(folder, assembly)
        states, quality = _observations(bam, fasta, contig, sequence, markers)
        placement = _placement(paths, states)
        result = {"schema": 1, "source": witness, "created_at": datetime.now(timezone.utc).isoformat(),
                  "assembly": assembly, "reference_verification": verification, "reference_md5": checksum,
                  "method": _method(), "quality": {**quality, **extra_quality}, "placement": placement,
                  "branch_diagnostics": _branch_diagnostics(paths, states)}
        with core.profile_write_lock():
            _progress("saving")
            _, current_bam, current_index, current_fasta = _inputs()
            if not current_bam or not current_index or not current_fasta or (
                    witness != _identity(current_bam, current_index, current_fasta) or _file_status(folder) != "ready"):
                raise Refused("source_changed")
            core.write_json(core.profile_dir() / RESULT, result)
            core.write_json(core.profile_dir() / JOB, {**_job(), "status": "completed"})
    except (OSError, ValueError, KeyError, TypeError) as exc:
        status = str(exc) if isinstance(exc, Refused) else "unreadable"
        return {**report(), "status": status, "message": t("y.status." + status)}
    return {**report(), "status": "analyzed", "message": t("y.status.analyzed")}


@core.in_reading
def analyze(confirm: bool = False, cancel: bool = False, prepare_data: bool = False) -> dict:
    if cancel is True:
        with core.profile_write_lock():
            job = _job()
            if job.get("status") == "running":
                core.write_json(core.profile_dir() / JOB, {**job, "cancel_requested": True})
        return report()
    if confirm is not True:
        return report()
    if prepare_data is True:
        return prepare()
    with core.profile_write_lock():
        before = report()
        if before["status"] == "running" or not before["can_analyze"]:
            return before
        job_id = uuid4().hex
        core.write_json(core.profile_dir() / JOB, {"status": "running", "pid": os.getpid(), "id": job_id,
                        "stage": "reference", "cancel_requested": False})
    status = "interrupted"
    try:
        answer = _analyze()
        status = "completed" if answer["status"] == "analyzed" else answer["status"]
    except KeyboardInterrupt:
        status = "cancelled"
        answer = {**report(), "status": status, "message": t("y.status.cancelled")}
    finally:
        with core.profile_write_lock():
            job = _job()
            if job.get("id") == job_id:
                job = {**job, "status": status}
                core.write_json(core.profile_dir() / JOB, job)
    return {**answer, "job": job}


def summary() -> dict:
    if not (core.profile_dir() / RESULT).is_file():
        return {"status": "not_analyzed", "current": False, "name": None, "tree": TREE}
    data = report()
    result = data.get("result") or {}
    placement = result.get("placement") or {}
    return {"status": placement.get("status", data["status"]), "current": data["current"],
            "name": placement.get("name"), "tree": TREE,
            "explanation": result.get("explanation")}


def markdown(data: dict) -> str:
    lines = [f"# {t('y.title')}", data["message"], TREE + " · " + SOURCE + " · " + LICENSE]
    if result := data.get("result"):
        placement, quality = result["placement"], result["quality"]
        if not data["current"]:
            lines.append(t("y.stale"))
        explanation = result.get("explanation") or _explanation(result, data["current"])
        lines.extend([explanation["conclusion"], explanation["quality_summary"], explanation["action"]])
        if explanation.get("candidate_summary"):
            lines.append(explanation["candidate_summary"])
        for candidate in explanation["candidates"]:
            lines.append(t("y.explain.candidate", **candidate))
        lines.append(t("y.quality", **quality))
        lines.append(t("y.reference." + result["reference_verification"]) + " · " + result["assembly"])
        lines.append(" → ".join(row["name"] for row in placement["path"] if row["derived"]))
    return "\n\n".join([*lines, *data["limits"]])


def summary_text(data: dict) -> str:
    if not data or data.get("status") == "not_analyzed":
        return ""
    if not data.get("current"):
        return t("y.stale")
    explanation = data.get("explanation") or {}
    conclusion = explanation.get("conclusion") or (t("y.placement." + data["status"]) + (" · " + data["name"] if data.get("name") else ""))
    return " ".join(filter(None, (explanation.get("candidate_summary"), conclusion)))
