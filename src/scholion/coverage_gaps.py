"""Exact low-depth intervals for secondary findings and pharmacogenetic genes.

The older BED is a worklist of weak gene envelopes. This export describes
actual positions in the selected alignment and primary reference gene regions.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import quote

from . import bamlite, core, coverage, cram, gene_region, genes, genome, net, secondary_findings
from .i18n import t as _t

# Primary GRCh38.p14 intervals, one-based inclusive, NCBI Gene 3105/3106.
# These provide the two actionable CPIC HLA targets when no GFF is installed.
_HLA38 = {
    "HLA-A": (29942532, 29945870, "https://www.ncbi.nlm.nih.gov/gene/3105"),
    "HLA-B": (31353875, 31357179, "https://www.ncbi.nlm.nih.gov/gene/3106"),
}


# Ensembl GRCh38.p14 GFF3, gene features, one-based inclusive.
# GCA_000001405.29, gene build updated 2025-11.
# Ensembl-generated coordinates are unrestricted: https://useast.ensembl.org/info/about/legal/disclaimer.html
_ENSEMBL38 = {
    "SDHB": ("1", 17018664, 17054210, "ENSG00000117118"),
    "PTEN": ("10", 87862638, 87971930, "ENSG00000171862"),
    "KCNQ1": ("11", 2444654, 2849105, "ENSG00000053918"),
    "MYH11": ("16", 15703135, 15858438, "ENSG00000133392"),
    "GAA": ("17", 80101526, 80119881, "ENSG00000171298"),
    "APOB": ("2", 21001305, 21044075, "ENSG00000084674"),
    "COL3A1": ("2", 188974371, 189012746, "ENSG00000168542"),
    "CYP2D6": ("22", 42120962, 42131727, "ENSG00000100197"),
}


def _panels() -> Dict[str, set[str]]:
    acmg = set(secondary_findings.catalogue(secondary_findings.DEFAULT).get("genes") or {})
    romg = set(secondary_findings.catalogue(secondary_findings.ROMG).get("genes") or {})
    pharmacogenetics = core._read_knowledge("cpic_drug_gene.json")
    pgx = set(pharmacogenetics.get("genes") or {}) | set(pharmacogenetics.get("genes_of_interest") or [])
    pgx.update(r["gene"] for r in core._read_knowledge("cpic_pairs.json").get("pairs", []) if r.get("gene"))
    hla = {g for g in pgx if g.startswith("HLA-")}
    return {"ACMG": acmg, "ROMG": romg, "PGX": pgx, "HLA": hla}


def _region(gene: str, build: str) -> Optional[Dict[str, Any]]:
    if build == "GRCh38":
        if gene in _HLA38:
            start, end, source = _HLA38[gene]
            return dict(chrom="6", start=start, end=end, assembly=build, source=source)
        row = genes._portable_region(gene)
        if row is None and gene in _ENSEMBL38:
            chrom, start, end, identifier = _ENSEMBL38[gene]
            row = dict(chrom=chrom, start=start, end=end, assembly=build,
                       source=f"https://www.ensembl.org/Homo_sapiens/Gene/Summary?g={identifier}",
                       gene_id=identifier)
        if row is None:
            row = genes.resolve(gene)
        return row
    if build != "GRCh37":
        return None
    url = f"https://grch37.rest.ensembl.org/lookup/symbol/homo_sapiens/{quote(gene, safe='')}?content-type=application/json"
    row = net.get_json(url)
    if not isinstance(row, dict) or row.get("assembly_name") != build or row.get("display_name", "").upper() != gene:
        return None
    return dict(chrom=row.get("seq_region_name"), start=row.get("start"), end=row.get("end"),
                assembly=build, source=url, gene_id=row.get("id"))


def _intervals(lines: Iterable[str], chrom: str, start: int, end: int,
               minimum: int) -> List[Tuple[int, int]]:
    """Zero-based half-open intervals. A position omitted by depth has depth 0."""
    result = []
    previous = start - 1
    gap_start: Optional[int] = start
    for raw in lines:
        fields = raw.rstrip("\n").split("\t")
        if len(fields) != 3 or fields[0] != chrom:
            raise ValueError("unexpected depth record")
        pos, value = int(fields[1]), int(fields[2])
        if not (previous < pos <= end) or value < 0:
            raise ValueError("invalid or unordered depth record")
        if pos > previous + 1 and gap_start is None:
            gap_start = previous + 1
        if value < minimum:
            if gap_start is None:
                gap_start = pos
        elif gap_start is not None:
            if gap_start < pos:
                result.append((gap_start - 1, pos - 1))
            gap_start = None
        previous = pos
    if previous < end and gap_start is None:
        gap_start = previous + 1
    if gap_start is not None:
        result.append((gap_start - 1, end))
    return result


def _depth_gaps(bam: str, chrom: str, start: int, end: int, reference: Optional[str],
                minimum: int) -> List[Tuple[int, int]]:
    argv = ["samtools", "depth", "-Q", str(coverage.MIN_MAPQ), "-r", f"{chrom}:{start}-{end}"]
    if reference:
        argv += ["--reference", reference]
    argv.append(bam)
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            stdin=subprocess.DEVNULL, text=True, encoding="utf-8")
    try:
        assert proc.stdout is not None
        result = _intervals(proc.stdout, chrom, start, end, minimum)
    except BaseException:
        proc.kill()
        proc.wait()
        raise
    finally:
        if proc.stdout is not None:
            proc.stdout.close()
    if proc.wait():
        raise ValueError("depth failed")
    return result


def _refuse(reason: str) -> Dict[str, Any]:
    return {"ok": False, "exact": True, "reason": reason,
            "note": _t("limits.exact_bed." + reason)}


@core.in_reading
def exact_regions_bed(panels: Optional[List[str]] = None) -> Dict[str, Any]:
    """Measure all selected primary gene intervals, then return exact missing bases.

    No writes to the profile. The user chooses to export; unknown coordinates
    and failed measurements remain named and never become empty coverage.
    """
    names = _panels()
    requested = set(p.upper() for p in (panels or names))
    if "CPIC" in requested:
        requested.remove("CPIC")
        requested.add("PGX")
    if not requested <= set(names):
        return _refuse("unknown_panel")
    targets = sorted(set().union(*(names[p] for p in requested)))
    bam = gene_region.bam_path()
    if not bam or not core.patient_source_allowed("genome_bam", bam):
        return _refuse("no_bam")
    indices = [p for p in cram.indexes(bam) if p.is_file()]
    if not indices:
        return _refuse("no_index")
    if not shutil.which("samtools"):
        return _refuse("no_samtools")
    reference = gene_region.reference_path() if bam.suffix.lower() == ".cram" else None
    if bam.suffix.lower() == ".cram" and reference is None:
        return _refuse("no_reference")
    if reference and not core.patient_source_allowed("genome_reference", reference):
        return _refuse("no_reference")
    sources = [bam, *indices]
    if reference:
        fai = reference.with_name(reference.name + ".fai")
        if not fai.is_file():
            return _refuse("no_reference")
        sources.extend((reference, fai))
    try:
        before = [coverage._input_identity(str(path)) for path in sources]
        lengths = bamlite.reference_lengths(bam)
        builds = {genome._LENGTH_TO_ASSEMBLY[n] for chrom, n in lengths.items()
                  if chrom.removeprefix("chr") in ("1", "2", "X") and n in genome._LENGTH_TO_ASSEMBLY}
    except (OSError, ValueError):
        return _refuse("unreadable")
    if len(builds) != 1 or next(iter(builds)) not in ("GRCh37", "GRCh38"):
        return _refuse("build")
    build = next(iter(builds))
    personal = genome.vcf_path()
    if personal is not None and genome.assembly_of(str(personal)) != build:
        return _refuse("build")
    minimum = coverage.THRESHOLDS[1]
    rows: list[tuple[str, int, int, str]] = []
    measured: list[str] = []
    missing: dict[str, str] = {}
    for gene in targets:
        try:
            row = _region(gene, build)
        except (OSError, ValueError, TypeError):
            row = None
        if not row or row.get("assembly") != build:
            missing[gene] = "region_unavailable"
            continue
        try:
            chrom = genes.match_contig(str(row["chrom"]), lengths)
            start, end = int(row["start"]), int(row["end"])
            if chrom is None or not re.fullmatch(r"(?:chr)?(?:[1-9][0-9]?|X|Y|M|MT)", chrom) or not 1 <= start <= end <= lengths[chrom]:
                raise ValueError("region does not match primary alignment")
            gaps = _depth_gaps(str(bam), chrom, start, end, str(reference) if reference else None, minimum)
        except (KeyError, OSError, TypeError, ValueError):
            missing[gene] = "measurement_unavailable"
            continue
        measured.append(gene)
        rows.extend((chrom, lo, hi, gene) for lo, hi in gaps)
    try:
        if (gene_region.bam_path() != bam or not core.patient_source_allowed("genome_bam", bam)
                or (reference is not None and gene_region.reference_path() != reference)
                or before != [coverage._input_identity(str(path)) for path in sources]):
            return _refuse("changed")
    except OSError:
        return _refuse("changed")
    if not measured:
        return {**_refuse("no_regions"), "unmeasured": missing, "assembly": build}
    rows.sort()
    lines = [f'track name=scholion_exact_gaps description="{build}, primary gene intervals, depth below {minimum}x, MAPQ {coverage.MIN_MAPQ}"',
             f"# measured={len(measured)} requested={len(targets)}; scope=primary_gene_depth; HLA typing is separate"]
    lines.extend(f"# unmeasured {g}: {reason}" for g, reason in sorted(missing.items()))
    lines.extend(f"{chrom}\t{lo}\t{hi}\t{gene}" for chrom, lo, hi, gene in rows)
    return {"ok": True, "exact": True, "complete": not missing, "assembly": build, "min_depth": minimum,
            "min_mapq": coverage.MIN_MAPQ, "regions": len(rows), "basis": "primary_gene_depth",
            "genes": measured, "unmeasured": missing, "bed": "\n".join(lines) + "\n",
            "note": _t("limits.exact_bed.result", measured=len(measured), total=len(targets), n=len(rows))}
