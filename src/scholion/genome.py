"""Access to the PERSONAL genomic database (the patient's full VCF).

Separation of layers:
  - loci.json (coordinates) — a PORTABLE public reference book (in knowledge/).
  - the VCF itself (genome/*.full.vcf.gz) — PERSONAL, only on the owner's local machine.
    Path: env SCHOLION_GENOME_VCF, otherwise a search in <repo>/genome/. Never enters git (.gitignore).

A query by position goes through bcftools (when installed) or pysam (fallback). Returns the
patient's genotype in allele letters — used by compute_phenotype and by the locus lookup.
"""
from __future__ import annotations
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
from contextlib import contextmanager, ExitStack
from functools import lru_cache, wraps
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import core
from .i18n import t as _t

_ENSEMBL = "https://rest.ensembl.org/variation/human/{}?content-type=application/json"


def loci() -> Dict[str, Any]:
    return core.loci()


def locus(rsid: str) -> Optional[Dict[str, Any]]:
    return loci().get("loci", {}).get(rsid)


# ---- universal resolution rsID → GRCh38 coordinate (live Ensembl + cache) ----
def _cache_file() -> Path:
    p = core.mkdir_private(core.cache_dir())
    return p / "rsid_cache.json"


def _load_cache() -> Dict[str, Any]:
    f = _cache_file()
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except Exception:  # quiet: a cache miss; the rsID is resolved from the catalogue or Ensembl again
        return {}


def _save_cache(d: Dict[str, Any]) -> None:
    try:
        core.write_json(_cache_file(), d, indent=1)
    except Exception:  # quiet: a failed cache write loses only the cache, never the answer
        pass


def _mark_depth_unverified(out: Dict[str, Any]) -> None:
    """A row that IS in the file is read — and says what it does not know.

    Decided HERE, in the reader, so that every face says it the same way
    (owner, 18.09.2026): where the row states no depth and no alignment is on
    this machine to measure one, the answer is «read from the file, the depth of
    reading not verified». A row that carries its own depth needs no caveat, and
    with an alignment at hand the depth is measurable — the coverage step's job.
    """
    if out.get("depth") is not None:
        return
    try:
        from .gene_region import bam_path
        if bam_path():
            return
    except Exception:                                                # noqa: BLE001 — no alignment to ask
        pass  # quiet: no alignment found means the row is marked depth-unverified, the cautious side
    out["depth_unverified"] = True
    note = _t("genome.depth_unverified")
    out["note"] = (str(out["note"]).rstrip() + " " + note) if out.get("note") else note


def resolve_rsid(rsid: str, allow_network: bool = True, *,
                 details: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """Resolve a public identifier; optional details distinguish failure causes.

    The legacy return remains a locus or None. Only an explicit public rsID may
    leave the machine. A failed request is never a successful empty catalogue.
    """
    def state(status: str, reason: Optional[str] = None, **extra: Any) -> None:
        if details is not None:
            details.update(status=status, reason=reason, **extra)

    rsid = (rsid or "").strip().lower()
    if not re.fullmatch(r"rs[0-9]+", rsid):
        state("refused", "invalid_identifier")
        return None
    loc = locus(rsid)
    if loc:
        state("resolved", source="catalog")
        return {**loc, "rsid": rsid, "source": "catalog"}
    review = loci().get("review_loci", {}).get(rsid)
    if review:
        state("resolved", source="catalog", scope="review_table")
        return {**review, "rsid": rsid, "source": "catalog"}
    from .panel_reference import catalogue_records
    annotation = catalogue_records().get(rsid)
    if annotation:
        state("resolved", source="catalog")
        return {**annotation, "rsid": rsid, "source": "catalog", "reference_annotation_only": True}
    cache = _load_cache()
    if rsid in cache:
        state("resolved", source="cache", mapping_strand=cache[rsid].get("mapping_strand"))
        return {**cache[rsid], "rsid": rsid, "source": "cache"}
    from . import net
    if not allow_network or net.offline():
        state("refused", "local_only")
        return None
    try:
        data = net.get_json(_ENSEMBL.format(rsid))
        if data is None:
            state("unavailable", "source_unavailable")
            return None
        if not data:
            state("not_found", "not_found")
            return None
        if not isinstance(data, dict) or "error" in data:
            state("unavailable", "invalid_response")
            return None
        mappings = [x for x in data.get("mappings", []) if isinstance(x, dict)
                    and x.get("assembly_name") == "GRCh38"
                    and str(x.get("seq_region_name", "")) in _MAIN_CHR]
        if not mappings:
            state("unresolved", "no_supported_mapping")
            return None
        identities = {(str(x.get("seq_region_name")), x.get("start"), x.get("end"),
                       x.get("allele_string"), x.get("strand")) for x in mappings}
        if len(identities) != 1:
            state("unresolved", "ambiguous_mapping")
            return None
        mm = mappings[0]
        if mm.get("strand") != 1:
            state("unresolved", "orientation_unverified")
            return None
        al = (mm.get("allele_string", "") or "").upper().split("/")
        position = int(mm["start"])
        if position < 1 or len(al) < 2 or any(not value for value in al):
            state("unavailable", "invalid_response")
            return None
        rec = {"chrom": str(mm["seq_region_name"]), "pos": position,
               "ref": al[0], "alt": "/".join(al[1:]),
               "mapping_strand": 1, "mapping_assembly": "GRCh38",
               "coordinate_source": _ENSEMBL.format(rsid),
               "clinical_significance": data.get("clinical_significance", []),
               "consequence": data.get("most_severe_consequence"), "gene": None}
        cache[rsid] = rec
        try:
            _save_cache(cache)
        except OSError:
            state("resolved", cache_write_failed=True)
        state("resolved", source="ensembl", mapping_strand=1)
        return {**rec, "rsid": rsid, "source": "ensembl"}
    except Exception:  # malformed or unreachable source; never fabricate a coordinate
        state("unavailable", "source_unavailable")
        return None


_MAIN_CHR = {str(i) for i in range(1, 23)} | {"X", "Y", "MT", "M"}


def _search_bases() -> List[Path]:
    bases = list(core.genome_bases())
    cfg = core.source_config().get("genome")
    if cfg:
        bases.insert(0, Path(cfg).expanduser())
    return bases


#: Options that name a FILE of positions. The lower-case `-r`/`-t` carry an
#: interval written out in the command itself; the upper-case ones carry a list,
#: and a call restricted to a list is a call at chosen sites.
_SITES_OPTS = ("-R", "-T", "--regions-file", "--targets-file")


def _vcf_stamp(vcf: str) -> Optional[tuple]:
    """Distinguish replaced, modified and re-indexed inputs even at the same path."""
    def stamp(path):
        st = os.stat(path)
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

    def sidecar(suffix):
        try:
            return stamp(str(vcf) + suffix)
        except FileNotFoundError:
            return None

    try:
        return stamp(vcf), sidecar(".tbi"), sidecar(".csi")
    except OSError:
        return None


@contextmanager
def _header_scope():
    # Equal-sized in-place writes can share all stat fields on Windows.
    # Revalidate headers on the next reading even if the file clock did not tick.
    yield object()


def _per_vcf(fn):
    """Reuse header information only inside a single reading of the same file."""
    @wraps(fn)
    def read(vcf):
        scope = core.reading_resource(_header_scope)
        if scope is None:
            return fn.__wrapped__(vcf, None)
        stamp = _vcf_stamp(vcf)
        return fn(vcf, (scope, stamp)) if stamp is not None else fn.__wrapped__(vcf, None)

    read.cache_clear = fn.cache_clear
    read.cache_info = fn.cache_info
    return read


@_per_vcf
@lru_cache(maxsize=64)
def _header(vcf: str, _stamp: Optional[tuple] = None) -> List[str]:
    """The `##` lines of a VCF, up to the `#CHROM` row.

    One gzip member is enough for all of them, so this costs the same on a 200 MB
    file as on a fixture.
    """
    import gzip
    out: List[str] = []
    try:
        with gzip.open(vcf, "rt", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if not line.startswith("##"):
                    break
                out.append(line.rstrip("\n"))
                if len(out) > 600:                       # a header this long is a file we do not know
                    break
    except Exception:                                    # noqa: BLE001
        return []  # quiet: an unread header excludes no file; it stays a candidate for the person to choose
    return out


def carved_from_a_genome(vcf: str) -> Optional[str]:
    """Why this file is an extraction rather than a genome, or ``None``.

    What stood here was a set of four names — the outputs our own pipeline
    happened to write. A list of instances goes stale in silence, and this one
    did: an output written under a fifth name became a second candidate, the
    choice became ambiguous, and every locus in the product answered «not read»
    while the reads sat in the file beside it. Nothing failed, which is why it
    took a month to notice.

    The class is «this file was carved out of another one», and the file records
    it. bcftools writes its command into the header: a pileup restricted to a
    list of sites, or an annotation pass over another file's rows, is not the
    genome it came from. Our own writers stamp `##scholion=derived` as well, so a
    tool that leaves no command line of its own is covered too.

    A name is never consulted. `loci_sites.vcf.gz` renamed is still an extraction,
    and somebody else's `full.vcf.gz` that happens to match one of our names is
    still their genome.
    """
    for line in _header(vcf):
        if line.startswith("##scholion=derived"):
            return "declared"
        if line.startswith("##bcftools") and "Command=" in line:
            cmd = line.split("Command=", 1)[1].strip()
            toks = cmd.split()
            if toks and toks[0] == "annotate":
                return "annotated_copy"
            for i, tok in enumerate(toks):
                if tok in _SITES_OPTS and i + 1 < len(toks):
                    return "sites_only"
                if any(tok.startswith(o + "=") for o in _SITES_OPTS):
                    return "sites_only"
    return None


#: A gVCF is a valid genome file and is NOT a variants-only VCF: it carries
#: reference BLOCKS rather than one row per site, so a position inside a block
#: returns no row at all. Read as a plain VCF it answers «reference» for whole
#: stretches — including the stretches that were never covered. That is the same
#: silence this layer exists to remove, so a gVCF is named rather than read.
_GVCF_SUFFIXES = (".g.vcf.gz", ".gvcf.gz", ".g.vcf", ".gvcf")


def _is_gvcf(path) -> bool:
    return any(str(path).lower().endswith(s) for s in _GVCF_SUFFIXES)


def vcf_candidates() -> List[Path]:
    """Every file in the search path that could be THE genome — not just the first.

    Task 63. The old code took `sorted(glob(...))[0]` and said nothing. Three real
    shapes break on that, and all three are silent: a per-chromosome set, where
    `chr1.vcf.gz` sorts first and APOE on chromosome 19 then comes back as
    «reference» while `chr19.vcf.gz` is never opened; a folder holding two
    people's files, where the answer is about whoever's name sorts earlier; and a
    trio, which is one file but the same class of mistake one level down.

    Listing them is what makes the refusal possible. Choosing between them is not
    ours to do — the person knows which file is theirs, and `SCHOLION_GENOME_VCF`
    is how they say so.
    """
    return [p for p, _why in _weighed()]


def _sites_only(vcf: str) -> bool:
    """Only a readable, valid eight-column header proves a sites-only resource.

    An unreadable/malformed input stays visible for diagnosis, never disappears.
    No cache: a header may be repaired at the same path during this process.
    """
    import gzip
    try:
        with gzip.open(vcf, "rt", encoding="utf-8", errors="replace") as stream:
            for n, line in enumerate(stream):
                if line.startswith("#CHROM\t"):
                    return len(line.rstrip().split("\t")) == 8
                if not line.startswith("#") or n >= 600:
                    break
    except (OSError, EOFError):
        return False
    return False


def _all_vcfs() -> List[Path]:
    """Every `.vcf.gz` in the first search base that holds one, nothing removed."""
    for base in _search_bases():
        hits = sorted(glob.glob(str(base / "*.vcf.gz")))
        hits = [h for h in hits if Path(h).name not in ("clinvar.vcf.gz", "clinvar.chr.vcf.gz")
                and not h.endswith(".clinvar.vcf.gz") and not _is_gvcf(h) and not _sites_only(h)]
        if hits:
            return [Path(h) for h in hits]
    return []


def _weighed() -> List[tuple]:
    """(file, why-it-is-not-a-candidate) for every file, in one pass.

    The rule may NARROW the set; it may never empty it. A folder holding nothing
    but extractions still holds the person's reads, and «no genome found» would
    be a worse answer than the ambiguity — so when every file looks derived,
    nothing is excluded and the person is asked, as before.
    """
    hits = _all_vcfs()
    weighed = [(p, carved_from_a_genome(str(p))) for p in hits]
    if all(why for _p, why in weighed) if weighed else False:
        return [(p, None) for p in hits]
    return [(p, why) for p, why in weighed if not why]


def vcf_excluded() -> List[Dict[str, str]]:
    """The files the search set aside, each with the reason it gave.

    Printed rather than dropped: a folder that quietly lost a file to a rule is
    the same silence this whole layer exists to remove, and the reason is the
    thing that tells a person whether the rule was right about THEIR file.
    """
    hits = _all_vcfs()
    weighed = [(p, carved_from_a_genome(str(p))) for p in hits]
    if not weighed or all(why for _p, why in weighed):
        return []
    return [{"path": str(p), "why": why} for p, why in weighed if why]


def chosen_vcf() -> Optional[Path]:
    """The file the person picked, if they picked one and it is still there.

    `SCHOLION_GENOME_VCF` settles the question for one command; a person whose
    folder holds several files answers the same question at every start. The
    answer is theirs either way — this only stops it having to be given twice.
    """
    raw = core.chosen_genome_vcf()
    if not raw:
        return None
    p = Path(raw).expanduser()
    return p if p.exists() else None


def chosen_vcf_missing() -> Optional[str]:
    """A choice that names a file which is no longer there — said, never assumed away."""
    raw = core.chosen_genome_vcf()
    if raw and not Path(raw).expanduser().exists():
        return raw
    return None


def _resolved_vcf() -> Optional[Path]:
    """The file the search lands on, before it is asked whose it is."""
    env = core.patient_source_env("SCHOLION_GENOME_VCF")
    if env:
        p = Path(env).expanduser()
        return p if p.exists() else None
    picked = chosen_vcf()
    if picked is not None or (core.managed_patient_sources() and core._sources_file().get("genome_vcf")):
        return picked
    hits = vcf_candidates()
    return hits[0] if len(hits) == 1 and core.patient_source_allowed("genome_vcf", hits[0]) else None


def not_ours() -> Optional[Dict[str, Any]]:
    """Whether the genome found describes somebody other than this profile.

    Task 102. The project can fetch a published reference genome so that the
    genomic layer has something real to work on. It is a real genome of a real
    other person, and next to the demonstration profile — a fictional third
    person — it would produce a case belonging to nobody: this pharmacogenetic
    genotype, that laboratory history, one report. The folder says whose the
    file is (`SUBJECT.json`), the profile says whose its data are, and when the
    two differ nothing is read.
    """
    from . import subject as _subject
    p = _resolved_vcf()
    return _subject.genome_conflict(p) if p is not None else None


@core.memo_in_reading
def vcf_path() -> Optional[Path]:
    """Path to the personal full VCF. env SCHOLION_GENOME_VCF, or a search in genome/.

    Returns None when the folder holds MORE THAN ONE candidate. That is not a
    failure to find a genome — `available()` reports it as an ambiguity with the
    names in it — it is a refusal to answer as if the choice had been obvious.

    Returns None as well when the file belongs to a different person from the
    profile (`not_ours`). The check sits HERE, in the one place every reader of
    the genome passes through, rather than beside each conclusion: a caveat
    printed next to an answer is read after the answer has been believed.
    """
    p = _resolved_vcf()
    if p is None:
        return None
    from . import subject as _subject
    return None if _subject.genome_conflict(p) else p


@_per_vcf
@lru_cache(maxsize=8)
def samples_of(vcf: str, _stamp: Optional[tuple] = None) -> List[str]:
    """The sample names on the `#CHROM` line — the list, not the first one.

    A trio, a family file or a joint call carries several. Reading column ten
    without looking is how somebody's mother's genotype is reported as theirs.
    BGZF is ordinary gzip at the member level, so the header reads without tabix.
    """
    import gzip
    try:
        with gzip.open(vcf, "rt", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("#CHROM"):
                    return line.rstrip("\n").split("\t")[9:]
                if not line.startswith("#"):
                    break
    except Exception:  # quiet: no names gives sample_index None: refused as sample_not_chosen, never column 10
        return []
    return []


def sample_index(vcf: str) -> Optional[int]:
    """Which column answers — the chosen sample, or None when nobody chose.

    One sample: it is the one, and no choice was needed. Several: the choice is
    the person's, made with `SCHOLION_GENOME_SAMPLE`; until then nothing answers.
    """
    names = samples_of(vcf)
    want = core.patient_source_env("SCHOLION_GENOME_SAMPLE")
    if want:
        return names.index(want) if want in names else None
    return 0 if len(names) == 1 else None


#: Assemblies are told apart by the length of a chromosome, which is a fact about
#: the reference rather than a claim in a header somebody may have edited. chr1 is
#: enough on its own; chr2 and chrX are here for files whose header lists only a
#: few contigs. The numbers are the lengths in the primary assembly of each build.
from .clinvar_reference import LENGTH_TO_ASSEMBLY as _LENGTH_TO_ASSEMBLY

#: Only as a fallback: a `##reference=` line says what somebody wrote there, and
#: people write the path to a file they no longer have. A contig length cannot lie.
_REFERENCE_HINTS = (
    ("grch38", "GRCh38"), ("hg38", "GRCh38"),
    ("grch37", "GRCh37"), ("hg19", "GRCh37"), ("b37", "GRCh37"), ("hs37", "GRCh37"),
    ("chm13", "T2T-CHM13v2.0"), ("t2t", "T2T-CHM13v2.0"),
)

#: What a provider's own pipeline stamps into the header, and which build that
#: pipeline calls against. Task 75.
#:
#: This is the third-weakest evidence there is and it exists for one narrow,
#: real class: an exome or a panel whose header carries no `##contig` lengths
#: and whose data hold no variant past the end of chromosome 1 — nothing to
#: measure and nothing to probe. On a whole genome none of this is reached,
#: because the probe settles it from the data.
#:
#: Two rules make it evidence rather than a guess, and both are enforced by
#: `tests/test_a_provider_signature_names_a_build.py`:
#:
#:   * **every requirement must be present.** A signature that recognises only
#:     the PROVIDER answers nothing: DRAGEN runs against either build, so the
#:     Dante Labs entry demands the reference path as well, and it is the path
#:     that carries the build.
#:   * **every entry says why in prose.** «Sequencing.com → GRCh38» is a claim
#:     about what that service ships, and a claim nobody wrote down is one
#:     nobody can check when it stops being true.
#:
#: What is deliberately NOT here: «an array is GRCh37 by default». That is the
#: silent default this whole layer exists to remove — a genotyping array with
#: no evidence of its build gets `None`, and the genomic layer stays off.
_PROVIDER_SIGNATURES = (
    {"provider": "Sequencing.com", "assembly": "GRCh38",
     "needs": (r"##(source|dataAnalysisProvider)=Sequencing\.com",),
     "why": "the service builds against GRCh38 only, and stamps its own name into the header",
     "sample": "##dataAnalysisProvider=Sequencing.com"},
    {"provider": "Dante Labs (DRAGEN)", "assembly": "GRCh37",
     "needs": (r"##DRAGENCommandLine=<ID=dragen", r"##reference=\S*grch37\S*"),
     "why": ("DRAGEN runs against either build, so the provider alone settles nothing; "
             "the reference path in the same header is what names GRCh37"),
     "sample": ("##DRAGENCommandLine=<ID=dragen,Version=\"05.021\">\n"
                "##reference=file:///references/grch37/reference.bin")},
    {"provider": "Nebula Genomics (MegaBOLT)", "assembly": "GRCh38",
     "needs": (r"MegaBOLT_scheduler",),
     "why": "the MegaBOLT pipeline this provider runs is aligned to GRCh38",
     "sample": "##commandline=MegaBOLT_scheduler --runtype WGS"},
)


def _signature_assembly(head: str) -> Optional[Dict[str, str]]:
    """The provider signature this header carries, if every requirement is met."""
    for sig in _PROVIDER_SIGNATURES:
        if all(re.search(pat, head, re.I) for pat in sig["needs"]):
            return {"assembly": sig["assembly"], "provider": sig["provider"],
                    "why": sig["why"]}
    return None


def _header_text(vcf: str, limit: int = 4000) -> str:
    """The header of a VCF, however it is compressed. Stdlib only, on purpose.

    `gzip` reads BGZF because BGZF *is* gzip — a conforming reader does not care
    that the stream is made of blocks. So the header is available with no index,
    no bcftools and no pysam, which matters here: the check has to work in the
    installation where the least is present, not in the one where the most is.
    """
    try:
        import gzip
        opener = gzip.open if str(vcf).endswith((".gz", ".bgz")) else open
        out = []
        with opener(vcf, "rt", encoding="utf-8", errors="replace") as fh:   # type: ignore[operator]
            for i, line in enumerate(fh):
                if not line.startswith("#") or i > limit:
                    break
                out.append(line)
        return "".join(out)
    except (OSError, EOFError, UnicodeError):
        return ""


#: The last stretch of chr1 that exists in GRCh37 and does not exist in GRCh38.
#: A variant there is proof the file is not GRCh38 — the coordinate is past the
#: end of that chromosome. The test only ever adds information: rows found means
#: GRCh37, rows not found means nothing at all, and it is reported that way.
_BEYOND_GRCH38_CHR1 = (248956422, 249250621)


def _probe_assembly(vcf: str) -> Optional[str]:
    """Ask the data when the header will not say.

    A header can be silent — `bcftools view -G`, a hand-assembled file, a
    provider that strips contig lines. The variants themselves cannot be: a row
    on chr1 past 248,956,422 cannot exist in GRCh38, because the chromosome ends
    there. One indexed query settles it in one direction, which is more than the
    header gave us.
    """
    lo, hi = _BEYOND_GRCH38_CHR1
    try:
        rows = _query_region_range(vcf, "1", lo + 1, hi)
    except RangeNeedsIndex:
        # The probe did not run. «Rows not found» already means nothing here, and
        # «the probe could not be made» means nothing in exactly the same way.
        return None
    except Exception:  # quiet: a failed read (`linear.Unreadable("reader_failed")` included) claims no build; None leaves it unestablished
        return None
    return "GRCh37" if rows else None


class RangeNeedsIndex(Exception):
    """A question over a whole region asked of a file that has no index.

    The reader that needs no index reads the file once and keeps what was asked
    for: the catalogue's positions, and nothing else. A region is not a position
    — a gene is thousands of them, and they are not known in advance — so the
    single pass cannot answer one, and the seeking readers cannot either without
    the index they seek by.

    This is an exception rather than an empty list on purpose, and it is the
    whole point of the change. `[]` from a region query means «this gene carries
    no variants», which is a statement about the person; the same `[]` produced
    because nothing could read the file is a false one, delivered under a status
    line that says the genome is connected. That is the defect the index rule
    was written against, and returning an empty list here would have walked
    straight back into it through a side door.
    """


def _query_region_range(vcf: str, chrom: str, start: int, end: int) -> List[List[str]]:
    # The reader without an index cannot seek, and a region is a seek. Refuse by
    # name; the callers decide what to say, and one of them (`_probe_assembly`)
    # is entitled to shrug, because a probe that could not run has learned
    # nothing and claims nothing. Whether the single pass could read the file
    # is not asked here: it could not answer a region either way, and the
    # seeking readers below hand back `[]` for a file with no index — which is
    # the empty list this exception exists to keep out of a gene report.
    if engine_pin() == "linear" or not _index_usable(vcf):
        raise RangeNeedsIndex(chrom)
    name = contig_name(vcf, chrom)
    if name is None:
        raise ContigNotInFile(chrom)
    # A reader that failed raises `linear.Unreadable("reader_failed")`, the same
    # as `_query_region` does for one position: the exit code of bcftools used
    # to be ignored here, so «Could not load the index» parsed into no rows and
    # the gene report printed «0 variants in the gene».
    from . import linear as _lin
    if _have_bcftools():
        try:
            r = subprocess.run(["bcftools", "view", "-H", "-r", f"{name}:{start}-{end}", vcf],
                               capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError) as exc:
            raise _lin.Unreadable("reader_failed", f"bcftools: {type(exc).__name__}: {exc}") from exc
        if r.returncode != 0:
            raise _lin.Unreadable("reader_failed",
                                  f"bcftools exit {r.returncode}: {str(r.stderr or '').strip()[:300]}")
        return [ln.split("\t") for ln in r.stdout.splitlines() if ln.strip()]
    rows = _query_pysam(vcf, name, start, end)
    if rows is not None:
        return rows
    from . import tabixlite
    try:
        return tabixlite.query(vcf, name, start, window=end - start)
    except Exception as exc:
        raise _lin.Unreadable("reader_failed", f"tabix reader: {type(exc).__name__}: {exc}") from exc


class ContigNotInFile(RangeNeedsIndex):
    """A region asked on a contig the file does not hold.

    A subclass so that every caller that already refuses a region it cannot
    answer refuses this one too; the callers that can say WHY catch it first.
    """


#: How a build was established, weakest last. The order is the ranking: a fact
#: about the reference beats a claim in a header, and a claim beats an inference
#: about whoever produced the file.
ASSEMBLY_EVIDENCE = ("declared", "contig_length", "provider_signature",
                     "reference_line", "probe")

#: The two that are neither measured nor stated by the person. Everything shown
#: about a file established this way says so.
ASSEMBLY_WEAK = ("provider_signature", "reference_line")


@_per_vcf
@lru_cache(maxsize=8)
def assembly_evidence(vcf: str, _stamp: Optional[tuple] = None) -> Dict[str, Any]:
    """Which build, and HOW that was established. `{"assembly": None}` if it cannot be.

    Task 75 added the third step and, with it, the reason to return the step at
    all. Four routes lead to the same word «GRCh37», and they are not the same
    claim: a contig length is a fact about the reference, a `##reference=` line
    is a path somebody wrote and may no longer own, and a provider signature is
    an inference about the pipeline that made the file. Returning only the word
    made the strongest and the weakest indistinguishable downstream.
    """
    # Declared by the person beats anything we can infer. Someone who knows which
    # build their file is in should be able to say so in one variable rather than
    # be told to rewrite the header of a fifty-gigabyte file.
    declared = core.patient_source_env("SCHOLION_GENOME_ASSEMBLY")
    if declared:
        return {"assembly": declared.strip(), "how": "declared"}
    head = _header_text(vcf)
    if not head:
        probed = _probe_assembly(vcf)
        return {"assembly": probed, "how": "probe" if probed else None}
    for line in head.splitlines():
        if line.startswith("##contig=") and "length=" in line:
            try:
                length = int(line.split("length=", 1)[1].split(",")[0].split(">")[0])
            except (ValueError, IndexError):
                continue
            hit = _LENGTH_TO_ASSEMBLY.get(length)
            if hit:
                return {"assembly": hit, "how": "contig_length"}
    # The provider signature goes BEFORE the reference line and after the contig
    # lengths. Before, because a signature identifies the pipeline that actually
    # produced the file, while a reference path is a string about somebody's
    # disk; after, because a length cannot be edited into being wrong without
    # also being a different reference.
    sig = _signature_assembly(head)
    if sig:
        return {"assembly": sig["assembly"], "how": "provider_signature",
                "provider": sig["provider"], "why": sig["why"]}
    for line in head.splitlines():
        if line.startswith("##reference="):
            low = line.lower()
            for needle, name in _REFERENCE_HINTS:
                if needle in low:
                    return {"assembly": name, "how": "reference_line",
                            "detail": line.strip()[:200]}
    probed = _probe_assembly(vcf)
    return {"assembly": probed, "how": "probe" if probed else None}


def assembly_of(vcf: str) -> Optional[str]:
    """Which reference build this file was called against, or None if it cannot be told.

    None is a real answer and must not be turned into a guess. A file whose header
    carries no contig lengths, no signature and no reference line tells us nothing,
    and refusing on nothing is the same mistake as answering on nothing.
    """
    return assembly_evidence(vcf).get("assembly")


#: One cache, one way to clear it. This function used to be the cached one, and
#: callers — tests among them — clear it by name. Keeping a SECOND cache here so
#: that the old name still has a `cache_clear` of its own would leave two stores
#: of the same answer, cleared separately: the project's own defect class, in the
#: function that decides which coordinates a genome is read in.
assembly_of.cache_clear = assembly_evidence.cache_clear                  # type: ignore[attr-defined]
assembly_of.cache_info = assembly_evidence.cache_info                    # type: ignore[attr-defined]


#: Which field of a locus holds its position in which build. The catalogue's own
#: `pos` is and stays GRCh38 — adding a second build must not change the meaning
#: of a field that a hundred lines already read.
_POS_FIELD = {"GRCh38": "pos", "GRCh37": "pos_grch37"}


def locus_position(loc: Dict[str, Any], assembly: Optional[str]) -> Optional[int]:
    """This locus's position in that build, or None if the catalogue lacks it.

    None is an answer: a locus carried in GRCh38 only cannot be read out of a
    GRCh37 file, and the honest response is to say which build the coordinate is
    missing for. What must NOT happen is converting one coordinate into the
    other on the fly — the offset between builds is not constant even inside one
    chromosome (405 kb of spread on chr1 across the pairs measured on the corpus),
    so arithmetic would produce a plausible number pointing at the wrong base.
    """
    field = _POS_FIELD.get(assembly or "")
    if not field:
        return None
    pos = loc.get(field)
    return int(pos) if pos else None


def locus_alleles(loc: Dict[str, Any], assembly: Optional[str]) -> Dict[str, Any]:
    """Use a source-checked allele pair for this build, without changing its effect."""
    literal = _literal_snp_identity(loc, assembly)
    if literal:
        alternatives = literal["alternatives"]
        return {**loc, "ref": literal["reference"],
                "alt": alternatives[0] if len(alternatives) == 1 else "",
                "reading_alternatives": alternatives}
    mapping = (loc.get("assembly_alleles") or {}).get(assembly or "") or {}
    if (mapping.get("position") == locus_position(loc, assembly) and mapping.get("source")
            and {mapping.get("ref"), mapping.get("alt")} == {loc.get("ref"), loc.get("alt")}):
        return {**loc, "ref": mapping["ref"], "alt": mapping["alt"]}
    return loc


def catalogue_assemblies() -> List[str]:
    """The builds the catalogue can actually answer in, measured not declared.

    GRCh38 is the catalogue's own. GRCh37 is listed only when at least one locus
    carries `pos_grch37`, so a half-filled catalogue cannot advertise a build it
    would then refuse on. The count of loci per build is what `genome-status`
    prints, because «supports GRCh37» and «supports 30 of 54 loci in GRCh37» are
    different promises.
    """
    out = ["GRCh38"]
    if any(l.get("pos_grch37") for l in (loci().get("loci") or {}).values()):
        out.append("GRCh37")
    return out


def catalogue_coverage_by_assembly() -> Dict[str, int]:
    """How many loci each build can be read in — the honest form of the promise."""
    all_loci = (loci().get("loci") or {}).values()
    return {"GRCh38": sum(1 for l in all_loci if l.get("pos")),
            "GRCh37": sum(1 for l in all_loci if l.get("pos_grch37")),
            "total": len(list(all_loci))}


@lru_cache(maxsize=1)
def catalogue_assembly() -> str:
    """The build the coordinate catalogue is written in. One source: loci.json."""
    try:
        import json
        meta = json.loads((Path(__file__).resolve().parent / "knowledge" / "loci.json")
                          .read_text(encoding="utf-8")).get("_meta") or {}
        return str(meta.get("assembly") or "GRCh38")
    except (OSError, ValueError):
        return "GRCh38"


def unusable_nearby() -> Optional[Dict[str, str]]:
    """A genome file that IS there and cannot be read — named instead of ignored.

    `vcf_path` looks for `*.vcf.gz`, because that is the only shape the readers
    can seek into. Everything else is invisible to it, and "not connected" is
    then printed at a person whose genome is lying in that very folder. For the
    audience this project is for — people who have their own file — that is the
    first thing half of them will meet, and it reads as "your file is not
    supported" rather than "your file needs one command".

    Two shapes get here. A plain `.vcf`, which providers hand out routinely. And
    a `.vcf.gz` compressed with ordinary gzip rather than bgzip: it looks right,
    it is not, and `tabix` on it fails with a message about the format that
    explains nothing to someone who did not know there were two gzips.
    """
    for base in list(core.genome_bases()):
        for plain in sorted(glob.glob(str(base / "*.vcf"))):
            return {"path": plain, "reason": "plain", "fix": f"bgzip -c {plain} > {plain}.gz && tabix -p vcf {plain}.gz"}
        for gz in sorted(glob.glob(str(base / "*.vcf.gz"))):
            bad = file_unreadable(gz)
            if bad:
                return bad
    return None


def file_unreadable(path) -> Optional[Dict[str, str]]:
    """Is THIS file readable at all — asked of the file that was chosen.

    Task 64, and the reason it is a separate function. The diagnosis below was
    already correct; it was simply never asked when it mattered. `available()`
    called `unusable_nearby()` only when no VCF had been found or no reader was
    installed — and a reader is essentially always installed, so a `.vcf.gz`
    compressed with ordinary gzip was found by the glob, declared «Genome
    connected», and then answered `TT (reference)` at APOE on a file that cannot
    be read at all. The system held both facts and compared neither with the
    other. It is now asked of the chosen file, before anything is declared.
    """
    if path is None:
        return None
    p = str(path)
    if p.endswith(".vcf"):
        return {"path": p, "reason": "plain",
                "fix": f"bgzip -c {p} > {p}.gz && tabix -p vcf {p}.gz"}
    try:
        with open(p, "rb") as fh:
            head = fh.read(4)
    except OSError:
        return None
    # BGZF is a gzip member carrying an extra field; byte 3 (FLG) has FEXTRA set.
    if len(head) == 4 and head[:2] == b"\x1f\x8b" and not (head[3] & 0x04):
        return {"path": p, "reason": "gzip_not_bgzip",
                "fix": f"gunzip -c {p} | bgzip -c > {p}.bgz && mv {p}.bgz {p} && tabix -p vcf {p}"}
    if not _index_usable(p):
        # A file read from beginning to end has to be known to HAVE an end. The
        # seeking readers verify every block they land on and are told where to
        # land by the index; the single pass has neither, so the one thing that
        # proves the file ended where its writer stopped — the empty block bgzip
        # writes last — is demanded here, and only here. A file cut short by an
        # interrupted copy answered `assumed_ref` at every locus past the cut.
        from . import linear as _lin
        if _lin.bgzf_eof_missing(p):
            return {"path": p, "reason": "truncated",
                    "fix": f"cp /path/from/the/provider/{Path(p).name} {p}"}
        failed = _lin.pass_failure(p)
        if failed:
            # The pass over it was started in this process and did not reach
            # the end. Not «no reader»: a reader was there and the file stopped
            # it, and the detail says where.
            return {"path": p, "reason": "pass_failed", "detail": failed,
                    "fix": f"gzip -t {p}"}
    return None


#: Suffix → the class of input it is. Task 64: eleven formats printed one
#: sentence — «the full VCF is not connected» — at people whose file was lying in
#: that very folder. What each of these needs is different, and only naming the
#: class can say which. Extensions decide only what is LOOKED at; a consumer
#: array inside a `.zip` is claimed by the array reader before this table is
#: consulted, and never reaches it.
_FOREIGN_INPUTS = (
    ((".bcf",), "bcf"),
    ((".vcf.bgz", ".vcf.bz2", ".vcf.xz", ".vcf.zst"), "vcf_container"),
    ((".g.vcf.gz", ".gvcf.gz", ".g.vcf"), "gvcf"),
    ((".bam", ".cram", ".sam"), "alignment"),
    ((".fastq", ".fq", ".fastq.gz", ".fq.gz"), "reads"),
    ((".zip", ".tar", ".tar.gz", ".tgz", ".7z", ".rar"), "archive"),
    ((".23andme.txt", ".ancestrydna.txt"), "array"),
)


def _peek_text(path: str, limit: int = 8192) -> str:
    """The first few kilobytes of a file, whatever it is wrapped in.

    By magic bytes, not by extension. The corpus contains a VCF called `.bz2`, a
    VCF called `…vcf_5B1_5D.gz` (a provider URL-encoded the square brackets in
    its own file name) and a VCF that somebody opened in a spreadsheet and saved
    back with every header line in quotes. Not one of them can be recognised
    from its name, and all three are ordinary readable data.
    """
    try:
        with open(path, "rb") as fh:
            head = fh.read(4)
    except OSError:
        return ""
    try:
        if head[:2] == b"\x1f\x8b":
            import gzip as _gz
            with _gz.open(path, "rb") as fh:
                return fh.read(limit).decode("utf-8", "replace")
        if head[:3] == b"BZh":
            import bz2 as _bz
            with _bz.open(path, "rb") as fh:
                return fh.read(limit).decode("utf-8", "replace")
        if head[:6] == b"\xfd7zXZ\x00":
            import lzma as _xz
            with _xz.open(path, "rb") as fh:
                return fh.read(limit).decode("utf-8", "replace")
        if head[:2] == b"PK":
            import zipfile as _zip
            with _zip.ZipFile(path) as zf:
                names = [n for n in zf.namelist() if not n.endswith("/")]
                if not names:
                    return ""
                # The biggest member: a provider archive also carries its README,
                # and a README parses as nothing at all.
                with zf.open(max(names, key=lambda n: zf.getinfo(n).file_size)) as fh:
                    return fh.read(limit).decode("utf-8", "replace")
        with open(path, "rb") as fh:
            return fh.read(limit).decode("utf-8", "replace")
    except Exception:  # quiet: "" leaves a foreign file named by its extension; nothing is read from it
        return ""


#: `_sniff_kind` answers, keyed by the file's identity, for the reason given at
#: `array_genome._SNIFF_CACHE`: the folder is searched on every genome read.
_KIND_CACHE: Dict[Tuple[str, int, int], Optional[str]] = {}


def _sniff_kind(path: str) -> Optional[str]:
    """Name a data file by what is inside it, remembered while the file is unchanged."""
    try:
        st = os.stat(path)
    except OSError:
        return _sniff_kind_uncached(path)
    key = (str(path), st.st_size, st.st_mtime_ns)
    if key not in _KIND_CACHE:
        if len(_KIND_CACHE) > 4096:
            _KIND_CACHE.clear()
        _KIND_CACHE[key] = _sniff_kind_uncached(path)
    return _KIND_CACHE[key]


def _sniff_kind_uncached(path: str) -> Optional[str]:
    """Name a data file by what is inside it, when its name says nothing useful."""
    text = _peek_text(path)
    if not text:
        return None
    lines = [ln for ln in text.splitlines() if ln.strip()][:12]
    if not lines:
        return None
    first = lines[0].lstrip("\ufeff")
    if first.startswith("##fileformat=VCF") or first.startswith('"##fileformat=VCF'):
        # A VCF that went through a spreadsheet: every header line comes back
        # quoted and the commas inside descriptions are now field separators.
        # That is a different repair from «recompress it», so it is a different
        # sentence.
        if any(ln.startswith('"##') for ln in lines[1:]):
            return "vcf_spreadsheet"
        return "vcf_compressed"
    if any(ln.startswith("##FileFormat=Genos") or "##Columns=" in ln for ln in lines):
        return "genotype_table"
    # Complete Genomics shipped its own `var` table for years, and PGP is full of
    # them. It is a variant call set — just not in anybody else's format — and
    # the vendor's own converter turns it into a VCF in one command.
    if any(ln.startswith(">locus") and "varType" in ln for ln in lines) or \
            any("cgatools" in ln for ln in lines if ln.startswith("#")):
        return "cg_var_table"
    body = [ln for ln in lines if not ln.startswith(("#", '"#'))]
    if body:
        cells = body[0].split("\t")
        if len(cells) >= 4 and cells[1].strip().isdigit():
            return "variant_table"
    return None


def foreign_inputs() -> List[Dict[str, str]]:
    """Files in the genome folder that ARE genomic data and are not a readable VCF.

    Each is named by its own class, because «no genome» is false in front of a
    person whose BAM, FASTQ, BCF or provider archive is sitting right there. The
    array reader gets first refusal on archives and text exports: anything it
    claimed is not listed here, so a 23andMe zip reads as an array rather than
    being reported as an unopened archive.
    """
    from . import array_genome as _arr
    claimed = {str(_arr.array_path() or "")}
    out: List[Dict[str, str]] = []
    seen = set()
    for base in _search_bases():
        for hit in sorted(glob.glob(str(base / "*"))):
            if hit in claimed or hit in seen or Path(hit).is_dir() or not core.patient_source_allowed("genome", Path(hit)):
                continue
            low = hit.lower()
            if low.endswith(".tbi") or low.endswith(".csi"):
                continue
            # The gVCF test comes first: every gVCF name also ends in `.vcf.gz`,
            # and the generic skip below would swallow it into «this is the
            # genome» — which is exactly the reading that goes wrong.
            if _is_gvcf(low):
                seen.add(hit)
                out.append({"path": hit, "kind": "gvcf"})
                continue
            if low.endswith(".vcf.gz") or low.endswith(".vcf"):
                continue
            # The BYTES ARE ASKED FIRST, and the name only after them. A VCF
            # zipped by its provider used to be called «an archive, not opened
            # blind here» — true of the name and false of the file, which holds
            # one member and that member is a VCF. Looking inside is not opening
            # it blind; it is the opposite.
            kind = _sniff_kind(hit)
            if not kind:
                for suffixes, k in _FOREIGN_INPUTS:
                    if any(low.endswith(s) for s in suffixes):
                        kind = k
                        break
            if kind:
                seen.add(hit)
                out.append({"path": hit, "kind": kind})
    return out


def _index_usable(vp) -> bool:
    """An index that works, in either of the two shapes htslib writes.

    Two separate defects met here, and both printed a genotype-shaped non-answer
    — `genotype **?** ()` — over a file nothing could read.

    * Only `.tbi` was ever looked for. `.csi` is what tabix writes for long
      contigs and what several providers ship; a file indexed that way was
      declared connected and then answered nothing.
    * The reader was chosen by what is INSTALLED, not by what can be done with
      this file. pysam is installed almost everywhere, so a file with no index at
      all — or with a truncated one — reported «Genome connected» and answered
      out of an empty query. Every reader here seeks by position, so every reader
      needs an index; asking for one is not a preference of one backend.
    """
    tbi, csi = _tbi_usable(vp, ".tbi"), _tbi_usable(vp, ".csi")
    if not (tbi or csi):
        return False
    # `.csi` is readable by bcftools and by pysam. Our own `tabixlite` reads the
    # tabix index only — so on a machine with neither library a csi-only file is
    # NOT readable, and saying otherwise is how it came to answer «reference» at
    # every locus. The phase-0 report closed this item after measuring it on a
    # machine that had bcftools; the conclusion was true there and false here.
    return True if (_have_bcftools() or _have_pysam()) else tbi


def _tbi_usable(vp, suffix: str = ".tbi") -> bool:
    """A .tbi that EXISTS is not necessarily a .tbi that WORKS.

    tabixlite swallows a read error and returns nothing, and «nothing at this
    position» then becomes «homozygous reference» with an assumed_ref label — on
    every locus at once. Reproduced by truncating the index: the person was
    declared reference at SLCO1B1, CYP2C19, DPYD, TPMT and given advice on it. A
    real tabix index is a BGZF file; the cheap, honest check is that the sidecar
    is non-empty and carries the gzip magic. A deeper corruption still slips
    through — but the empty/truncated case, which is what a failed index build
    leaves behind, does not.
    """
    from pathlib import Path as _P
    tbi = _P(str(vp) + suffix)
    try:
        if tbi.stat().st_mtime_ns < _P(vp).stat().st_mtime_ns:
            return False
        with open(tbi, "rb") as fh:
            head = fh.read(2)
    except OSError:
        return False
    return len(head) == 2 and head == b"\x1f\x8b"


#: The readers this project can put a genome through, strongest first. The last
#: of them is not a seeking reader at all: it reads the file from end to end once
#: and keeps what was asked for. It is what answers when the file arrived without
#: an index and the machine has none of the tools that build one — which is the
#: ordinary machine, and was the machine the package was first reviewed on.
#: A closed vocabulary, because `SCHOLION_GENOME_ENGINE=bcftool` must not read
#: as «no preference» — that is the silent default the pin exists to remove.
ENGINES = ("bcftools", "pysam", "tabixlite", "linear")


def engine_pin() -> Optional[str]:
    """Which reader the person pinned, if any.

    Task 78. Without this the reader is whichever happens to be installed
    (`shutil.which("bcftools")`), and that is a property of the machine, not of
    the project. It matters for one specific reason: the internal reference
    test is run to measure what a NEW user gets — somebody with no external
    tools, going through `tabixlite` — and on a machine that has bcftools the
    same run silently measures the other path instead. The instrument was
    reading a different scale from the one printed on it. With the pin the run
    is made twice, once through each reader, and a disagreement between them is
    itself a measurement.
    """
    v = (os.environ.get("SCHOLION_GENOME_ENGINE") or "").strip()
    return v or None


def engine_problem() -> Optional[Dict[str, str]]:
    """Why a pinned reader cannot be used — a word nobody declared, or one that
    is not installed here.

    Both are refusals rather than fallbacks, and that is the whole point. Silently
    ignoring the pin gives a run through a different reader than the one asked
    for, which is exactly the state this was written to end — and it would do it
    at the moment somebody is trying to measure carefully.
    """
    pin = engine_pin()
    if pin is None:
        return None
    if pin not in ENGINES:
        return {"reason": "engine_unknown", "value": pin,
                "accepted": ", ".join(ENGINES)}
    if pin == "bcftools" and shutil.which("bcftools") is None:
        return {"reason": "engine_missing", "value": pin, "accepted": ""}
    if pin == "pysam" and not _pysam_importable():
        return {"reason": "engine_missing", "value": pin, "accepted": ""}
    return None


def _have_bcftools() -> bool:
    pin = engine_pin()
    if pin is not None and pin != "bcftools":
        return False
    return shutil.which("bcftools") is not None


#: The questions the genomic layer can be asked, in the order a reader meets
#: them. Each is answerable or not FOR THIS FILE, and the difference is a
#: property of the input rather than of the software.
ANSWERABLE_PATHS = ("loci", "pgx", "region", "clinvar", "acmg", "pgs")


def _scan_present(name: str) -> bool:
    """Whether the annotation this path reads has been produced for this file.

    ClinVar and the ACMG list are not computed at question time: a separate scan
    writes a table, and these paths read it. So «nothing found» has two very
    different causes — nothing is there, or the scan was never run — and only one
    of them is about the person.
    """
    for base in core.genome_bases():
        if (base / name).exists():
            return True
    return False


def answerable_paths(profile: Optional[str], ready: bool,
                     engine: Optional[str] = None) -> List[Dict[str, Any]]:
    """What may be asked of this input, and what closes each thing that may not.

    Written because an answer used to arrive with no statement of the question
    set it belonged to. A reader who is handed pharmacogenetics and nothing else
    concludes that pharmacogenetics is all there was to find; a reader who is
    told first which paths this file opens and which it shuts reads the same
    output as what it is. Observed from outside: a correct refusal, delivered
    without its frame, was read as a wrong answer.
    """
    from .engine import genomics as _g
    out: List[Dict[str, Any]] = []
    narrow = profile in _g.NARROW_INPUTS
    for path in ANSWERABLE_PATHS:
        item: Dict[str, Any] = {"path": path, "open": bool(ready)}
        if not ready:
            item["why"] = "no_genome"
        elif path == "region" and profile in ("array", "genotype_table"):
            # A chip reads the positions somebody chose; a gene is a stretch
            # nobody chose. This frame used to be built from the sequenced
            # path's readiness alone, so an array owner's status said «array
            # connected» on one line and «no genome» on every path of the next
            # six — the catalogue and the pharmacogenetics resting on it, which
            # a chip answers as designed, were shut with the wrong reason.
            item["open"] = False
            item["why"] = "not_sequenced"
        elif path == "region" and engine in ("linear", "container"):
            # Read without an index: the catalogue's positions were collected in
            # one pass, an arbitrary gene was not and cannot be. A VCF inside a
            # container is read the same way, and for the same reason.
            item["open"] = False
            item["why"] = "needs_index"
        elif path in ("clinvar", "acmg"):
            from . import secondary_findings
            scan = "clinvar_hits.tsv" if path == "clinvar" else secondary_findings.table_name()
            if narrow:
                item["open"] = False
                item["why"] = "input_too_narrow"
            elif not _scan_present(scan):
                # Not a refusal about the input: the input is fine and the table
                # this path reads has not been made yet. Saying «too narrow» here,
                # or saying nothing, both send the reader to the wrong problem.
                item["open"] = False
                item["why"] = "scan_not_run"
        elif path == "pgs" and (narrow or profile in _g.NARROW_FOR_SCORES):
            item["open"] = False
            item["why"] = "input_too_narrow"
        out.append(item)
    return out


@core.memo_in_reading
def available() -> Dict[str, Any]:
    """Status of the genomic database, for the UI and the skill."""
    vp = vcf_path()
    # Whose file it is, asked before why it cannot be read: a genome belonging to
    # another person is not an unreadable one, and answering «no genome found»
    # at it would send the reader to look for a file they are holding.
    foreign_person = not_ours()
    # A pin that cannot be honoured stops the layer instead of quietly moving to
    # another reader: somebody who names a reader is measuring, and a measurement
    # taken through the wrong instrument is worse than one not taken.
    engine_bad = engine_problem()
    # The file is asked whether it can be read BEFORE anything is declared about
    # it. This order is the whole of task 64's third item: the check existed and
    # was skipped exactly when a reader was installed, which is almost always.
    near = (file_unreadable(vp) if vp is not None else
            (None if foreign_person else unusable_nearby()))
    if near is not None:
        vp = None
    engine = None
    if engine_bad is not None:
        vp = None
    if vp is not None and _index_usable(vp):
        engine = ("bcftools" if _have_bcftools() else
                  "pysam" if _have_pysam() else "tabixlite")
    elif vp is not None and engine_pin() in (None, "linear"):
        # No index, and nothing installed that could build one. The file is still
        # a file: it is read once from beginning to end and what was asked for is
        # kept. Slower, and an answer — where the alternative was «the genome is
        # not readable» said over a perfectly good VCF.
        from . import linear as _lin
        if _lin.usable(str(vp)):
            # The pass is made HERE, before anything is declared. It would have
            # been made a few lines down anyway, by the class measurement; making
            # it first means a pass that dies half-way is met by this status —
            # and not one question later, under a line that already said
            # «ready». `file_unreadable` names the failure once it is memoised.
            if _lin.snapshot(str(vp)).get("failed"):
                near = file_unreadable(vp)
                vp = None
            else:
                engine = "linear"
    # Task 63: several files, or several samples inside one file, is a question
    # for the person and not a coin toss. Both are carried as one shape so that
    # every consumer — CLI, web, plugin, model — meets the same field.
    _pinned = bool(core.patient_source_env("SCHOLION_GENOME_VCF")) or chosen_vcf() is not None
    candidates = vcf_candidates() if not _pinned else []
    samples = samples_of(str(vp)) if vp is not None else []
    chosen_i = sample_index(str(vp)) if vp is not None else None
    ambiguous = None
    named = core.patient_source_env("SCHOLION_GENOME_SAMPLE")
    if vp is not None and named and named not in samples:
        # An explicit choice that the file does not contain is not an ambiguity —
        # it is a typo, and answering «no genome» at it would send the person to
        # look for a file they are already holding.
        ambiguous = {"reason": "sample_not_found", "choices": list(samples),
                     "fix": f"scholion genome-status --sample {shlex.quote(samples[0])}"
                            if samples else ""}
    elif chosen_vcf_missing():
        # A choice that no longer names a file is not «no choice»: the person
        # made one, and the file moved. Saying which one is what lets them put it
        # back or pick again, and it is the difference between a question and a
        # repetition of the same question.
        ambiguous = {"reason": "chosen_missing",
                     "choices": [str(p) for p in vcf_candidates()],
                     "chosen": chosen_vcf_missing(), "fix": ""}
    elif len(candidates) > 1:
        ambiguous = {"reason": "several_files", "managed_patient": core.managed_patient_sources(),
                     "choices": [str(p) for p in candidates],
                     "fix": f"scholion genome-status --vcf {shlex.quote(str(candidates[0]))}"}
    elif vp is not None and len(samples) > 1 and chosen_i is None:
        ambiguous = {"reason": "several_samples", "choices": list(samples),
                     "fix": f"scholion genome-status --sample {shlex.quote(samples[0])}"}
    foreign = foreign_inputs()
    # The build decides whether the genomic layer may answer at all. Our catalogue
    # is in one assembly; a file called against another puts every locus half a
    # million bases off — APOE rs429358 sits at 19:44,908,684 in GRCh38 and at
    # 19:45,411,941 in GRCh37. The query then lands in a different gene, and the
    # answer comes back either empty (a real finding lost) or full (somebody
    # else's variant reported as APOE). Both are silent. So: refuse, and do not
    # lift coordinates over on the fly — that would add a source of error to the
    # layer that exists to remove them.
    # An array is a DIFFERENT CLASS of input, not a weaker VCF. It is reported
    # beside the sequenced path rather than folded into it, so that no consumer
    # can read `ready` and quietly believe it has a genome: `input_class` is the
    # field that says what actually answered, and `limits` prints its ceiling.
    from . import array_genome as _arr
    arr = _arr.summary()
    # A third class of input, and it earns its own name for the same reason the
    # array does (task 89): a VCF that arrived in a container and a table of
    # chosen positions are both readable, and neither is a seekable genome. The
    # scan is only started when nothing better is present, because it is one pass
    # over the whole file.
    tab = {"available": False}
    if vp is None and not arr.get("available"):
        try:
            from . import tabular_genome as _tab
            tab = _tab.summary()
        except Exception:
            tab = {"available": False}
    asm_ev = assembly_evidence(str(vp)) if vp is not None else {}
    asm = asm_ev.get("assembly")
    want = catalogue_assembly()
    # A file in a build the catalogue carries coordinates for is NOT a mismatch.
    # It used to be: `loci.json` existed only in GRCh38, so seven of the eight
    # real genomes in the PGP corpus were turned away — correctly, given what the
    # catalogue then knew, and uselessly, given what the files were.
    served = catalogue_assemblies()
    asm_mismatch = bool(asm and asm not in served)
    sequenced_ready = (vp is not None and engine is not None and not asm_mismatch
                       and ambiguous is None and chosen_i is not None)
    ready = (sequenced_ready or bool(arr.get("available")) or bool(tab.get("available")))
    # Which questions this input opens, decided from the same `ready` the rest of
    # the status uses. Computed here rather than inside the literal below so that
    # the two cannot drift into disagreeing about the same file.
    # The frame belongs to whichever input ANSWERED, not to the sequenced path
    # alone: an array is `ready` and was handed `sequenced_ready=False`, so its
    # six paths all read «no genome» under a status that had just said the chip
    # was connected. The array's own class is in `NARROW_INPUTS` and shuts what
    # a chip cannot carry; the catalogue and pharmacogenetics stay open.
    if sequenced_ready:
        frame = ((_callset_of(vp) or {}).get("class"), True, engine)
    elif arr.get("available"):
        frame = ("array", True, None)
    elif tab.get("available"):
        frame = (tab.get("class"), True,
                 "container" if tab.get("kind") == "container_vcf" else None)
    else:
        frame = (None, False, None)
    paths = answerable_paths(*frame)
    from . import cram, population_preparation, sites
    alignment_req = sites.requirements()
    alignment_path = alignment_req.get("bam")
    alignment = Path(alignment_path) if alignment_path else None
    alignment_kind = alignment.suffix[1:].lower() if alignment else None
    alignment_reason = sites.refusal(alignment_req)
    return {
        "unusable": near,
        # Which reader answered, and whether it was chosen or merely available.
        # Two runs of the reference test that name different readers are not
        # comparable, and until this field existed nothing said which was which.
        "engine_pinned": engine_pin(),
        "engine_problem": engine_bad,
        # Not a fault of the file and not an ambiguity: the file is readable and
        # is somebody else's. It travels as its own field so that no consumer can
        # fold it into «no genome» — which is the sentence that would let the two
        # people quietly become one case.
        "not_ours": foreign_person,
        # Which file, whose sample, and what else was lying beside it. Silence on
        # any of the three is what let «the first one alphabetically» pass for an
        # answer about a person.
        "population": population_preparation.state(),
        "vcf_count": len(candidates),
        # What the search set aside, and why. A file that drops out of a list in
        # silence is the same defect one level down: the reason is what tells a
        # person whether the rule was right about THEIR file.
        "excluded": vcf_excluded(),
        "vcf_choices": [str(p) for p in candidates] if len(candidates) > 1 else [],
        "samples": samples,
        "sample": samples[chosen_i] if (chosen_i is not None and chosen_i < len(samples)) else None,
        "ambiguous": ambiguous,
        "foreign": foreign,
        "assembly": asm,
        # HOW the build was established, not only what it is. A build taken from
        # a provider's signature or from a `##reference=` path is a weaker claim
        # than one measured off a contig length, and the difference belongs where
        # the answer is, not in a release note.
        "assembly_how": asm_ev.get("how"),
        "assembly_provider": asm_ev.get("provider"),
        "assembly_why": asm_ev.get("why"),
        "assembly_detail": asm_ev.get("detail"),
        "assembly_weak": asm_ev.get("how") in ASSEMBLY_WEAK,
        "assembly_expected": want,
        # Which coordinate set will actually be used to read this file, and how
        # much of the catalogue is reachable that way. A build the catalogue only
        # half covers is a different promise from one it covers whole, and the
        # difference belongs in the answer rather than in a release note.
        "assembly_served": served,
        "coordinates": asm if (asm in served) else None,
        "catalogue_by_assembly": catalogue_coverage_by_assembly(),
        "assembly_mismatch": asm_mismatch,
        "assembly_unknown": vp is not None and asm is None,
        "vcf_present": vp is not None,
        "vcf": str(vp) if vp else None,
        "engine": engine,
        # The frame, carried with the status rather than assembled by the reader
        # out of three commands: which questions this input opens and which it
        # shuts. See `answerable_paths`.
        "paths": paths,
        "alignment": {
            "kind": alignment_kind,
            "indexed": any(p.is_file() for p in cram.indexes(alignment)) if alignment else False,
            "reference_connected": bool(alignment_req.get("reference")),
            "cram_decoder_available": bool(cram.available()) if alignment_kind == "cram" else None,
            "genotyping_ready": alignment_reason is None,
            "genotyping_refusal": alignment_reason,
        },
        "array": arr if arr.get("available") else None,
        # A file that IS an array and could not be read is a third state, and it
        # has to be visible: `array: null` alone reads as «no array here».
        "array_unreadable": (arr.get("reason") == "array_unreadable"),
        "tabular": tab if tab.get("available") else None,
        # What is ACTUALLY in this file — measured, not assumed. `input_class`
        # stays two-valued for everything already reading it; `input_profile` is
        # the measured class, and that is the one deciding what may be promised.
        "callset": (_callset_of(vp) if (vp is not None and engine is not None
                                        and not asm_mismatch and ambiguous is None
                                        and chosen_i is not None) else None),
        "input_profile": ((_callset_of(vp) or {}).get("class")
                          if (vp is not None and engine is not None and not asm_mismatch
                              and ambiguous is None and chosen_i is not None)
                          else ("array" if arr.get("available")
                                else (tab.get("class") if tab.get("available") else None))),
        "input_class": ("sequenced" if (vp is not None and engine is not None
                                        and not asm_mismatch and ambiguous is None
                                        and chosen_i is not None)
                        else ("array" if arr.get("available")
                              else ("tabular" if tab.get("available") else None))),
        "ready": ready,
        # One machine-readable word for «why not», so that the locus command and
        # the status command cannot tell a person two different stories about the
        # same folder — which is what task 64's second item was.
        "reason": (None if ready else
                   ((ambiguous or {}).get("reason") if ambiguous else
                    None) or (
                    (engine_bad or {}).get("reason") if engine_bad else
                    None) or (
                    # The conflict names its own reason: a SUBJECT.json that
                    # could not be read is not one that says «another person».
                    (foreign_person.get("reason") or "another_person") if foreign_person else
                    "unreadable_file" if near else
                    "assembly_unsupported" if asm_mismatch else
                    "no_engine" if (vp is not None and engine is None) else
                    "sample_not_chosen" if (vp is not None and chosen_i is None) else
                    "foreign_input" if foreign else
                    "no_file")),
    }


#: Every value `available()["reason"]` can take. An explicit enumeration rather
#: than a set of literals scattered through one conditional, because
#: `tests/test_no_refusal_prints_a_key.py` has to be able to walk it: a reason
#: added without a sentence is what printed ⟦genome.refused_head.not_on_chip⟧ at
#: half the array owners in the reference corpus.
REFUSAL_REASONS = (
    "unreadable_file", "assembly_unsupported", "no_engine", "sample_not_chosen",
    "foreign_input", "no_file", "several_files", "several_samples",
    "sample_not_found", "another_person", "engine_unknown", "engine_missing",
    "subject_unreadable",
)


def _callset_of(vp) -> Optional[Dict[str, Any]]:
    """Measured contents of the chosen VCF; never raises into a status command.

    A measurement that failed is `unmeasured`, never None. None carried no class,
    no class is not in `NARROW_INPUTS`, and so a crash here opened ClinVar, the
    ACMG list and polygenic scores and printed the whole-genome sentence over a
    file nobody had measured. `unmeasured` closes them and says why.
    """
    from . import callset
    try:
        return callset.measure(str(vp))
    except Exception as exc:                                         # noqa: BLE001
        out = callset.unmeasured()
        out["failed"] = f"{type(exc).__name__}: {exc}"[:200]
        return out


def _pysam_importable() -> bool:
    try:
        import pysam  # noqa: F401
        return True
    except Exception:  # quiet: pysam unusable; the next reader answers, or a pin names the engine missing
        return False


def _have_pysam() -> bool:
    pin = engine_pin()
    if pin is not None and pin != "pysam":
        return False
    return _pysam_importable()


@_per_vcf
@lru_cache(maxsize=8)
def _chr_prefix(vcf: str, _stamp: Optional[tuple] = None) -> str:
    """Determine whether the VCF contigs carry the 'chr' prefix."""
    if _have_bcftools():
        try:
            out = subprocess.run(["bcftools", "view", "-h", vcf], capture_output=True, text=True, timeout=30).stdout
            return "chr" if "##contig=<ID=chr" in out else ""
        except Exception:  # quiet: falls through to the next probe of the same header; contig_name checks
            pass
    if _have_pysam():
        try:
            import pysam
            with pysam.VariantFile(vcf) as vf:
                ctgs = list(vf.header.contigs)
            if ctgs:
                return "chr" if any(str(c).startswith("chr") for c in ctgs) else ""
        except Exception:  # quiet: falls through to the next probe of the same header; contig_name checks
            pass
    try:
        from . import tabixlite
        ctgs = tabixlite.contigs(vcf)
        if ctgs:
            return "chr" if any(c.startswith("chr") for c in ctgs) else ""
    except Exception:  # quiet: falls through to reading the header itself; contig_name checks
        pass
    # The header itself, read straight out of the gzip stream. It needs no index
    # and no library, so it answers where the two above cannot — which is exactly
    # the case that used to fall through to the guess below.
    head = _header_text(vcf) or ""
    if "##contig=" in head:
        return "chr" if "##contig=<ID=chr" in head else ""
    # Last resort. It used to be «chr», unconditionally and silently: on a file
    # whose contigs are `1`, `19`, `X` that turns every query into a lookup of a
    # contig that does not exist, every lookup returns nothing, and nothing is
    # read as «reference». An unprefixed name is what the VCF specification
    # writes by default, so that is the safer of the two guesses — but the real
    # answer is that we could not read the header, and a query that finds no such
    # contig must not come back as a reference call.
    return ""


#: Rows bcftools returned for one region of one file, keyed by the file's and its
#: index's identity. One process per position was spent on every read, and the
#: radar page asks the same positions once for the list of systems and again for
#: each card — 637 processes for one page (14.09.2026). A failed run is never
#: remembered, and a changed file or index gets a new key.
_REGION_CACHE: Dict[Tuple[Any, ...], Tuple[Tuple[str, ...], ...]] = {}


def _region_key(vcf: str, region: str) -> Optional[Tuple[Any, ...]]:
    stamp = _vcf_stamp(vcf)
    # Cached rows are in sample-column order. Never reuse them under a new header.
    return (vcf, stamp, tuple(samples_of(vcf)), region) if stamp is not None else None


def _file_contigs(vcf: str) -> Optional[Tuple[frozenset, bool]]:
    """(contig names, declared) for this file, or None when they cannot be read.

    The header's `##contig` lines come first: they declare the reference the file
    was called against, including a contig that holds no row — and that one is a
    legitimate «no variants here». The index lists only the contigs that hold
    rows, so it is used for the SPELLING when the header declares nothing, never
    to refuse. None is «unknown», never «empty».
    """
    key = _region_key(vcf, "contigs")
    if key is None:
        return None
    if key in _CONTIGS_CACHE:
        return _CONTIGS_CACHE[key]
    head = _header_text(vcf) or ""
    names = re.findall(r"^##contig=<ID=([^,>]+)", head, re.MULTILINE)
    declared = bool(names)
    if not names:
        try:
            from . import tabixlite
            names = list(tabixlite.contigs(vcf) or [])
        except Exception:                                            # noqa: BLE001
            names = []
    out = (frozenset(names), declared) if names else None
    _CONTIGS_CACHE[key] = out
    return out


_CONTIGS_CACHE: Dict[Tuple[Any, ...], Optional[Tuple[frozenset, bool]]] = {}

#: The mitochondrion has two names in common use, and the «chr» prefix rule
#: alone turns `MT` into `chrMT`, a contig no file carries.
_CONTIG_ALIASES = {"MT": ("MT", "M"), "M": ("M", "MT")}


def contig_name(vcf: str, chrom: str) -> Optional[str]:
    """The name this file uses for `chrom`, or None when the file has no such contig.

    A query for a contig the file does not hold returns no rows, and no rows at a
    position is read as «the reference» — so a file without chrY, or one that
    names the mitochondrion `chrM` where the catalogue says `MT`, reported the
    reference at every locus there. When the file's contigs cannot be listed the
    old spelling is returned and nothing is claimed either way.
    """
    bare = str(chrom)
    if bare.startswith("chr"):
        bare = bare[3:]
    pref = _chr_prefix(vcf)
    cands = []
    for b in _CONTIG_ALIASES.get(bare.upper(), (bare,)):
        for n in (f"{pref}{b}", b, f"chr{b}"):
            if n not in cands:
                cands.append(n)
    known = _file_contigs(vcf)
    if known is None:
        return cands[0]
    have, declared = known
    hit = next((n for n in cands if n in have), None)
    if hit is None and not declared:
        return cands[0]            # an index lists rows, not the reference: no refusal
    return hit


@core.memo_in_reading
def _prefetch_catalogue_rows() -> None:
    """Warm the existing row cache with bounded SNP-only indexed reads.

    A complex/overlapping record, malformed output, failed process or changing
    file leaves that batch uncached. Ordinary readers then make the same
    individual query and apply every existing genotype/quality check.
    """
    if engine_pin() == "linear" or not _have_bcftools():
        return
    main = vcf_path()
    if not main:
        return
    loci = (core.loci().get("loci") or {}).values()
    for vcf in dict.fromkeys([str(main), *_sites_vcfs()]):
        if not _index_usable(vcf):
            continue
        assembly = assembly_of(vcf)
        if assembly not in ("GRCh37", "GRCh38"):
            continue
        wanted = {}
        for loc in loci:
            if not isinstance(loc, dict) or not loc.get("chrom"):
                continue
            try:
                pos = locus_position(loc, assembly)
            except (TypeError, ValueError):
                continue  # quiet: an invalid coordinate is left to the ordinary locus reader
            if not pos or pos < 1 or _indel_event(loc):
                continue
            chrom = contig_name(vcf, str(loc.get("chrom") or ""))
            if not chrom:
                continue
            region = f"{chrom}:{pos}-{pos}"
            key = _region_key(vcf, region)
            if key is not None and key not in _REGION_CACHE:
                wanted[(chrom, pos)] = (region, key)
        positions = list(wanted)
        for offset in range(0, len(positions), 128):
            batch = {point: wanted[point] for point in positions[offset:offset + 128]}
            try:
                result = subprocess.run(["bcftools", "view", "-H", "-r",
                    ",".join(region for region, key in batch.values()), vcf],
                    capture_output=True, text=True, timeout=60)
            except (OSError, subprocess.SubprocessError):
                continue  # quiet: prefetch supplies no answer; the ordinary reader owns errors
            if result.returncode != 0:
                continue
            rows: Dict[tuple, list] = {point: [] for point in batch}
            valid = True
            for line in result.stdout.splitlines():
                if not line.strip():
                    continue
                fields = line.split("\t")
                # bcftools regions include overlapping records. Only unit-length
                # records can be assigned by POS without reconstructing HTS spans.
                if (len(fields) < 8 or not fields[1].isdigit()
                        or len(fields[3]) != 1 or fields[3] not in "ACGTN"
                        or any(len(a) != 1 or a not in "ACGTN.*" for a in fields[4].split(","))
                        or any(part.split("=", 1)[0] == "END" for part in fields[7].split(";"))):
                    valid = False
                    break
                point = (fields[0], int(fields[1]))
                if point not in rows:
                    valid = False
                    break
                rows[point].append(tuple(fields))
            if not valid or any(_region_key(vcf, region) != key for region, key in batch.values()):
                continue
            if len(_REGION_CACHE) > 20000:
                _REGION_CACHE.clear()
            for point, (region, key) in batch.items():
                _REGION_CACHE[key] = tuple(rows[point])


def _query_region(vcf: str, chrom: str, pos: int) -> List[List[str]]:
    """VCF rows at the position (bcftools). Empty = the site is not variant (reference).

    Raises `linear.Unreadable` when no reader could answer: a failed read is
    never returned as `[]`, because `[]` is read as the reference.
    """
    from . import linear as _lin
    name = contig_name(vcf, chrom) or (f"{_chr_prefix(vcf)}{chrom}"
                                       if not str(chrom).startswith("chr") else str(chrom))
    # No index, or a pin naming the reader that does not use one: the answer comes
    # out of the single pass. Asked first, because the seeking readers below would
    # each return an empty list here and an empty list is read as «reference».
    if engine_pin() == "linear" or not _index_usable(vcf):
        # `rows_at` raises `linear.Unreadable` for a file the pass could not
        # read to the end, and that exception is not caught here on purpose: the
        # seeking readers below would answer `[]` for a file with no index, and
        # `[]` at a position is «reference». A truncated file used to fall
        # through to exactly that.
        return _lin.rows_at(vcf, chrom, pos)
    if _have_bcftools():
        region = f"{name}:{pos}-{pos}"
        key = _region_key(vcf, region)
        if key is not None and key in _REGION_CACHE:
            return [list(row) for row in _REGION_CACHE[key]]
        # A reader that failed has said nothing about the person, so it raises
        # rather than answering `[]` — the empty list is «no row here — the
        # reference». Both ways bcftools can fail used to come out as exactly
        # that: an exception (a timeout on a large file included), and a
        # non-zero exit with an empty stdout («Could not load the index»),
        # which parsed into no rows. Found by an external review, 25.09.2026.
        try:
            r = subprocess.run(["bcftools", "view", "-H", "-r", region, vcf],
                               capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError) as exc:
            raise _lin.Unreadable("reader_failed", f"bcftools: {type(exc).__name__}: {exc}") from exc
        if r.returncode != 0:
            raise _lin.Unreadable("reader_failed",
                                  f"bcftools exit {r.returncode}: {str(r.stderr or '').strip()[:300]}")
        rows = [ln.split("\t") for ln in r.stdout.splitlines() if ln.strip()]
        if key is not None:
            if len(_REGION_CACHE) > 20000:
                _REGION_CACHE.clear()
            _REGION_CACHE[key] = tuple(tuple(row) for row in rows)
        return rows
    # pysam before tabixlite: it was already being REPORTED as the reader while
    # never being used to read anything, and it is the only one of the three that
    # can seek a `.csi` without an external binary.
    rows = _query_pysam(vcf, name, int(pos), int(pos))
    if rows is not None:
        return rows
    # without either — our own reader of the tabix index (see tabixlite.py).
    # A failure here is a failed read, not an empty position: see the bcftools
    # branch above for why it raises instead of answering `[]`.
    from . import tabixlite
    try:
        return tabixlite.query(vcf, name, int(pos))
    except Exception as exc:
        raise _lin.Unreadable("reader_failed", f"tabix reader: {type(exc).__name__}: {exc}") from exc


@contextmanager
def _session_readers():
    """Keep handles thread-local. Never keep a genotype or an iterator here."""
    readers: dict = {}
    try:
        yield readers
    finally:
        with ExitStack() as cleanup:
            for stack, _ in readers.values():
                cleanup.callback(stack.close)


def _query_pysam(vcf: str, name: str, start: int, end: int) -> Optional[List[List[str]]]:
    """Rows through pysam, or None when pysam is not the one to ask.

    None and [] are different answers and are kept apart on purpose: [] means the
    site is not variant, None means this reader did not run and the next one
    should. Collapsing them is how «no reader» became «reference».
    """
    if not _have_pysam():
        return None
    def fetch(reader):
        return [str(rec).rstrip("\n").split("\t")
                for rec in reader.fetch(name, max(start - 1, 0), end)]

    readers = core.reading_resource(_session_readers)
    stamp = _vcf_stamp(vcf) if readers is not None else None
    key = (vcf, stamp)
    try:
        import pysam
        if readers is None or stamp is None or (key not in readers and len(readers) >= 16):
            with pysam.VariantFile(vcf) as vf:
                rows = fetch(vf)
        else:
            if key not in readers:
                stack = ExitStack()
                readers[key] = stack, stack.enter_context(pysam.VariantFile(vcf))
            rows = fetch(readers[key][1])
    except Exception:  # quiet: None hands the query on; tabixlite raises, never [], if it cannot read either
        if readers is not None and key in readers:
            readers.pop(key)[0].close()
        return None
    if stamp is not None and _vcf_stamp(vcf) != stamp:
        from .linear import Unreadable
        raise Unreadable("reader_failed", "VCF or index changed during a read")
    return rows


def genotype_from_vcf(rsid: str) -> Optional[Dict[str, Any]]:
    """The patient's genotype by rsID out of the personal VCF.

    Returns {'genotype': 'GA', 'confidence': 'called'|'assumed_ref', 'source': 'vcf', ...}
    or None when there is no database, engine or locus. An absent row in a
    variants-only VCF does not distinguish reference from an unread position.
    """
    loc = resolve_rsid(rsid, allow_network=False) or locus(rsid)
    if not loc:
        return None
    return _gt_at(loc)


# VCFs called WITHOUT -v: they also hold reference sites (0/0) together with depth.
# Needed to tell «reference, read N times» from «the position is absent from the file».
_SITES_FILES = ("loci_sites.vcf.gz", "scoring_sites.vcf.gz",
                "scoring_sites_ext.vcf.gz", "longevity_sites.vcf.gz")
_MIN_DEPTH = 10          # below this the call is unreliable, we mark it explicitly

#: Quality-control heuristics, NOT clinical thresholds — the difference matters
#: and is why they are permissive. What they produce is «have this confirmed by
#: another method», never «this is wrong»: a call outside these bounds is usually
#: still right, and a call inside them can still be wrong. They exist because the
#: opposite of a flag here is not silence but false confidence — a ClinVar finding
#: read off a heterozygote whose reads split 15/85 is presented today in exactly
#: the same words as one that split 50/50.
_MIN_QUAL = 20.0         # Phred: about one call in a hundred wrong by the caller's own estimate
#: A true heterozygote splits its reads near half. Far from half means one of:
#: a mosaic, a duplicated region mapping onto this one, contamination, or an
#: artefact. The band is wide on purpose — only the indefensible is named.
_HET_BAND = (0.20, 0.80)
#: A homozygous-alternate call whose reads still carry a fifth of the reference
#: is not what the genotype says it is.
_HOM_ALT_FLOOR = 0.80


def confirmation_reasons(call, *, qual=None, af=None, idx=(), depth=None):
    """Everything about this call that would be worth confirming, in one list.

    Gathered rather than left as four separate flags a reader has to know to look
    for, and every entry names the measurement that raised it: «needs
    confirmation» without a reason is unanswerable, and a reader who cannot
    answer it ignores it.

    The order is the order a person would want to hear them in — what the reads
    looked like first, then what the caller said about them, then what the file
    said about the row.
    """
    why = []
    if af is not None:
        het = len({str(i) for i in idx}) > 1
        first = str(idx[0]) if idx else "0"
        if het and not (_HET_BAND[0] <= af <= _HET_BAND[1]):
            why.append({"what": "allele_fraction_off_half", "value": af})
        elif not het and first.isdigit() and int(first) > 0 and af < _HOM_ALT_FLOOR:
            why.append({"what": "allele_fraction_low_for_homozygote", "value": af})
    if qual is not None and qual < _MIN_QUAL:
        why.append({"what": "low_qual", "value": qual})
    if call.get("low_depth"):
        why.append({"what": "low_depth", "value": depth})
    if call.get("filtered"):
        why.append({"what": "filtered", "value": call["filtered"]})
    if call.get("imputed"):
        why.append({"what": "imputed", "value": True})
    return why


def _allele_fraction(fmt, sample, idx):
    """The share of reads supporting the alternate allele, from AD — or ``None``.

    AD is «allelic depths», one number per allele of the row. It is the only field
    that can say whether the reads actually looked like the genotype that was
    written down, and this project did not read it at all: depth said HOW MANY
    reads there were, never how they were divided.
    """
    if "AD" not in fmt:
        return None
    try:
        parts = [int(x) for x in sample[fmt.index("AD")].split(",") if x not in (".", "")]
    except (ValueError, IndexError):
        return None
    total = sum(parts)
    if total <= 0 or len(parts) < 2:
        return None
    alt = sum(parts[i] for i in {int(i) for i in idx} if 0 < i < len(parts))
    return round(alt / total, 3)


@core.memo_in_reading
def sites_directory(vcf: Path) -> Path:
    """Keep generated sidecars separate when external patient files share a directory."""
    if not core.managed_patient_sources():
        return vcf.parent
    from .variant_readings import digest
    private = core.repo_dir() / "genome" / "sites" / digest(str(vcf.resolve()))
    if private.is_dir() or not core.patient_source_allowed("genome_vcf", vcf.parent):
        return private
    return vcf.parent


def matching_site_sample(main: Path, sidecar: Path) -> bool:
    if not core.managed_patient_sources():
        return True
    primary, secondary = str(main), str(sidecar)
    first, second = sample_index(primary), sample_index(secondary)
    return (first is not None and second is not None
            and samples_of(primary)[first] == samples_of(secondary)[second]
            and core.patient_source_allowed("genome_vcf", sidecar))


def _sites_vcfs() -> List[str]:
    vp = vcf_path()
    if not vp:
        return []
    out = []
    directory = sites_directory(vp)
    for name in _SITES_FILES:
        p = directory / name
        if p.exists() and (_have_bcftools() or Path(str(p) + ".tbi").exists()):
            if matching_site_sample(vp, p):
                out.append(str(p))
    return out


def _ref_evidence(loc: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Confirmation of the reference from a sites VCF: a genuine 0/0 with depth.

    A missing row in the main (-mv) VCF means «reference OR no coverage» — these are
    different things and must not be conflated. Here the position is looked up in files
    called without -v; when 0/0 is there, the reference is confirmed and the depth is known.
    """
    from .sites import saved_reference

    retained = saved_reference(loc)
    observations = [retained] if retained else []
    for vcf in _sites_vcfs():
        # Each sites file answers in its OWN build, exactly as the main VCF does.
        site_loc = locus_alleles(loc, assembly_of(vcf))
        pos = locus_position(site_loc, assembly_of(vcf))
        if pos is None:
            continue
        try:
            rows = _query_region(vcf, loc["chrom"], pos)
        except Exception:  # quiet: an unread sites file only withholds confirmed_ref; the answer stays assumed_ref
            continue
        for f in rows:
            if len(f) < 10 or str(f[1]) != str(pos):
                continue
            chosen_sample = sample_index(vcf)
            if chosen_sample is None or f[6] not in ("PASS", ".") or f[3] != site_loc.get("ref"):
                continue
            col = 9 + chosen_sample
            if len(f) <= col:
                continue
            fmt, sample = f[8].split(":"), f[col].split(":")
            gt_pos = fmt.index("GT") if "GT" in fmt else None
            gt_raw = sample[gt_pos] if gt_pos is not None and gt_pos < len(sample) else ""
            idx = gt_raw.replace("|", "/").split("/")
            if len(idx) not in (1, 2) or any(not i.isdigit() for i in idx):
                continue
            alleles = [f[3]] + f[4].split(",")
            if any(int(i) >= len(alleles) or alleles[int(i)] not in ("A", "C", "G", "T") for i in idx):
                continue
            genotype = "".join(alleles[int(i)] for i in idx)
            dp = None
            if "DP" in fmt:
                try:
                    dp = int(sample[fmt.index("DP")])
                except Exception:
                    dp = None
            from .variant_readings import sample_quality
            call_fields = dict(zip(fmt, sample))
            call_quality = sample_quality(call_fields)
            likelihood_gap = None
            if all(i == "0" for i in idx) and call_quality.get("genotype_quality") is None:
                likelihoods = call_fields.get("PL", "").split(",")
                if len(likelihoods) >= 3 and all(value.isdigit() for value in likelihoods):
                    likelihood_gap = min(map(int, likelihoods[1:])) - int(likelihoods[0])
            observations.append({"depth": dp, "evidence_file": Path(vcf).name,
                                 "genotype_quality": call_quality.get("genotype_quality"),
                                 "likelihood_gap_phred": likelihood_gap,
                                 "genotype": genotype, "assembly": assembly_of(vcf),
                                 "read_pos": pos, "raw_genotype": gt_raw,
                                 "phased": "|" in gt_raw,
                                 "variant_identity": {"assembly": assembly_of(vcf),
                                     "chrom": str(loc["chrom"]), "pos": pos,
                                     "ref": f[3], "alt": f[4]},
                                 "reference_call": all(i == "0" for i in idx)})
    references = [r for r in observations if r["reference_call"]]
    if not references:
        return None
    from .variant_readings import same_genotype
    first = references[0]
    if any(not same_genotype(first["genotype"], r["genotype"]) for r in observations):
        return {"genotype": None, "confidence": "conflicting_calls", "source": "vcf",
                "interpretation_applicable": False,
                "conflict": {"kind": "sites_disagreement", "resolved_to": None},
                "observations": observations, "note": _t("genome.source_conflict")}
    selected = retained or max(references, key=lambda r: r["depth"] if r["depth"] is not None else -1)
    return {**selected, "observations": observations}


#: Alternative alleles that are not a variant at all: a gVCF reference block, an
#: empty field. The spanning deletion `*` is NOT one of them. It says that on one
#: chromosome this base is inside a deletion that begins upstream — a row `C→*`
#: left behind when `bcftools norm -m-` split `C→T,*` and the `C→T` half was
#: filtered away read as a reference block, and a person with a deletion across
#: the locus was printed homozygous reference.
_NON_VARIANT_ALT = {"", ".", "<NON_REF>", "<*>"}


def _trim_right(vref: str, valt: str) -> tuple:
    """A row's REF/ALT reduced to the change itself, WITHOUT moving the position.

    Only the shared suffix is trimmed. A full normaliser trims the shared prefix
    too, and that shifts the coordinate — which is exactly what must not happen
    here, where the coordinate is the one thing we are sure of.
    """
    r, a = (vref or "").upper(), (valt or "").upper()
    if not r or not a or a[:1] in ("<", "*", "."):
        return r, a
    while len(r) > 1 and len(a) > 1 and r[-1] == a[-1]:
        r, a = r[:-1], a[:-1]
    return r, a


def _row_alleles(vref: str, valts: List[str]) -> List[str]:
    """The row's alleles with the suffix all of them share removed.

    A caller may write the same substitution as `CA→TA`; read literally, the
    heterozygote then prints as `CATA`, which is not a genotype anybody can act
    on. Only the shared suffix goes — the position is not moved.
    """
    seq = [(vref or "").upper()] + [(a or "").upper() for a in valts]
    if any((not x) or x[:1] in ("<", "*", ".") for x in seq):
        return seq
    while all(len(x) > 1 for x in seq) and len({x[-1] for x in seq}) == 1:
        seq = [x[:-1] for x in seq]
    return seq


def _catalogue_alleles(loc: Dict[str, Any]) -> tuple:
    """The locus's own reference base and the set of alternatives it is written with.

    A catalogue entry carries one letter each; an entry resolved over the network
    carries the alternatives joined with «/», and reading that as a single allele
    is how a real alternative stops matching itself.
    """
    ref = ((loc.get("ref") or "").upper()) or None
    raw = (loc.get("alt") or "").upper()
    alts = {x for x in re.split(r"[/,|]", raw) if x and x not in _NON_VARIANT_ALT}
    return ref, alts


#: The HGVS forms this reader can name an EVENT from, and nothing more. The
#: string is read for its kind — substitution, deletion, duplication, insertion,
#: deletion-insertion — never for alleles: `g.89328754del` names the base that
#: is gone, not the base a VCF anchors the row on, and the letters a clinic's
#: form prints beside it are somebody's genotype on an unstated strand, at
#: times at protein level. A `p.` form does not match at all: a protein change
#: is not a coordinate. An accession in front (`NC_000009.12:`) is tolerated
#: and dropped; so is `chr9:`.
_HGVS_EVENT = re.compile(
    r"^\s*(?:[A-Za-z][\w.]*:)?\s*(?:[gcmn]\.)?"
    r"(?P<start>\d+)(?:_(?P<end>\d+))?"
    r"(?P<kind>delins|del|dup|ins|[ACGTNacgtn]>[ACGTNacgtn])"
    r"(?P<seq>[ACGTNacgtn]*)\s*$")

#: The event names the refusal can carry. The value is the i18n suffix, and
#: the JSON field holds the same word so that the two never drift apart.
_EVENT_OF = {"del": "deletion", "dup": "duplication", "ins": "insertion",
             "delins": "delins"}


def _hgvs_event(hgvs: Optional[str]) -> Optional[str]:
    """What kind of change an HGVS string describes — or None when it does not say.

    Returns `substitution`, `deletion`, `duplication`, `insertion` or `delins`.
    None is «this string names no genomic event this reader can classify», and
    it is NOT read as «therefore a substitution»: an unparsed form decides
    nothing, and the alleles on the locus decide instead.
    """
    m = _HGVS_EVENT.match(hgvs or "")
    if not m:
        return None
    kind = m.group("kind")
    if ">" in kind:
        return "substitution"
    return _EVENT_OF[kind.lower()]


def _indel_event(loc: Dict[str, Any]) -> Optional[str]:
    """The name of the event at this locus when it is NOT a single-base
    substitution — or None when it is one, or when nothing says otherwise.

    Task 172. Two positions of a clinician's panel — a deletion and a
    duplication, both frameshifts in SECISBP2 — were read «by address» through
    a locus that carried the HGVS and an empty allele pair, and came back with
    an EMPTY genotype string labelled `assumed_ref`. The row for a deletion at
    `g.N del` stands at N-1 in a VCF, anchored on the base before it, as a pair
    of alleles of different length; a reader that fetches N and compares single
    bases finds nothing there and calls the nothing «reference».

    The HGVS is asked first, because it is the one thing a form states about the
    event itself. Then the alleles: a pair whose sides differ in length is an
    indel however it was named; a pair with a side longer than one base and no
    length difference is a multi-base change. A locus that carries neither an
    HGVS this reader can classify nor any allele is left to the existing path —
    read and marked unverified — because there is nothing to know it by.
    """
    kind = _hgvs_event(loc.get("hgvs") or loc.get("hgvs_g") or "")
    if kind == "substitution":
        return None
    if kind:
        return kind
    cref, calts = _catalogue_alleles(loc)
    sides = ([cref] if cref else []) + sorted(calts)
    if not sides or all(len(x) == 1 for x in sides):
        return None
    return "indel" if len({len(x) for x in sides}) > 1 else "multi_base"


def _indel_refusal(loc: Dict[str, Any], kind: str) -> Dict[str, Any]:
    """A locus whose event is not a single-base substitution, refused by name.

    Design (b) of task 172, chosen over representing the indel: the anchor base
    a VCF writes such a row on is not on the form and not in the catalogue —
    it takes the reference sequence to construct — so even a locus that says
    «del» cannot be turned into a REF/ALT pair here, and a pair typed in by
    hand would be compared by a reader that reads one base a side. The refusal
    is the answer: the coordinate is given, the event is named, no genotype is
    written and no reference is assumed. It stands before any file is opened,
    a chip included: a chip's `D`/`I` letters are a vocabulary of their own and
    are not this locus's alleles either.
    """
    cref, calts = _catalogue_alleles(loc)
    chrom, pos = loc.get("chrom") or "?", loc.get("pos")
    where = f"{chrom}:{pos}" if pos else str(chrom)
    try:
        region = f"{chrom}:{int(pos) - 1}-{int(pos)}"
    except (TypeError, ValueError):
        region = where
    return {"genotype": None, "confidence": "indel_not_read", "source": "catalogue",
            "event": kind, "hgvs": loc.get("hgvs") or loc.get("hgvs_g") or None,
            "expected": f"{cref}>{'/'.join(sorted(calts))}" if cref and calts else None,
            "note": _t("genome.refused.indel_not_read",
                       event=_t("genome.event." + kind), where=where, region=region)}


def _row_about_locus(f: List[str], ref: Optional[str], alts: set) -> str:
    """Is this row about THIS locus? Four answers, and the middle two are the point.

    `match` — the row carries our reference base and one of our alternatives.
    `ref_block` — a gVCF span at our base: «read, and it is the reference», which
    is an answer and not a refusal.
    `other` — our base, somebody else's variant standing on the same coordinate.
    `mismatch` — not even our base: the file is in another build, or normalised
    another way, and reading a genotype out of it would be reading a guess.
    """
    vref = (f[3] or "").upper()
    valts = [x for x in (f[4] or "").split(",")]
    pairs = [_trim_right(vref, a) for a in valts]
    # The build test is the FIRST base of the row's REF and nothing more: that is
    # the base standing on the coordinate, and it is the only thing a build
    # decides. The whole REF was compared here once, so a deletion `CT→C` or a
    # multi-base change `CG→TA` standing on our own base was reported as «the
    # file is in another build» — a claim about the file, made from a row that
    # merely carried a different variant.
    if ref is not None and vref[:1] != ref:
        return "mismatch"
    if ref is None or not alts:
        # Nothing to verify against — a locus resolved without alleles. The old
        # behaviour stands, and the caller marks the answer as unverified.
        return "match"
    if all((a or "").upper() in _NON_VARIANT_ALT for a in valts):
        return "ref_block"
    for nr, na in pairs:
        if (nr == ref or vref == ref) and na in alts:
            return "match"
    return "other"


def _alleles_for_genotype(vref: str, valts: List[str], cref: Optional[str], calts: set,
                          idx: List[str]) -> Optional[List[str]]:
    """The allele strings a genotype's indices name — trimmed the way the row
    was CHOSEN, or None when the genotype cannot be written as one pair.

    The row was picked by trimming each alternative against the reference on
    its own (`_row_about_locus`); the genotype was then rendered by trimming
    only the suffix ALL alleles share (`_row_alleles`). On `CA→TA,CAG` those
    disagree: the row is chosen because `CA→TA` is our `C→T`, and the
    heterozygote printed as `CATA` — the string the module's own docstring calls
    «not a genotype anybody can act on». One trimming now, the one that chose.

    An allele the genotype names that does not share our trimmed reference — the
    `CAG` above in a `1/2`, or a spanning deletion `*` — cannot stand beside our
    allele in a two-letter string, and the answer is a refusal by name rather
    than a string that looks like one.
    """
    pairs = [_trim_right(vref, a) for a in valts]
    ours = next((i for i, (nr, na) in enumerate(pairs)
                 if cref is not None and nr == cref and na in calts), None)
    if ours is None:
        # A locus with no alleles to verify against (resolved over the network
        # without them): the old shared-suffix reading stands, and the caller
        # marks the answer unverified.
        return _row_alleles(vref, valts)
    base = pairs[ours][0]
    for i in idx:
        j = int(i)
        if j == 0 or j == ours + 1:
            continue
        if j - 1 >= len(pairs) or pairs[j - 1][0] != base or pairs[j - 1][1][:1] in ("*", "<"):
            return None
    return [base] + [na for _, na in pairs]


def _linear_refusal(why: str, detail: str = "") -> Dict[str, Any]:
    """A locus answer for a file the single pass could not read — by name.

    Two classes, because they ask two different things of the person. Past the
    size cap the file is fine and needs an index, which is the answer this
    package gave before the pass existed. Truncated, or a pass that died, or a
    file that is not a VCF, is a file that cannot be read as it stands — the
    same class as ordinary gzip, and it carries the same head.
    """
    from . import linear as _lin
    if why == "too_large":
        return {"genotype": None, "confidence": "needs_index", "source": "vcf",
                "reason": why, "note": _t("genome.too_large_for_one_pass", mb=_lin.MAX_MB)}
    if why == "reader_failed":
        # The file may be fine; the reader that seeks into it failed at this
        # position. «Not read» is the whole answer — the position says nothing.
        return {"genotype": None, "confidence": "unreadable_file", "source": "vcf",
                "reason": why, "detail": detail,
                "note": _t("genome.unreadable_reader_failed", detail=detail)}
    key = why if why in ("truncated", "pass_failed") else "not_a_vcf"
    return {"genotype": None, "confidence": "unreadable_file", "source": "vcf",
            "reason": why, "detail": detail,
            "note": _t("genome.unreadable_" + key, detail=detail)}


def _other_snp_observations(rows: List[list], col: int, assembly: str,
                            pos: int) -> List[Dict[str, Any]]:
    """Keep a directly read SNP separate from the queried association's identity.

    No indel normalisation or strand inference: only literal single-base calls
    on a row whose reference has already matched the catalogue are observations.
    Nothing returned here is a genotype of the requested variant.
    """
    observed = []
    for row in rows:
        alleles = [row[3]] + row[4].split(",")
        if any(a not in ("A", "C", "G", "T") for a in alleles):
            continue
        fmt, sample = row[8].split(":"), row[9 + col].split(":")
        raw = sample[fmt.index("GT")] if "GT" in fmt and fmt.index("GT") < len(sample) else ""
        parts = raw.replace("|", "/").split("/")
        if not parts or any(not x.isdigit() or int(x) >= len(alleles) for x in parts):
            continue
        out = {"genotype": "".join(alleles[int(x)] for x in parts),
               "raw_genotype": raw, "ref": row[3], "alt": row[4],
               "assembly": assembly, "read_pos": pos, "source": "vcf",
               "filter": row[6], "interpretation_applicable": False}
        try:
            out["depth"] = int(sample[fmt.index("DP")]) if "DP" in fmt else None
        except (ValueError, IndexError):
            out["depth"] = None
        observed.append(out)
    return observed


def _literal_snp_identity(loc: Dict[str, Any], assembly: Optional[str]) -> Optional[Dict[str, Any]]:
    """A verified literal-reading passport carries no selected association allele."""
    identity = loc.get("allele_identity") or {}
    if identity.get("scope") != "literal_genotype_only":
        return None
    entry = (identity.get("builds") or {}).get(assembly or "") or {}
    ref, alternatives = entry.get("reference"), entry.get("alternatives")
    if (not isinstance(ref, str) or ref not in ("A", "C", "G", "T")
            or not isinstance(alternatives, list) or not alternatives
            or any(not isinstance(a, str) for a in alternatives)
            or len(set(alternatives)) != len(alternatives)
            or any(a not in ("A", "C", "G", "T") or a == ref for a in alternatives)
            or str(entry.get("chrom")) != str(loc.get("chrom"))
            or entry.get("position") != locus_position(loc, assembly)
            or not entry.get("source") or not entry.get("sequence_source")
            or entry.get("sequence_reference") != ref or not entry.get("checked_on")):
        return None
    if assembly == "GRCh38" and (loc.get("ref") != ref or
            set(loc.get("reading_alternatives") or []) != set(alternatives)):
        return None
    return entry


def _gt_at(loc: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Literal-only records can answer a reading, never an association effect."""
    literal = (loc.get("allele_identity") or {}).get("scope") == "literal_genotype_only"
    if literal and not all(_literal_snp_identity(loc, build) for build in ("GRCh37", "GRCh38")):
        return {"genotype": None, "confidence": "alleles_not_comparable", "source": "catalogue",
                "interpretation_applicable": False,
                "note": _t("genome.literal_passport_incomplete")}
    result = _read_gt_at(loc)
    if result and result.get("source") == "vcf":
        path = vcf_path()
        if path:
            source_path = Path(path)
            if result.get("evidence_file"):
                source_path = sites_directory(source_path) / result["evidence_file"]
            try:
                stat = source_path.stat()
                from .variant_readings import digest
                result = {**result, "source_identity": {
                    "file": source_path.name, "path_key": digest(str(source_path.resolve())),
                    "sample_index": sample_index(str(source_path)),
                    "revision_method": "filesystem_stat", "size": stat.st_size,
                    "mtime_ns": stat.st_mtime_ns, "ctime_ns": stat.st_ctime_ns}}
            except OSError:
                pass  # A synthetic/inaccessible file is not assigned invented provenance.
    if literal and result:
        if result.get("source") == "vcf" and result.get("genotype") and not result.get("assembly"):
            return {"genotype": None, "confidence": "no_coordinates_for_assembly", "source": "vcf",
                    "interpretation_applicable": False,
                    "note": _t("genome.no_coordinates_for_assembly", assembly="?", rsid=loc.get("rsid") or "")}
        # A literal call can later be matched to an independently curated study
        # pair. Keep the clinical prohibition and identify its narrower reason.
        if result.get("interpretation_applicable") is not False:
            result = {**result, "interpretation_restriction": "literal_catalogue_only"}
        result = {**result, "interpretation_applicable": False}
    if result and loc.get("reference_annotation_only"):
        result = {**result, "interpretation_applicable": False}
        gt = result.get("genotype")
        expected = locus_alleles(loc, result.get("assembly"))
        if (gt and result.get("confidence") in ("called", "called_array")
                and not set(gt) <= {expected.get("ref"), expected.get("alt")}):
            from .variant_readings import observation
            other = observation(loc["rsid"], result, result.get("source") or "current", loc["rsid"])
            result.update(genotype=None, confidence="other_variant_at_position", observations=[other],
                          note=_t("genome.other_variant_at_position",
                                  expected=f"{expected['ref']}>{expected['alt']}", found=gt))
    return result


def _read_gt_at(loc: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """The patient's genotype at a resolved locus — from the VCF, or from an array.

    The array branch never reaches the reference assumptions below it, and that
    is deliberate. In a variants-only VCF a position with no row WAS read and
    matched the reference. On a chip a position with no row was never
    interrogated at all, and carrying the assumption across would turn «this
    instrument cannot see that locus» into «you do not have that variant».
    """
    catalogue_loc = loc
    # A position the source reports with more than one alternative allele is
    # refused here, before anything is read. The catalogue can hold such a
    # position — its coordinate and the alleles actually observed there are
    # facts — but which of the three a paper studied is not in the source, and
    # comparing a genotype against a guess is worse than not comparing. The
    # refusal is the answer: the coordinate is known, the observed alleles are
    # named, and no verdict is offered.
    if (loc.get("alleles_observed") and not (loc.get("alt") or "")
            and not _literal_snp_identity(loc, "GRCh38")):
        return {"confidence": "multiallelic", "source": "catalogue",
                "note": _t("genome.refused.multiallelic",
                           alleles="/".join(str(a) for a in loc["alleles_observed"]),
                           n=len(loc["alleles_observed"]) - 1)}
    # A locus whose event is a deletion, a duplication, an insertion — anything
    # but a single-base substitution — is refused here, before the file, for the
    # same reason: the reader below compares one base a side at one coordinate,
    # and such an event does not stand at that coordinate as one base. Task 172.
    _ev = _indel_event(loc)
    if _ev:
        if loc.get("repeat_call"):
            from . import indel_genotype
            return indel_genotype.read(loc)
        return _indel_refusal(loc, _ev)
    vp = vcf_path()
    if not vp:
        from . import array_genome as _arr
        st = _arr.status(loc.get("rsid") or "")
        if st.get("status") in ("called", "called_strand_ambiguous"):
            # A strand-ambiguous call used to fall through every branch here and
            # return None, so the locus command answered «the genome file is
            # there and cannot be read» over a chip that had called the position
            # perfectly well. Task 1 asked for these six loci to carry a lowered
            # status, not to vanish: among them are two DPYD markers that dose
            # chemotherapy, and silence about them is the worst of the three
            # possible answers. Found by the guard added for task 88.
            return {"genotype": st["genotype"],
                    "confidence": st.get("confidence") or "called_array",
                    "source": "array", "vendor": st.get("vendor"),
                    "strand_ambiguous": st.get("status") == "called_strand_ambiguous",
                    "note": st.get("note")}
        if st.get("status") == "no_array":
            # Nothing on a chip either — but a VCF in a container or a genotype
            # table may still be here, and it is READ rather than named (task 89).
            try:
                from . import tabular_genome as _tab
                ts = _tab.status(loc.get("rsid") or "")
            except Exception:
                ts = {"status": "no_tabular"}
            if ts.get("status") == "called":
                return {"genotype": ts["genotype"],
                        "confidence": ("called" if ts.get("source") == "container_vcf"
                                       else "called_table"),
                        "source": ts.get("source"), "note": ts.get("note")}
            if ts.get("status") in ("no_call", "not_in_file", "assumed_ref_tabular"):
                return {"genotype": None, "confidence": ts["status"],
                        "source": ts.get("source"), "note": ts.get("note")}
        if st.get("status") in ("no_call", "not_on_chip", "array_unreadable"):
            # `array_unreadable` travels with the other two on purpose. It is not
            # «no array» — there IS a file and its vendor was recognised — and it
            # is emphatically not «not on the chip»: our failure to read a file
            # must never be reported as a property of the instrument.
            return {"genotype": None, "confidence": st["status"], "source": "array",
                    "vendor": st.get("vendor"), "note": st.get("note")}
        return None
    if not _index_usable(vp):
        from . import linear as _lin
        why = _lin.why_not(str(vp))
        if why is not None and why != "missing":
            # Asked before `file_unreadable`, whose answer is the bare None: a
            # file the single pass cannot read to the end is refused by NAME —
            # truncated, the pass died, too large for one pass — because each
            # of those is a different sentence to the person holding the file.
            return _linear_refusal(why, _lin.pass_failure(str(vp)) or "")
    # A file that cannot be read gives no genotype — not «reference». This is the
    # same guard as in `available()`, placed here too because a caller may reach
    # a locus without asking for the status first.
    if file_unreadable(vp):
        return None
    col = sample_index(str(vp))
    if col is None:
        # Several samples and nobody said which. Reporting column ten would be
        # reporting somebody — possibly a relative — as the person asking.
        return {"genotype": None, "confidence": "sample_not_chosen", "source": "vcf",
                "samples": samples_of(str(vp)),
                "note": _t("genome.sample_not_chosen",
                           names=", ".join(samples_of(str(vp))[:8]))}
    # `""` and «no field» are the same absence. A form-built locus carried
    # `ref: ""`, and `f"{ref}{ref}"` below printed the empty string as the
    # genotype of an assumed reference — silence, in the shape of an answer.
    ref = loc.get("ref") or "N"
    # The file's own build decides which coordinate is used. A GRCh37 file is
    # read at `pos_grch37`; nothing is converted, because the offset between
    # builds is not constant even within a chromosome and a converted coordinate
    # would point at a real base that is the wrong one.
    asm = assembly_of(str(vp))
    loc = locus_alleles(catalogue_loc, asm)
    ref = loc.get("ref") or "N"
    pos = locus_position(loc, asm) if asm else loc.get("pos")
    if pos is None:
        return {"genotype": None, "confidence": "no_coordinates_for_assembly",
                "source": "vcf", "assembly": asm,
                "note": _t("genome.no_coordinates_for_assembly",
                           assembly=asm or "?", rsid=loc.get("rsid") or "")}
    from . import linear as _lin
    if contig_name(str(vp), loc["chrom"]) is None:
        return {"genotype": None, "confidence": "contig_not_in_file", "source": "vcf",
                "assembly": asm, "read_pos": pos,
                "note": _t("genome.contig_not_in_file", chrom=loc["chrom"])}
    try:
        lines = _query_region(str(vp), loc["chrom"], pos)
    except _lin.Unreadable as exc:
        # The pass over the file died between the status line and this
        # question — or was never possible. Not `[]`, which the branch below
        # would read as «no row here — the reference».
        return _linear_refusal(exc.why, exc.detail)
    if not lines and asm is None:
        # «No row here» and «we are looking in the wrong coordinate system» produce
        # exactly the same silence, and when the build is not established we cannot
        # tell them apart. Calling it «reference» picks one of the two and says
        # nothing about the choice — which is how a GRCh37 file with no contig
        # block reported a heterozygous APOE ε4 carrier as a non-carrier. A row
        # that IS found is different: finding it is itself evidence that the
        # coordinates line up, so that answer still stands.
        return {"genotype": None, "confidence": "no_row_and_build_unknown", "source": "vcf",
                "assembly": None, "note": _t("genome.no_row_and_build_unknown")}
    if not lines:
        ev = _ref_evidence(catalogue_loc)
        if ev:
            if ev.get("confidence") == "conflicting_calls":
                return ev
            if ev.get("source") == "bam":
                return ev
            dp = ev.get("depth")
            out = {"genotype": ev.get("genotype") or f"{ref}{ref}", "confidence": "confirmed_ref", "source": "vcf",
                   "depth": dp, "evidence_file": ev.get("evidence_file"),
                   "observations": ev.get("observations", []),
                   "assembly": ev.get("assembly"),
                   "read_pos": locus_position(catalogue_loc, ev.get("assembly")),
                   **{k: ev[k] for k in ("variant_identity", "raw_genotype", "phased", "genotype_quality", "likelihood_gap_phred") if k in ev},
                   "note": _t("genome.confirmed_ref")}
            if dp is not None and dp < _MIN_DEPTH:
                out["note"] += _t("genome.low_depth_suffix", depth=dp)
                out["low_depth"] = True
            _mark_depth_unverified(out)
            return out
        # Task 87. «No row» means «read, and it matched the reference» only in a
        # file that carries variants of that kind at all. A call set split by
        # variant type never read a single substitution, and reporting the
        # reference at one states something about the person from a property of
        # the file.
        from . import callset as _cs
        _m = _cs.measure(str(vp))
        if _m.get("composition_unread"):
            # What the file carries could not be read, so an absent row cannot
            # be told from «a variant this file never holds». Not the reference.
            return {"genotype": None, "confidence": "unreadable_file", "source": "vcf",
                    "assembly": asm, "read_pos": pos, "reason": "composition_unread",
                    "detail": _m["composition_unread"],
                    "note": _t("genome.unreadable_composition_unread",
                               detail=_m["composition_unread"])}
        if not _cs.answers_variant(_m, ref, loc.get("alt") or ""):
            return {"genotype": None, "confidence": "not_in_this_callset", "source": "vcf",
                    "assembly": asm, "read_pos": pos, "callset_class": _m.get("class"),
                    "note": _t("genome.not_in_this_callset")}
        return {"genotype": f"{ref}{ref}", "confidence": "assumed_ref", "source": "vcf",
                "assembly": asm, "read_pos": pos, "missing_vcf_row": True,
                "note": _t("genome.assumed_ref_note")}
    # ── which of these rows is this locus? ───────────────────────────────────
    # Until this check the reader took «the first variant row at the position»
    # and built the genotype out of THAT row's own REF and ALT, without once
    # asking whether the row was about the locus being looked up. A coordinate is
    # not an identity: an insertion, a neighbouring substitution, a multiallelic
    # row can all stand on it, and the genotype printed then belongs to somebody
    # else's variant while carrying our locus's name and the label «called».
    #
    # Found from outside, on three clinical files, at F5 rs6025 — a locus where
    # the wrong answer is Factor V Leiden. The reviewer caught the conflict by
    # hand and withheld the conclusion himself; the product would not have.
    cref, calts = _catalogue_alleles(loc)
    # Publicly verified alternatives describe a locus; the selected ALT still
    # describes the association. Keep literal readings without borrowing that
    # association for another allele of the same multi-allelic rsID.
    identity = (loc.get("allele_identity") or {}).get("builds", {}).get(asm, {})
    if (identity.get("position") == pos and loc.get("reading_alternatives")
            and set(loc["reading_alternatives"]) == set(identity.get("alternatives") or [])):
        calts = calts | set(loc["reading_alternatives"])
    rows = [f for f in lines if len(f) >= 10 and len(f) > 9 + col]
    verdicts = [(f, _row_about_locus(f, cref, calts)) for f in rows]
    matching = [f for f, verdict in verdicts if verdict == "match"]
    signatures = set()
    for candidate in matching:
        fmt, sample = candidate[8].split(":"), candidate[9 + col].split(":")
        raw = sample[fmt.index("GT")] if "GT" in fmt and fmt.index("GT") < len(sample) else ""
        indices = raw.replace("|", "/").split("/")
        if not indices or any(not i.isdigit() for i in indices):
            continue
        letters = _alleles_for_genotype(candidate[3], candidate[4].split(","), cref, calts, indices)
        if letters is not None and all(int(i) < len(letters) for i in indices):
            signatures.add(tuple(sorted(letters[int(i)] for i in indices)))
    if len(signatures) > 1:
        return {"genotype": None, "confidence": "conflicting_calls", "source": "vcf",
                "assembly": asm, "read_pos": pos, "interpretation_applicable": False,
                "observations": _other_snp_observations(matching, col, asm, pos),
                "note": _t("genome.conflicting_calls")}
    chosen = matching[0] if matching else None
    if chosen is None:
        block = next((f for f, v in verdicts if v == "ref_block"), None)
        if block is not None:
            dp = None
            bfmt = block[8].split(":") if len(block) > 8 else []
            bsample = block[9 + col].split(":")
            if "DP" in bfmt:
                try:
                    dp = int(bsample[bfmt.index("DP")])
                except Exception:
                    dp = None
            # A reference block is «read, and it is the reference» only when its
            # genotype says so. GATK writes a `<NON_REF>` block over a stretch it
            # could NOT read too, with `./.` and a depth of 0 — and this branch
            # looked at the depth and never at the genotype, so an unread
            # stretch was printed `confirmed_ref`, the strongest label there is.
            bgt = (bsample[bfmt.index("GT")]
                   if ("GT" in bfmt and bfmt.index("GT") < len(bsample)) else "")
            bparts = bgt.replace("|", "/").split("/") if bgt else []
            bidx = [i for i in bparts if i.isdigit()]
            # A half-read block («./0») is not the reference confirmed either.
            if not bidx or len(bidx) != len(bparts):
                return {"genotype": None, "confidence": "no_call_in_vcf", "source": "vcf",
                        "assembly": asm, "read_pos": pos, "filter": block[6], "depth": dp,
                        "note": _t("genome.no_call_in_vcf")}
            if any(i != "0" for i in bidx):
                # A block whose genotype names its symbolic allele: the caller
                # saw something here that is not the reference and did not say
                # what. Not ours, and not a reference either.
                found = f"{(block[3] or '').upper()}>{(block[4] or '').upper()}"
                return {"genotype": None, "confidence": "other_variant_at_position",
                        "source": "vcf", "assembly": asm, "read_pos": pos,
                        "expected": f"{cref}>{'/'.join(sorted(calts))}" if cref else None,
                        "found": [found],
                        "note": _t("genome.other_variant_at_position",
                                   expected=f"{cref}>{'/'.join(sorted(calts))}" if cref else "?",
                                   found=found)}
            out = {"genotype": f"{ref}{ref}", "confidence": "confirmed_ref", "source": "vcf",
                   "assembly": asm, "read_pos": pos, "depth": dp,
                   "variant_identity": {"assembly": asm, "chrom": str(loc["chrom"]),
                                        "pos": pos, "ref": block[3], "alt": block[4]},
                   "note": _t("genome.confirmed_ref")}
            if dp is not None and dp < _MIN_DEPTH:
                out["note"] += _t("genome.low_depth_suffix", depth=dp)
                out["low_depth"] = True
            return out
        others = [f for f, v in verdicts if v == "other"]
        if others:
            found = [f"{(f[3] or '').upper()}>{(f[4] or '').upper()}" for f in others[:4]]
            return {"genotype": None, "confidence": "other_variant_at_position",
                    "source": "vcf", "assembly": asm, "read_pos": pos,
                    "expected": f"{cref}>{'/'.join(sorted(calts))}" if cref else None,
                    "found": found,
                    "interpretation_applicable": False,
                    "observations": _other_snp_observations(others, col, asm, pos),
                    "note": _t("genome.other_variant_at_position",
                               expected=f"{cref}>{'/'.join(sorted(calts))}" if cref else "?",
                               found=", ".join(found))}
        mism = [f for f, v in verdicts if v == "mismatch"]
        if mism:
            seen = sorted({(f[3] or "").upper() for f in mism})[:4]
            return {"genotype": None, "confidence": "reference_mismatch",
                    "source": "vcf", "assembly": asm, "read_pos": pos,
                    "expected_ref": cref, "found_ref": seen,
                    "note": _t("genome.reference_mismatch",
                               expected=cref or "?", found=", ".join(seen))}
        # Rows were returned and none of them carries a sample column we can read.
        return {"genotype": f"{ref}{ref}", "confidence": "assumed_ref", "source": "vcf",
                "assembly": asm, "read_pos": pos,
                "note": _t("genome.assumed_ref_note")}
    lines = [chosen]

    for f in lines:
        if len(f) < 10:
            continue
        vref, valt = f[3], f[4].split(",")
        if len(f) <= 9 + col:
            continue
        fmt = f[8].split(":")
        sample = f[9 + col].split(":")
        # No GT field is no genotype. The first sample field used to stand in for
        # it, and in a FORMAT that opens with DP that is a depth read as alleles.
        from .variant_readings import sample_quality
        fields = dict(zip(fmt, sample))
        gt_raw = fields.get("GT", "")
        quality = sample_quality(fields)
        parts = gt_raw.replace("|", "/").split("/") if gt_raw else []
        idx = [i for i in parts if i.isdigit()]
        # A HALF call («./0», «1/.») is not a call either. It used to keep the one
        # index it had and come out as a one-letter genotype labelled `called`:
        # a diploid site with one allele unread, printed as a reading.
        if len(idx) != len(parts):
            idx = []
        # `./.` is NOT a call. An empty genotype string used to travel onward
        # labelled `called`, so the refusal head was assembled from the word
        # «called», no key of that name existed in the message catalogue, and the
        # reader got ⟦genome.refused_head.called⟧ where a sentence belonged.
        if not idx:
            return {"genotype": None, "confidence": "no_call_in_vcf", "source": "vcf",
                    "assembly": asm, "read_pos": pos, "filter": f[6], "raw_genotype": gt_raw,
                    "variant_identity": {"assembly": asm, "chrom": str(loc["chrom"]),
                                         "pos": pos, "ref": vref, "alt": f[4]},
                    **quality, "note": _t("genome.no_call_in_vcf")}
        alleles = _alleles_for_genotype(vref, valt, cref, calts, idx)
        if alleles is None:
            return {"genotype": None, "confidence": "alleles_not_comparable", "source": "vcf",
                    "assembly": asm, "read_pos": pos, "filter": f[6],
                    "ref": vref, "alt": f[4], "raw_genotype": gt_raw[:24],
                    "note": _t("genome.alleles_not_comparable", ref=vref, alt=f[4],
                               value=gt_raw[:24])}
        try:
            gt = "".join(alleles[int(i)] for i in idx)
        except (IndexError, ValueError):
            return {"genotype": None, "confidence": "malformed_genotype", "source": "vcf",
                    "assembly": asm, "read_pos": pos, "filter": f[6],
                    "note": _t("genome.malformed_genotype", value=gt_raw[:24])}
        dp = quality["depth"]
        out = {"genotype": gt, "confidence": "called", "source": "vcf",
               "ref": vref, "alt": f[4], **quality,
               "assembly": asm, "read_pos": pos, "filter": f[6],
               "raw_genotype": gt_raw, "phased": "|" in gt_raw,
               "variant_identity": {"assembly": asm, "chrom": str(loc["chrom"]),
                                    "pos": pos, "ref": cref, "alternatives": sorted(calts)}}
        if loc.get("reading_alternatives"):
            out["interpretation_applicable"] = set(gt) <= {cref, loc.get("alt")}
            if _literal_snp_identity(catalogue_loc, asm):
                out["interpretation_restriction"] = "literal_catalogue_only"
        # A row carrying more than one alternative answers for our locus AND for
        # something else at the same base; the genotype may legitimately name an
        # allele that is not ours, and the reader is told so rather than left to
        # infer it from a two-letter string.
        if len([a for a in valt if a]) > 1:
            out["multiallelic"] = True
        if cref is None or not calts or asm is None:
            out["unverified_locus"] = True
        # Task 87, second half. An imputed genotype is not an observation. The
        # corpus holds a file where 98.8 % of rows carry FILTER=IMP, and the
        # engine read them level with observed ones and signed them «called from
        # the VCF». Every VCF has a FILTER column; not looking at it is how the
        # output of an imputation model is handed over as a measurement.
        _fl = set(f[6].replace(",", ";").split(";"))
        if _fl & {"IMP", "IMPUTED", "IMP_PASS"}:
            out["imputed"] = True
            out["note"] = _t("genome.imputed_call")
        elif f[6] not in ("PASS", ".", ""):
            out["filtered"] = f[6]
            out["note"] = _t("genome.filtered_call", value=f[6])
        if dp is not None and dp < _MIN_DEPTH:
            out["low_depth"] = True
            out["note"] = _t("genome.low_depth", depth=dp)
        _mark_depth_unverified(out)

        # ── what would have to be confirmed before this call is acted on ──────
        try:
            qual = float(f[5]) if f[5] not in (".", "") else None
        except ValueError:
            qual = None
        if qual is not None:
            out["qual"] = qual
        af = _allele_fraction(fmt, sample, idx)
        if af is not None:
            out["allele_fraction"] = af
        why = confirmation_reasons(out, qual=qual, af=af, idx=idx, depth=dp)
        if why:
            out["needs_confirmation"] = why
            # The note is the reader's, and the first reason is the one that
            # brought it here; the rest travel in the structure for whoever asks.
            out.setdefault("note", _t("genome.needs_confirmation",
                                      what=_t("genome.confirm_" + why[0]["what"]),
                                      value=why[0]["value"]))
        return out
    return {"genotype": f"{ref}{ref}", "confidence": "assumed_ref", "source": "vcf"}


def _verify_missing_position(rsid, loc, current, state):
    """Explicit lookup can spend one targeted call, never a catalogue rebuild."""
    from . import gene_region, sites
    from .engine.panel_genotype import _reference_presumption_refusal

    if not current.get("missing_vcf_row"):
        return current
    bam = gene_region.bam_path()
    assembly = current.get("assembly")
    if bam is not None:
        checked = sites.cached_verify_position(loc, assembly, bam) if assembly else {"reason": "build_mismatch"}
        if checked.get("genotype"):
            return {**checked, "note": _t("genome.bam_check.called"),
                    **({"interpretation_applicable": False} if current.get("interpretation_applicable") is False else {})}
        reason = checked["reason"]
        return {**current, "genotype": None, "bam_check": reason,
                "note": _t("genome.bam_check.refused", reason=_t("genome.bam_check." + reason))}
    candidate = current.get("genotype") or ""
    vcf = vcf_path()
    if (assembly and candidate in {"AA", "CC", "GG", "TT"} and not _is_gvcf(vcf)
            and not _reference_presumption_refusal(rsid.lower(), loc.get("gene") or "", state, False)):
        return {**current, "genotype": None, "reference_presumed": True,
                "note": _t("genome.reference_presumed_note")}
    return {**current, "genotype": None}


def lookup(rsid: Optional[str] = None, gene: Optional[str] = None, *, allow_network: bool = True,
           verify_missing: bool = False) -> Dict[str, Any]:
    """Public lookup: by rsID (any — catalogue/cache/Ensembl) or by gene (catalogue loci)."""
    st = available()
    if rsid:
        from .variant_readings import resolve
        recorded = core.profile_genotype(rsid.lower())
        resolution: Dict[str, Any] = {}
        loc = resolve_rsid(rsid, allow_network=allow_network, details=resolution)
        if not loc:
            if recorded:
                return {"status": "ok", "rsid": rsid, "gene": recorded.get("gene"),
                        "genome_ready": st["ready"], "resolved_by": "recorded", "resolution": resolution,
                        "result": resolve(rsid, {"confidence": "position_not_resolved",
                            "note": _t("genome.resolve." + resolution["reason"]) if resolution.get("reason") else None}, recorded)}
            return {"status": "unknown_rsid", "rsid": rsid, "resolution": resolution,
                    "message": _t("genome.resolve." + resolution["reason"]) if resolution.get("reason")
                    else _t("genome.rsid_unknown", rsid=rsid)}
        base = {"status": "ok", "rsid": rsid, "gene": loc.get("gene"), "chrom": loc.get("chrom"),
                "pos": loc.get("pos"), "star": loc.get("star"), "note": loc.get("note"),
                "clinical_significance": loc.get("clinical_significance"),
                "consequence": loc.get("consequence"), "resolved_by": loc.get("source"), "resolution": resolution}
        if not st["ready"]:
            if recorded:
                base["result"] = resolve(rsid, {"confidence": st.get("reason") or "no_file"}, recorded)
                base["genome_ready"] = False
                base["reason"] = st.get("reason")
                return base
            base["status"] = "no_genome"
            # Task 64, second item. The locus command used to print one sentence
            # for every refusal — «put genome/*.vcf.gz + .tbi in place» — including
            # to the person whose file IS in place and is simply in another build,
            # or unreadable, or one of three. `genome-status` had been told to
            # distinguish these on 17.08; the locus command was not in that list,
            # and so the two commands contradicted each other in front of the same
            # folder. The reason now travels with the answer.
            base["reason"] = st.get("reason")
            base["ambiguous"] = st.get("ambiguous")
            base["foreign"] = st.get("foreign")
            base["message"] = _t("genome.refused." + (st.get("reason") or "no_file"))
            return base
        current = _gt_at(loc)
        if verify_missing and current and current.get("confidence") == "assumed_ref":
            current = _verify_missing_position(rsid, loc, current, st)
        base["result"] = resolve(rsid, current, recorded)
        return base
    if gene:
        from .panel_reference import catalogue_positions
        from .scientific_review import physical_position_genes
        items = [rs for rs, l in loci().get("loci", {}).items() if l.get("gene", "").upper() == gene.upper()]
        items.extend(rs for rs, loc in loci().get("review_loci", {}).items() if loc.get("gene", "").upper() == gene.upper())
        physical = [rs for rs, symbol in physical_position_genes().items() if symbol == gene.upper()]
        items = list(dict.fromkeys(items + physical + catalogue_positions(gene)))
        if items:
            return {"status": "ok", "gene": gene,
                    "loci": [{**lookup(rsid=rs, allow_network=False, verify_missing=verify_missing),
                              **({"gene": gene.upper()} if rs in physical else {}),
                              **({"locus": locus(rs)} if not st["ready"] else {})} for rs in items],
                    "genome_ready": st["ready"]}
        # Task 127. The catalogue not holding the gene used to end the query —
        # «Gene CASR is not in the coordinate reference», a true sentence about
        # `loci.json` that reads as a sentence about the genome. The catalogue is
        # a curated book of pharmacogenetic loci and was never a gene index; the
        # reads, meanwhile, were there the whole time. So a miss here is no longer
        # a refusal but a second question, asked of the annotation and the VCF.
        from . import gene_region
        return gene_region.report(gene, allow_network=allow_network)
    return {"status": "error", "message": _t("genome.need_rsid_or_gene")}


# ClinVar clinical significance tiers — in decreasing order of actionability
# The key is the tier; its name and its explanation are printed and live in the catalogue.
_CLINVAR_TIERS = ["pathogenic", "drug", "risk", "protective", "association", "uncertain"]
_TIER_ORDER = {k: i for i, k in enumerate(_CLINVAR_TIERS)}
# The ClinVar review status in "stars", so a caller can tell a 4-star expert-panel
# assertion from a 0-1-star single-submitter one. The rank above only SORTS; it
# never told the reader that two findings in the same tier carry very different
# weight. For consumer WGS this is the main source of false alarms — a 0-star
# "Pathogenic" is the single most over-called class — so the star count and a
# low-confidence flag now travel with every hit.
_REVIEW_STARS = {
    "practice_guideline": 4, "reviewed_by_expert_panel": 3,
    "criteria_provided,_multiple_submitters,_no_conflicts": 2,
    "criteria_provided,_conflicting_classifications": 1,
    "criteria_provided,_single_submitter": 1,
    "no_assertion_criteria_provided": 0,
    "no_assertion_provided": 0, "": 0,
}


def _review_stars(review: str) -> int:
    return _REVIEW_STARS.get((review or "").strip(), 0)


_REVIEW_RANK = {
    "practice_guideline": 0, "reviewed_by_expert_panel": 1,
    "criteria_provided,_multiple_submitters,_no_conflicts": 2,
    "criteria_provided,_single_submitter": 3,
    "criteria_provided,_conflicting_classifications": 4,
    "no_assertion_criteria_provided": 5,
}
_GENERIC_DN = {"not_specified", "not_provided", "see_cases", ""}


def _clinvar_tier(sig: str) -> str:
    s = (sig or "").lower()
    if "pathogenic" in s and "conflicting" not in s:
        return "pathogenic"
    if "drug_response" in s:
        return "drug"
    if "risk" in s and "conflicting" not in s:
        return "risk"
    if "protective" in s:
        return "protective"
    if "association" in s:
        return "association"
    return "uncertain"


def _primary_disease(clndn: str) -> str:
    for part in (clndn or "").split("|"):
        p = part.strip()
        if p.lower() not in _GENERIC_DN:
            return p.replace("_", " ")
    return ""


def clinvar_normalisation() -> Dict[str, Any]:
    """Whether the ClinVar match ran against left-aligned variants.

    An indel has many equally valid spellings, and `bcftools annotate` matches on
    the exact REF/ALT text. Without left-alignment the same variant in two files
    can fail to meet, and the miss is silent — a pathogenic indel comes out
    looking like a locus with nothing in it. When the reference FASTA was not
    available the pipeline says so here, and the finding list carries the caveat
    instead of implying a completeness it does not have.
    """
    for base in core.genome_bases():
        p = base / "clinvar_norm.json"
        try:
            if p.is_file():
                return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return {"normalised": False, "left_aligned": False, "unknown": True}


def _review_confidence(review: str) -> Optional[str]:
    """Relay the source review-status token, not a clinical certainty estimate."""
    return 'ClinVar review_status: ' + review if review else None


@core.memo_in_reading
def _clinvar_local_gene_map() -> Dict[tuple, str]:
    """Local annotation only: no genome data is sent to a reference service."""
    from .clinvar_reference import cached_reference
    cache = Path(os.environ.get("SCHOLION_CLINVAR_CACHE", str(Path.home() / "genomic_work/clinvar")))
    personal = vcf_path()
    path = cached_reference(cache, assembly_of(str(personal)) if personal else None)
    if path is None:
        return {}
    if not path.exists() or not Path(str(path) + ".tbi").exists() or not _have_bcftools():
        return {}
    from .acmg_scan import clinvar_assembly
    from .clinvar_reference import table_assembly
    reference_build = clinvar_assembly(str(path))
    if reference_build is None:
        return {}
    positions = set()
    for base in core.genome_bases():
        table = base / "clinvar_hits.tsv"
        if table.exists():
            try:
                metadata = json.loads((base / "clinvar_meta.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return {}
            if table_assembly(metadata) != reference_build:
                return {}
            lines = table.read_text(encoding="utf-8").splitlines()
            header = lines[0].split("\t") if lines else []
            for line in lines[1:]:
                row = dict(zip(header, line.split("\t")))
                chrom, pos = row.get("chrom", "").removeprefix("chr"), row.get("pos", "")
                if chrom in {str(c) for c in range(1, 23)} | {"X", "Y", "MT"} and pos.isdigit():
                    positions.add(f"{chrom}:{pos}-{pos}")
            break
    if not positions:
        return {}
    try:
        result = subprocess.run(["bcftools", "query", "-r", ",".join(sorted(positions)),
                    "-f", "%CHROM\t%POS\t%REF\t%ALT\t%INFO/GENEINFO\n", str(path)],
                    capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return {}
    out = {}
    if result.returncode == 0:
        for line in result.stdout.splitlines():
            fields = line.split("\t")
            if len(fields) == 5 and fields[4] not in (".", ""):
                out[tuple(fields[:4])] = "|".join(part.split(":")[0] for part in fields[4].split("|"))
    return out


def clinvar_hits(limit: Optional[int] = 400) -> Dict[str, Any]:
    from .i18n import lang
    source = vcf_path()
    return _clinvar_reading(str(core.profile_dir()), str(source or ""), lang(), limit)


@core.memo_in_reading
def _clinvar_reading(profile: str, source: str, language: str, limit: Optional[int]) -> Dict[str, Any]:
    # Each profile/source/language has its own snapshot within a single
    # request. The existing memo returns independent copies to its consumers.
    return _clinvar_hits_unmemoized(limit)


def _clinvar_hits_unmemoized(limit: Optional[int]) -> Dict[str, Any]:
    """The patient's clinically significant findings from genome/clinvar_hits.tsv, laid out
    by tiers of actionability: pathogenic → pharmacogenetics → risk factors → protective →
    weak associations → uncertain. Within a tier, low-confidence records follow
    better-reviewed records. Supported homozygous alternate calls lead within
    each confidence group, with review status breaking ties.

    The file is prepared by annotate_clinvar.sh (fresh ClinVar × the personal VCF)."""
    for base in core.genome_bases():
        f = base / "clinvar_hits.tsv"
        if f.exists():
            break
    else:
        return {"status": "not_run", "hits": [], "tiers": [],
                "message": _t("genome.clinvar_not_run")}
    try:
        content = f.read_bytes()
        lines = content.decode("utf-8").splitlines()
    except Exception as e:
        return {"status": "error", "message": str(e), "hits": []}
    from .clinvar_reference import personal_matches, table_assembly
    try:
        metadata = json.loads((f.parent / "clinvar_meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        metadata = {}
    if not isinstance(metadata, dict):
        metadata = {}
    personal = vcf_path()
    personal_build = assembly_of(str(personal)) if personal else None
    recorded_build = table_assembly(metadata)
    refusal = None
    if (recorded_build and personal_build and recorded_build != personal_build
            or metadata.get("assembly") and recorded_build is None):
        refusal = "assembly_mismatch"
    if metadata.get("sample") and personal:
        column = sample_index(str(personal))
        names = samples_of(str(personal))
        if column is None or column >= len(names) or names[column] != metadata["sample"]:
            refusal = "sample_changed"
    from hashlib import sha256
    table_digest = sha256(content).hexdigest()
    if metadata.get("table_sha256"):
        if (table_digest != metadata["table_sha256"]
                or sha256(f.read_bytes()).hexdigest() != metadata["table_sha256"]):
            refusal = "table_changed"
    if not refusal and metadata.get("personal_identity") and not personal:
        refusal = "source_unavailable"
    if not refusal and metadata.get("personal_identity") and personal:
        try:
            if not personal_matches(personal, metadata["personal_identity"], metadata.get("personal_sha256")):
                refusal = "source_changed"
        except (OSError, ValueError, TypeError):
            refusal = "source_unavailable"
    if refusal:
        fields = lines[0].split("\t") if lines else []
        return {"status": "table_unverified", "reason": refusal, "hits": [], "tiers": [],
                "saved_hits": [dict(zip(fields, line.split("\t"))) for line in lines[1:] if line],
                "source": str(f), "message": _t("genome.clinvar_table_unverified")}
    header = lines[0].split("\t") if lines else []
    rows: List[Dict[str, Any]] = []
    genes = _clinvar_local_gene_map()
    for line_number, ln in enumerate(lines[1:], start=2):
        parts = ln.split("\t")
        if len(parts) < len(header):
            continue
        rec: Dict[str, Any] = dict(zip(header, parts))
        tier = _clinvar_tier(rec.get("clnsig", ""))
        rec["tier"] = tier
        rec["finding_trace"] = {"line": line_number}
        if not rec.get("gene") or rec.get("gene") == ".":
            key = (rec.get("chrom", "").removeprefix("chr"), rec.get("pos"), rec.get("ref"), rec.get("alt"))
            rec["gene"] = genes.get(key) or None
        elif ":" in rec["gene"]:
            rec["gene"] = "|".join(part.split(":")[0] for part in rec["gene"].split("|"))
        rec["disease"] = _primary_disease(rec.get("clndn", ""))
        rec["stars"] = _review_stars(rec.get("review", ""))
        # `penetrance.json.confidence_modifiers` says, per ClinVar review status,
        # how much weight the classification carries. It was written, translated
        # into two languages, and read by nothing at all — one of the four rows in
        # the audit's table of computed facts the reasoning layer ignores. The
        # star count is a number; this is the sentence that says what the number
        # means, and it belongs on the finding rather than in a file.
        rec["review_confidence"] = _review_confidence(rec.get("review", ""))
        # A pathogenic/risk call resting on 0-1 stars is a claim the evidence does
        # not yet support at the strength its tier implies — surfaced, not hidden.
        rec["low_confidence"] = rec["stars"] <= 1 and tier in ("pathogenic", "risk", "drug")
        rows.append(rec)
    from .finding_context import attach as attach_context
    # Only a table bound to the selected, unchanged VCF can be enriched
    # with literal alleles from that VCF. Legacy rows remain recorded evidence.
    source = personal if metadata.get("personal_identity") and metadata.get("table_sha256") and metadata.get("sample") else None
    personal_counts = attach_context(rows, personal_vcf=source)

    def rank(row: Dict[str, Any]) -> tuple[int, bool, bool, int]:
        reading = row["personal_context"]
        homozygous_alt = (reading["zygosity"] == "homozygous"
                          and reading["allele_identity_supported"]
                          and reading["alternative_copies"] == 2
                          and row.get("filter") in (None, "", ".", "PASS")
                          and row.get("reportable") != "filtered")
        return (_TIER_ORDER.get(row["tier"], 9), row["low_confidence"], not homozygous_alt,
                _REVIEW_RANK.get((row.get("review") or "").strip(), 6))

    rows.sort(key=rank)
    counts = {k: 0 for k in _CLINVAR_TIERS}
    for r in rows:
        counts[r["tier"]] = counts.get(r["tier"], 0) + 1
    tiers = [{"key": k, "label": _t(f"clinvar.tier.{k}"), "hint": _t(f"clinvar.tier.{k}.hint"),
              "count": counts.get(k, 0)}
             for k in _CLINVAR_TIERS if counts.get(k, 0)]
    actionable = counts["pathogenic"] + counts["drug"] + counts["risk"] + counts["protective"]
    low_conf = sum(1 for r in rows if r.get("low_confidence"))
    from .panel_reference import attach_finding_biology
    attach_finding_biology(rows[:limit], recorded_build or personal_build)
    for row in rows[:limit]:
        row["finding_trace"].update(
            schema=1, table=f.name, table_sha256=table_digest,
            table_digest_checked=bool(metadata.get("table_sha256")),
            reference_version=metadata.get("clinvar_date"),
            assembly=recorded_build, policy="clinvar-classification-and-context-v1",
            result=row["personal_context"]["status"])
    return {"status": "ok", "count": len(rows), "actionable": actionable,
            "personal_context_counts": personal_counts,
            "counts": counts, "tiers": tiers, "low_confidence": low_conf,
            "hits": rows[:limit], "source": str(f)}


def acmg_sf_catalog() -> Dict[str, Any]:
    from . import secondary_findings
    return secondary_findings.catalogue()


def penetrance_notes() -> Dict[str, Any]:
    return core._read_knowledge("penetrance.json")


def _acmg_coverage(cat: Dict[str, Any]) -> Dict[str, Any]:
    """How much of the ACMG SF gene list was actually readable, for THIS answer.

    `limits` has printed this number since the day it was computed, and the ACMG
    report — the flagship claim of the whole layer — did not consult it. So «no
    reportable findings» read identically at 99 % coverage and at 62 %, and a
    BRCA1 covered to 71 % produced the same sentence as a BRCA1 covered whole.
    The number was one command away and in another command's output: the exact
    shape of defect the audit called «a computed fact the reasoning layer
    ignores».

    Two separate deficits are reported, because they need different sentences:
    a gene measured and found WEAK, and a gene not measured at all. Neither is a
    reason to withhold the finding list; both are reasons the word «none» in it
    has to be qualified.
    """
    from . import limits as _limits
    rows = _limits.callability()
    genes = sorted((cat.get("genes") or {}).keys())
    if not genes:
        return {"known": False}
    if not rows:
        return {"known": False, "genes": len(genes),
                "note": _t("acmg.coverage_unknown")}
    weak, unmeasured, measured = [], [], []
    for g in genes:
        row = rows.get(g.upper())
        if not row:
            unmeasured.append(g)
            continue
        measured.append(row["pct_10x"])
        if row["pct_10x"] < _limits.WEAK_10X:
            weak.append({"gene": g, "pct_10x": row["pct_10x"]})
    weak.sort(key=lambda w: w["pct_10x"])
    out = {"known": True, "genes": len(genes), "measured": len(measured),
           "mean_pct_10x": round(sum(measured) / len(measured), 1) if measured else None,
           "weak": weak, "unmeasured": unmeasured,
           "threshold": _limits.WEAK_10X}
    if weak or unmeasured:
        out["qualifies_a_negative"] = True
        out["note"] = _t("acmg.negative_qualified", weak=len(weak),
                         unmeasured=len(unmeasured), genes=len(genes),
                         threshold=f"{_limits.WEAK_10X:g}")
    return out


def _acmg_unverified(reason, meta, prov, source) -> Dict[str, Any]:
    from .acmg_identity import saved_rows, knowledge
    operation = "verify" if reason in ("source_verification_needed", "clinvar_verification_needed") else "scan"
    return {"saved_hits": saved_rows(Path(source)), "saved_unverified": True,
            "knowledge_status": knowledge(prov) if prov else {"status": "unverified"},
            "recalculation": {"required": True, "operation": operation,
                              "command": "scholion acmg-scan" + (" --verify-only" if operation == "verify" else "")},"status": "table_unverified", "version": meta.get("version"),
            "hits": [], "reportable": [], "carriers": [], "filtered": [],
            "needs_variant_class": [], "needs_phase": [],
            "reason": reason, "table_provenance": prov,
            "table_provenance_missing": prov is None, "source": str(source),
            "message": _t("genome.acmg_table_unverified", reason=_t("genome.acmg_stale." + reason))}


def acmg_sf_findings() -> Dict[str, Any]:
    """ACMG SF secondary findings: a short list of what, once found, calls for action.

    Kept apart from the general ClinVar layer on purpose. The general layer answers «what
    is in the genome at all» and holds everything indiscriminately; this one answers «is
    there anything the medical community considers worth acting on in a healthy person».
    An empty result here is a normal and good outcome, not a sign of breakage.

    The file is prepared by `scholion acmg-scan`.
    """
    from . import secondary_findings as standards
    cat = acmg_sf_catalog()
    meta = cat.get("_meta", {})
    for base in core.genome_bases():
        f = base / standards.table_name()
        if f.exists():
            break
    else:
        return {"status": "not_run", "version": meta.get("version"), "hits": [],
                "message": _t("genome.acmg_not_run"),
                "recalculation": {"required": True, "operation": "scan", "command": "scholion acmg-scan"}}
    # WHICH BUILDS the table was matched in, before a single row of it is read.
    # A table is written once and read for months; the file it was matched
    # against can be replaced by one in another build, and a table written by
    # the earlier scan against ClinVar of another build holds a silent zero. Both
    # are a crossed table, and a crossed table is not a list of findings.
    from . import acmg_scan as _acmg
    from .acmg_identity import knowledge as _acmg_knowledge
    prov = _acmg.read_meta(f)
    vp = vcf_path()
    mine = assembly_of(str(vp)) if vp else None
    table_asm = (prov or {}).get("assembly")
    cv_asm = (prov or {}).get("clinvar_assembly")
    crossed = None
    if table_asm and cv_asm and table_asm != cv_asm:
        crossed = ("clinvar", table_asm, cv_asm)
    elif table_asm and mine and table_asm != mine:
        crossed = ("personal", table_asm, mine)
    if crossed is not None:
        kind, have, want = crossed
        return {"status": "assembly_crossed", "version": meta.get("version"), "hits": [],
                "reportable": [], "carriers": [], "filtered": [],
                "needs_variant_class": [], "needs_phase": [],
                # `provenance` is the catalogue's own record and is already a
                # field of this answer; the table's sidecar travels under its
                # own name rather than displacing it.
                "provenance": meta.get("provenance"), "table_provenance": prov,
                "source": str(f), "scanned": core.file_date(f),
                "table_assembly": table_asm,
                "personal_assembly": mine, "clinvar_assembly": cv_asm,
                "message": _t("genome.acmg_assembly_crossed_" + kind,
                              table=have, other=want)}
    try:
        content = f.read_bytes()
        refusal = _acmg.table_refusal(f, prov, vp, content)
        if refusal:
            return _acmg_unverified(refusal, meta, prov, f)
        lines = content.decode("utf-8").splitlines()
    except Exception as e:
        return {"status": "error", "message": str(e), "hits": []}
    header = lines[0].split("\t") if lines else []
    assert prov is not None  # table_refusal admits only a checked table
    rows = []
    for line_number, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        row: dict[str, Any] = dict(zip(header, line.split("\t")))
        row["finding_trace"] = {"schema": 1, "table": f.name, "line": line_number,
                                "table_sha256": prov.get("table_sha256"),
                                "table_digest_checked": True, "assembly": table_asm,
                                "recorded_result": row.get("reportable")}
        rows.append(row)
    for r in rows:
        # The phenotype is printed, and the TSV keeps it in the language of the scan.
        # The catalogue is already resolved to the reader's language — take it from there.
        gene_spec = cat.get("genes", {}).get(r.get("gene")) or {}
        phenotype = gene_spec.get("phenotype")
        if standards.active_id() == standards.ROMG:
            matching = [condition for condition in gene_spec.get("conditions", []) if condition.get("omim") == r.get("scope_condition")]
            if len(matching) == 1:
                phenotype = matching[0].get("condition") or matching[0].get("phenotype") or phenotype
        if r.get("reportable") == "needs_variant_class" and r.get("report_rule") in ("condition_review", "classification_review"):
            r["report_rule_note"] = _t("acmg.standard.condition_review")
        if phenotype:
            r["phenotype"] = phenotype
    # THE LAST GATE, applied from the catalogue rather than from the TSV.
    #
    # Three genes are reportable only for a narrow CLASS of variant — TTN for
    # truncating ones, RYR1 and CACNA1S for those established in malignant
    # hyperthermia — and the scan cannot always establish the class. A hit there
    # is not a secondary finding; it is a variant whose class has to be looked at.
    # Re-deciding here, from the catalogue, means a TSV produced before this rule
    # existed cannot walk past it: the file on disk outlives the code that wrote
    # it, and «reportable=yes» in it is only as good as the day it was written.
    narrow = {"truncating_only", "mh_associated_only", "cardiac_associated_only"}
    needs_class = []
    for r in rows:
        rule = (cat.get("genes", {}).get(r.get("gene")) or {}).get("report_rule")
        if rule in narrow and r.get("reportable") in ("yes", "needs_variant_class"):
            r["reportable"] = "needs_variant_class"
            r["report_rule"] = rule
            r["report_rule_note"] = (cat.get("genes", {}).get(r.get("gene")) or {}
                                     ).get("report_rule_note")
            needs_class.append(r)
    # Two heterozygous hits in a gene that needs both copies affected: biallelic
    # only if they lie on DIFFERENT chromosomes, and an unphased file cannot say.
    # Re-decided here from the catalogue for the same reason as the narrow rules
    # above — a TSV written before this distinction existed says «yes».
    needs_phase = []
    by_gene = {}
    for r in rows:
        by_gene.setdefault(r.get("gene"), []).append(r)
    for gene, rs in by_gene.items():
        rule = (cat.get("genes", {}).get(gene) or {}).get("report_rule")
        if rule != "biallelic":
            continue
        # A row the caller itself did not pass is not a second allele. Counted,
        # it turned one real heterozygote plus one LowQual row into «two hits,
        # phase unknown» — a question raised by a call nobody stood behind.
        rs = [r for r in rs if r.get("reportable") != "filtered"]
        if any(r.get("zygosity") == "hom" for r in rs):
            continue                      # a homozygote settles it
        if len(rs) >= 2:
            for r in rs:
                if r.get("reportable") == "yes":
                    r["reportable"] = "needs_phase"
                if r not in needs_phase:
                    needs_phase.append(r)
    needs_class = [r for r in rows if r.get("reportable") == "needs_variant_class"]
    needs_phase = [r for r in rows if r.get("reportable") == "needs_phase"] + [r for r in needs_phase if r.get("reportable") != "needs_phase"]
    reportable = [r for r in rows if r.get("reportable") == "yes"]
    # `filtered` is the scan's own bucket for a row whose FILTER was not PASS:
    # the caller flagged it, and it is listed on its own — neither a finding nor
    # a carrier state, because a carrier state is also a claim about a call.
    filtered = [r for r in rows if r.get("reportable") == "filtered"]
    carriers = [r for r in rows
                if r.get("reportable") not in ("yes", "needs_variant_class", "needs_phase",
                                               "filtered")]
    refusal = _acmg.table_refusal(f, prov, vp, content)
    if refusal:
        return _acmg_unverified(refusal, meta, prov, f)
    from .finding_context import attach as attach_context
    personal_counts = attach_context(rows, cat, personal_vcf=vp)
    from .panel_reference import attach_finding_biology
    attach_finding_biology(rows, table_asm)
    from .knowledge_provenance import record
    witnesses: dict[str, dict] = {}
    for hit in rows:
        gene = hit.get("gene") or ""
        if gene not in witnesses:
            witnesses[gene] = record(standards.catalogue_file(), "genes", gene)
        hit["finding_trace"].update(policy="acmg-reportability-v1" if standards.active_id() == standards.DEFAULT else "romg-condition-reportability-v1", result=hit.get("reportable"),
                                    rule=witnesses[gene], reference_version=meta.get("version"))
    return {"status": "ok", "version": meta.get("version"), "published": meta.get("published"),
            "clinvar_scope_note": (_t("acmg.no_alt_records", count=prov["clinvar_no_alt_records"])
                                   if prov and prov.get("clinvar_no_alt_records") else None),
            "personal_context_counts": personal_counts,
            # What the table says about itself: which builds it was matched in
            # and when. None for a table written before the sidecar existed —
            # and that absence is flagged, because a table that cannot say which
            # build it is in is one that cannot be checked against the file.
            # (`provenance`, below, is the catalogue's own record — a field that
            # already existed, and is not displaced.)
            "table_provenance": prov, "table_provenance_missing": prov is None,
            "filtered": filtered,
            # The coverage this answer rests on. «No findings» over a gene read to
            # 71 % is a different sentence from «no findings» over one read whole,
            # and until now they were the same sentence.
            "knowledge_status": _acmg_knowledge(prov or {}),
            "coverage": _acmg_coverage(cat),
            "gene_count": meta.get("gene_count"), "new_in_version": meta.get("new_in_v33", []),
            "count": len(rows), "reportable": reportable, "carriers": carriers,
            "needs_variant_class": needs_class,
            "needs_phase": needs_phase,
            "hits": rows, "source": str(f), "scanned": core.file_date(f),
            "caveats": meta.get("caveats"), "provenance": meta.get("provenance")}


#: APOE epsilon alleles are HAPLOTYPES of two SNPs. Only these four definitions
#: are written down; the genotype table below is DERIVED from them by enumerating
#: every pair of haplotypes. Typing the table out by hand was tried first and
#: produced two errors in nine rows — a missing common genotype and a swapped
#: pair — which is the argument for deriving it: the biology is four lines and
#: the combinatorics is the computer's job.
_APOE_HAPLOTYPES = {
    "\u03b52": ("T", "T"),   # rs429358 T, rs7412 T
    "\u03b53": ("T", "C"),
    "\u03b54": ("C", "C"),
    "\u03b51": ("C", "T"),   # very rare
}


def _apoe_table():
    """{(rs429358 genotype, rs7412 genotype): [diplotypes]} — every reading.

    A genotype pair with more than one diplotype is genuinely ambiguous without
    phase, and the caller must not choose for the reader.
    """
    out = {}
    names = list(_APOE_HAPLOTYPES)
    for i, a in enumerate(names):
        for b in names[i:]:
            h1, h2 = _APOE_HAPLOTYPES[a], _APOE_HAPLOTYPES[b]
            key = ("".join(sorted(h1[0] + h2[0])), "".join(sorted(h1[1] + h2[1])))
            dip = "/".join(sorted([a, b]))
            out.setdefault(key, [])
            if dip not in out[key]:
                out[key].append(dip)
    return out


_APOE_TABLE = _apoe_table()


def _unordered(gt):
    """«TC» and «CT» are the same genotype; sorting says so."""
    return "".join(sorted((gt or "").upper()))


def apoe_status():
    """The APOE epsilon status from rs429358 + rs7412.

    Derived from the pair of UNORDERED genotypes, never from the order the
    alleles happen to appear in. The previous version paired the first allele of
    one SNP with the first of the other, as though a VCF's allele order encoded
    phase. It does not — an unphased genotype is a multiset — so the same person
    came out \u03b52/\u03b54 or \u03b53/\u03b54 depending on whether their file wrote «CT» or
    «TC». Reproduced before this was rewritten, and the difference is not
    cosmetic: \u03b52 is protective for Alzheimer's disease where \u03b53 is neutral.

    The one common genotype that genuinely needs phase — both SNPs heterozygous —
    is returned as AMBIGUOUS with both readings named. \u03b52/\u03b54 is far more common
    than \u03b51/\u03b53 in every studied population, and that is a reason to say which is
    likely, not a reason to print one of them as the answer.
    """
    st = available()
    if not st["ready"]:
        return {"status": "no_genome"}
    g1 = core.genotype_status("rs429358")
    g2 = core.genotype_status("rs7412")
    return _apoe_from_readings(g1, g2)


def _apoe_from_readings(g1, g2):
    """The same unordered, phase-aware result for already-read system positions."""
    if not g1 or not g2 or not g1.get("genotype") or not g2.get("genotype"):
        # On an array either SNP may be absent or uncalled, and «one of the two
        # is missing» is a different answer from «no genome».
        return {"status": "no_data",
                "rs429358": (g1 or {}).get("genotype"),
                "rs7412": (g2 or {}).get("genotype")}
    k = (_unordered(g1["genotype"]), _unordered(g2["genotype"]))
    readings = _APOE_TABLE.get(k)
    base = {"rs429358": g1["genotype"], "rs7412": g2["genotype"],
            "source": g1.get("source"), "note": _t("genome.apoe_note")}
    base["confidence"] = {"rs429358": g1.get("confidence"),
                          "rs7412": g2.get("confidence")}
    from .variant_readings import permits_interpretation
    if any(g.get("confidence") not in ("called", "confirmed_ref")
           or not permits_interpretation(g) for g in (g1, g2)):
        return dict(base, status="unconfirmed", message=_t("genome.apoe_unconfirmed"))
    if not readings:
        return dict(base, status="unexpected_genotypes",
                    message=_t("genome.apoe_unexpected", a=k[0], b=k[1]))
    if len(readings) == 1:
        return dict(base, status="ok", genotype=readings[0])
    # More than one reading: phase decides and this file does not carry it.
    # \u03b52/\u03b54 outranks \u03b51/\u03b53 by orders of magnitude in every studied population,
    # which is a reason to say which is likely — not a reason to print it as the
    # answer.
    likely = "\u03b52/\u03b54" if "\u03b52/\u03b54" in readings else readings[0]
    others = [x for x in readings if x != likely]
    return dict(base, status="ambiguous_without_phase",
                candidates=readings, likely=likely,
                message=_t("genome.apoe_ambiguous", a=likely, b=", ".join(others)))
