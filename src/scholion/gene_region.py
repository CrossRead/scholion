"""From a gene name to the owner's own reads — without a curated catalogue.

Task 127. The question that opened it was clinical and ordinary: high phosphate with
a PTH that is not raised puts activating variants of CASR, GNA11 and AP2S1 into the
differential, and there the answer changes the treatment — calcium and vitamin D
help in one branch and harm in the other. `genome --gene CASR` answered «Gene CASR
is not in the coordinate reference». That sentence is true about `loci.json` and
false about the genome: the reads were there the whole time.

What this module puts together, and the order matters:

  1. **Coordinates** for any gene — `genes.resolve` (local GFF3, else Ensembl).
  2. **Variants** in that interval, from the personal VCF.
  3. **Which of them are coding**, by intersecting with the CDS of the canonical
     transcript, and **what they do to the protein**, computed from the same
     reference FASTA the reads were called against — not asked of a web service.
  4. **Coverage of the region**, from the BAM.

Point 4 is not decoration. Points 1–3 can only ever report what DIFFERS from the
reference; every clinically reassuring answer this module gives is of the form
«no such variant», and that sentence is empty until the region is known to have
been read. So coverage travels with the answer, always — and when it cannot be
computed the answer says so in place of the number, rather than omitting the row
and letting silence read as «fine».

The same rule governs every other absence here: a gene that will not resolve, a
missing reference, a missing BAM each produce a named gap with the fix beside it.
The one thing this module must never do is answer «nothing found» when what
happened was «nothing looked».
"""
from __future__ import annotations

import os
from collections import OrderedDict
from functools import lru_cache as _lru_cache
from threading import Lock
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import core, genes
from .variant_readings import literal_genotype, sample_quality
from .i18n import t as _t

#: Read-depth thresholds reported for every region. 10× is the floor at which a
#: heterozygote can be called at all; 20× is the working threshold the project's
#: own callability step uses. Both are printed because the honest answer to «was
#: this read?» is a distribution, not a yes.
THRESHOLDS = (1, 10, 20, 30)


# ---------------------------------------------------------------- the alignment
def bam_path() -> Optional[Path]:
    """The alignment the personal VCF was called from, if it is on this machine.

    `SCHOLION_GENOME_BAM` wins; otherwise the layout the project's own pipeline
    writes (`genomic_work/<sample>/<sample>.merged.bam`) is tried, with the sample
    taken from the VCF's own file name rather than guessed.
    """
    env = core.patient_source_env("SCHOLION_GENOME_BAM")
    if env:
        p = Path(env).expanduser()
        return p if p.exists() else None
    # Then what the person recorded, and only then the layout: a variable names
    # it for one run, a recorded path names it for every run after.
    named = core.chosen_genome_bam()
    if named:
        p = Path(named).expanduser()
        return p if p.exists() else None
    from . import genome
    vcf = genome.vcf_path()
    stems = []
    if vcf is not None:
        name = Path(vcf).name
        for suffix in (".full.vcf.gz", ".vcf.gz", ".vcf"):
            if name.endswith(suffix):
                stems.append(name[: -len(suffix)])
                break
    bases = core.genome_bases()
    if not core.managed_patient_sources():
        bases = [*bases, Path.home() / "genomic_work"]
    for base in bases:
        for stem in stems:
            for cand in (base / stem / f"{stem}.merged.bam",
                         base / stem / f"{stem}.markdup.bam",
                         base / f"{stem}.merged.bam"):
                try:
                    if cand.exists() and Path(str(cand) + ".bai").exists() and core.patient_source_allowed("genome_bam", cand):
                        return cand
                except OSError:
                    continue
    return None


def reference_path() -> Optional[Path]:
    """The reference FASTA, needed to say what a variant does to the protein."""
    env = os.environ.get("SCHOLION_GENOME_REFERENCE")
    if env:
        p = Path(env).expanduser()
        return p if core.patient_source_allowed("genome_reference", p) and p.exists() and Path(str(p) + ".fai").exists() else None
    if core.conflicting_source("genome_reference"):
        return None
    named = core.chosen_genome_reference()
    if named:
        p = Path(named).expanduser()
        return p if p.exists() and Path(str(p) + ".fai").exists() else None
    # Declared locations only — see the note in `genes.gff3_search_roots`.
    roots = [b / "reference" for b in core.genome_bases()]
    roots += [Path.home() / "genomic_work" / "reference"]
    for root in roots:
        try:
            if not root.exists():
                continue
            for p in sorted(root.glob("*.fa")) + sorted(root.glob("*.fasta")):
                if core.patient_source_allowed("genome_reference", p) and Path(str(p) + ".fai").exists():
                    return p
        except OSError:
            continue
    return None


# ---------------------------------------------------------------------- pieces
def _gap(what: str, fix: str) -> Dict[str, str]:
    return {"what": what, "fix": fix}


def _parse_row(row: List[str], sample: int = 0) -> Dict[str, Any]:
    """One VCF data line into the fields a report quotes, and nothing more."""
    fmt = (row[8].split(":") if len(row) > 8 else [])
    val = (row[9 + sample].strip().split(":") if len(row) > 9 + sample else [])
    call = dict(zip(fmt, val))
    return {"chrom": row[0], "pos": int(row[1]), "ref": row[3], "alt": row[4],
            "qual": row[5], "filter": row[6], "genotype": call.get("GT"),
            **sample_quality(call),
            "rsid": row[2] if len(row) > 2 and row[2] not in (".", "") else None}


def _in_cds(pos: int, cds: List[List[Any]]) -> bool:
    return any(a <= pos <= b for _, a, b in cds)


def _clinvar_in_region(chrom: str, start: int, end: int) -> List[Dict[str, Any]]:
    """The owner's ClinVar hits inside the interval, from genome/clinvar_hits.tsv.

    That table holds the findings the ClinVar step kept — it is not a list of every
    annotated variant, so an empty result here means «no flagged finding», never
    «no variant». The distinction is carried in the report, not left to the reader.
    """
    from . import genome
    # Reuse the complete findings layer, including allele/inheritance context.
    # Filtering a display page could conceal a second allele in this gene.
    out: List[Dict[str, Any]] = []
    bare = chrom.lower().removeprefix("chr")
    for rec in genome.clinvar_hits(limit=None).get("hits") or []:
        if str(rec.get("chrom") or "").lower().removeprefix("chr") != bare:
            continue
        try:
            pos = int(rec.get("pos") or "")
        except ValueError:
            continue
        if start <= pos <= end:
            out.append(rec)
    return out


def _coverage(chrom: str, start: int, end: int, cds: List[List[Any]],
              assembly: Optional[str] = None) -> Dict[str, Any]:
    """Depth over the gene and over its coding sequence, or a named absence."""
    bam = bam_path()
    if bam is None:
        return {"source": None,
                "why": _t("gene.coverage_no_bam"),
                "fix": "SCHOLION_GENOME_BAM=/path/to/sample.merged.bam"}
    from . import bamlite
    try:
        if assembly:
            from . import sites
            if sites.alignment_build(str(bam)).get("assembly") != assembly:
                return {"source": None, "why": _t("gene.coverage_build_unknown"), "fix": ""}
        if bam.suffix.lower() == ".cram":
            whole = bamlite.depth(bam, chrom, start, end, reference=reference_path())
        else:
            whole = bamlite.depth(bam, chrom, start, end)
    except KeyError:
        return {"source": None, "why": _t("gene.coverage_contig", chrom=chrom), "fix": ""}
    except Exception as exc:                                       # noqa: BLE001
        return {"source": None, "why": f"{type(exc).__name__}: {exc}", "fix": ""}
    out: Dict[str, Any] = {"source": "bam", "file": str(bam),
                           "min_mapq": bamlite.DEFAULT_MIN_MAPQ,
                           "gene": bamlite.summarise(whole, THRESHOLDS)}
    if cds:
        picked: List[int] = []
        for _, a, b in sorted(cds, key=lambda x: x[1]):
            picked += whole[max(a - start, 0):max(b - start + 1, 0)]
        out["cds"] = bamlite.summarise(picked, THRESHOLDS)
    return out


def _protein(loc: Dict[str, Any], variants: List[Dict[str, Any]],
             gaps: List[Dict[str, str]]) -> None:
    """Annotate coding variants in place with what they do to the protein."""
    ref_fa = reference_path()
    if ref_fa is None:
        gaps.append(_gap(_t("gene.no_reference"), "SCHOLION_GENOME_REFERENCE=/path/to/GRCh38.fa"))
        return
    from . import fastalite
    try:
        fa = fastalite.Fasta(ref_fa)
    except Exception as exc:                                       # noqa: BLE001
        gaps.append(_gap(f"{type(exc).__name__}: {exc}", ""))
        return
    contig = genes.match_contig(loc["chrom"], fa.contigs())
    if contig is None:
        gaps.append(_gap(_t("gene.reference_contig", chrom=loc["chrom"]), ""))
        return
    cds: List[Tuple[str, int, int]] = [(contig, a, b) for _, a, b in loc["cds"]]
    for v in variants:
        if not v.get("coding"):
            continue
        try:
            v["protein"] = fastalite.protein_change(
                fa, cds, loc["strand"], v["pos"], v["ref"], v["alt"])
        except Exception as exc:                                   # noqa: BLE001
            v["protein"] = {"kind": "error", "detail": f"{type(exc).__name__}: {exc}"}


def reading_summary(location, variants, coverage):
    """A VCF search is not per-base identity, even with complete read depth."""
    stats = coverage.get("cds") or coverage.get("gene")
    total = variants.get("total", 0)
    if not stats or stats.get("pct_1x") is None:
        state = "coverage_unknown"
    elif stats["pct_1x"] == 0:
        state = "no_coverage"
    elif stats["pct_1x"] < 100:
        state = "partial_coverage"
    else:
        state = "covered"
    reference_count = len(variants.get("reference_calls") or [])
    uncalled = variants.get("uncalled_rows") or 0
    if total or reference_count:
        vcf_state = "calls_present"
        sites = variants.get("variant_sites", total)
        vcf_message = _t("gene.reading.variant_alleles", n=total, sites=sites)
        reference_message = (_t("gene.reading.explicit_reference", ref=reference_count)
                             if reference_count else _t("gene.reading.variant_file_reference"))
        vcf_message += " " + reference_message
    elif uncalled:
        vcf_state = "no_valid_calls"
        vcf_message = _t("gene.reading.no_valid_calls", count=uncalled)
    else:
        vcf_state = "no_records"
        vcf_message = _t("gene.reading.no_records")
    whole_gene = coverage.get("gene") or {}
    coverage_message = (_t("gene.reading.region_depth", pct1=whole_gene["pct_1x"],
                           pct10=whole_gene.get("pct_10x", "—"))
                        if whole_gene.get("pct_1x") is not None else _t("gene.reading.coverage_unknown"))
    coding_sites = variants.get("coding_sites")
    coding_message = (_t("gene.reading.coding_variants", count=coding_sites)
                      if coding_sites else _t("gene.reading.no_coding_variants") if coding_sites == 0 and total else "")
    message = " ".join(filter(None, (vcf_message, coding_message, _t("gene.reading." + state))))
    return {"state": state, "message": message, "vcf_state": vcf_state, "coding_message": coding_message,
            "vcf_message": vcf_message, "coverage_message": coverage_message,
            "region": {k: location.get(k) for k in ("chrom", "start", "end", "assembly", "transcript")},
            "scope": "cds" if coverage.get("cds") else "gene",
            "coverage": stats, "reference_identity_confirmed": False,
            "variant_search_complete": not bool(variants.get("uncalled_rows")),
            "uncalled_rows": variants.get("uncalled_rows", 0)}


def reference_region(location):
    """The public reference interval, not a single invented value for a gene."""
    from urllib.parse import urlencode
    build = location.get("assembly")
    host = "grch37.ensembl.org" if build == "GRCh37" else "www.ensembl.org"
    where = f"{location['chrom']}:{location['start']}-{location['end']}"
    return {"assembly": build, "transcript": location.get("transcript"),
            "chrom": location["chrom"], "start": location["start"], "end": location["end"],
            "source": "Ensembl reference sequence", "url": f"https://{host}/Homo_sapiens/Location/Sequence?" + urlencode({"r": where})}


# ----------------------------------------------------------------------- report
def report(gene: str, allow_network: bool = True, *, panel_preview: bool = False) -> Dict[str, Any]:
    """Read an existing VCF interval; panel previews never scan BAM or annotate protein."""
    from . import genome
    from . import linear as _lin
    gaps: List[Dict[str, str]] = []
    loc = genes.resolve(gene, allow_network=allow_network)
    if not loc:
        # Not «unknown gene»: named sources were asked and each was silent, and
        # WHICH of them was silent is the whole of what the owner does next. An
        # annotation that was read and does not hold the symbol is a different
        # situation from no annotation at all — the first points at the symbol,
        # the second at the machine — so the two are never merged into one line.
        consulted = [str(x) for x in genes.gff3_candidates()]
        return {"status": "unresolved_gene", "gene": gene,
                "consulted": consulted,
                "searched": consulted or [str(x) for x in genes.gff3_search_roots()],
                "network": allow_network,
                "message": _t("gene.unresolved_not_in_annotation", gene=gene) if consulted
                           else _t("gene.unresolved_no_annotation", gene=gene),
                "fix": "SCHOLION_GENE_GFF3=/path/to/ensembl.gff3.gz"}

    st = genome.available()
    out: Dict[str, Any] = {"status": "ok", "region": True, "gene": loc["gene"],
                           "location": loc, "genome_ready": st["ready"],
                           "reference_region": reference_region(loc),
                           "coverage": ({"source": None, "why": _t("thematic.coverage_preview")}
                                        if panel_preview else _region_coverage(loc, measure=True))}
    if not st["ready"]:
        out["status"] = "no_genome"
        out["reason"] = st.get("reason")
        out["message"] = _t("genome.refused." + (st.get("reason") or "no_file"))
        return out
    # The frame the status carries is the one authority on whether a REGION can
    # be asked of this input, and the answer here follows it rather than
    # re-deciding. An array is `ready` — the catalogue answers on it — and this
    # report used to walk on into the region query with no VCF at all.
    region = next((p for p in (st.get("paths") or []) if p.get("path") == "region"), None)
    if region is not None and not region.get("open"):
        why = region.get("why") or "needs_index"
        out["status"] = why
        out["reason"] = why
        out["message"] = _t("genome.refused." + why)
        return out

    vcf = str(genome.vcf_path())
    # The coordinates are GRCh38 (`genes.ASSEMBLY`); a file called against another
    # build holds different bases at those numbers. Asking it anyway returned the
    # variants of some other stretch of the chromosome — usually none, printed as
    # «0 variants in the gene» about a gene that was never looked at.
    file_asm = st.get("assembly")          # the status frame decides, as above
    want = loc.get("assembly") or genes.ASSEMBLY
    if file_asm and want and file_asm != want:
        out["status"] = "assembly_mismatch"
        out["reason"] = "assembly_mismatch"
        out["message"] = _t("gene.assembly_mismatch", gene=loc["gene"],
                            file=file_asm, coords=want)
        return out
    try:
        rows = genome._query_region_range(vcf, loc["chrom"], loc["start"], loc["end"])
    except genome.ContigNotInFile:
        out["status"] = "contig_not_in_file"
        out["reason"] = "contig_not_in_file"
        out["message"] = _t("genome.contig_not_in_file", chrom=loc["chrom"])
        return out
    except genome.RangeNeedsIndex:
        # The file is being read without an index: one pass collected the
        # catalogue's positions and stopped. A gene is thousands of positions
        # nobody named in advance, so this question is not answered rather than
        # answered with the empty list the reader would otherwise hand back —
        # «no variants in this gene» is a statement about the person, and it
        # would be false.
        out["status"] = "needs_index"
        out["reason"] = "needs_index"
        out["message"] = _t("genome.refused.needs_index")
        return out
    except _lin.Unreadable as exc:
        # The reader ran and failed — bcftools exited non-zero, or the index
        # could not be read. Nothing was read, so nothing is counted: the old
        # path turned this into an empty list and printed «0 variants in the
        # gene», a sentence about the person made from an error. The status is
        # the one a locus answer carries for the same failure (`_linear_refusal`).
        out["status"] = "unreadable_file"
        out["reason"] = exc.why
        out["detail"] = exc.detail
        out["message"] = _t("gene.reader_failed", gene=loc["gene"], detail=exc.detail)
        return out
    sample = genome.sample_index(vcf)
    if sample is None:
        out.update(status="unreadable_file", reason="sample_not_selected",
                   message=_t("gene.reader_failed", gene=loc["gene"],
                              detail="Select the sample with --sample NAME."))
        return out
    variants = []
    reference_calls = []
    uncalled = 0
    for row in rows:
        try:
            v = _parse_row(row, sample)
        except (ValueError, IndexError, TypeError) as exc:
            out.update(status="unreadable_file", reason="malformed_row",
                       message=_t("gene.reader_failed", gene=loc["gene"], detail=str(exc)))
            return out
        gt = (v.get("genotype") or "").replace("|", "/").split("/")
        alts = v["alt"].split(",")
        if v["filter"] not in ("PASS", "."):
            uncalled += 1
            continue
        if not gt or any(not a.isdigit() or int(a) > len(alts) for a in gt):
            uncalled += 1
            continue
        v["personal_alleles"] = [v["ref"] if a == "0" else alts[int(a) - 1] for a in gt]
        v["display_genotype"] = literal_genotype(v["personal_alleles"])
        v["raw_genotype"] = v["genotype"]
        v["assembly"] = loc.get("assembly")
        v["reading_source"] = "vcf"
        if not panel_preview:
            from .genotype_reference import from_reading
            # Capture the unsplit record before emitting a row for each called ALT.
            v["genotype_reference"] = from_reading(v.get("rsid") or "", {
                "source": "vcf", "confidence": "called",
                "variant_identity": {"assembly": v["assembly"], "chrom": v["chrom"],
                                     "pos": v["pos"], "ref": v["ref"], "alternatives": alts}})
        if all(a == "0" for a in gt):
            reference_calls.append(v)
        # A reference homozygote is a read position, not a variant. An ALT that
        # belongs only to another sample must not be translated for this one.
        for allele in sorted({int(a) for a in gt if int(a) > 0}):
            variants.append(dict(v, alt=alts[allele - 1]))
    if uncalled:
        gaps.append(_gap(_t("gene.uncalled_rows", count=uncalled), ""))
    for v in variants:
        v["coding"] = _in_cds(v["pos"], loc["cds"])
    if loc["cds"] and not panel_preview:
        _protein(loc, variants, gaps)
    elif not loc["cds"]:
        gaps.append(_gap(_t("gene.no_cds", gene=loc["gene"]), ""))

    coding = [v for v in variants if v.get("coding")]
    # «Changing the protein: 0» must never be printed when the protein layer did
    # not run: a count of zero and an uncomputed count look identical on the page
    # and mean opposite things. Without the reference the field is None, and the
    # report prints that it was not computed.
    computed = (not uncalled and all((v.get("protein") or {}).get("kind")
                                    in ("synonymous", "missense", "nonsense", "start_lost", "stop_lost")
                                    for v in coding))
    consequential = (sum(1 for v in coding
                         if (v.get("protein") or {}).get("kind")
                         not in ("synonymous", "not_coding", "not_substitution",
                                 "reference_mismatch", "error", None))
                     if computed else None)
    cds_known = bool(loc['cds'])
    out["variants"] = {"total": len(variants),
                       "variant_sites": len({(v["chrom"], v["pos"]) for v in variants}),
                       "coding": len(coding) if cds_known else None,
                       "coding_sites": len({(v["chrom"], v["pos"]) for v in coding}) if cds_known else None,
                       "coding_rows": coding, "consequential": consequential if cds_known else None,
                       "consequence_computed": computed and cds_known, "uncalled_rows": uncalled,
                       "noncoding_rows": [v for v in variants if not v.get("coding")] if cds_known else [],
                       "unannotated_rows": variants if not cds_known else [],
                       "reference_calls": reference_calls}
    out["clinvar"] = _clinvar_in_region(loc["chrom"], loc["start"], loc["end"])
    out["reading_summary"] = reading_summary(loc, out["variants"], out["coverage"])
    if out["coverage"].get("source") is None:
        gaps.append(_gap(out["coverage"].get("why", ""), out["coverage"].get("fix", "")))
    # Two blind spots of short reads that no amount of depth removes. They are
    # stated on every answer rather than only on the reassuring ones, because a
    # caveat that appears only beside good news is read as a hedge, not a fact.
    out["blind_spots"] = [_t("gene.blind_cnv"), _t("gene.blind_noncoding")]
    out["gaps"] = gaps
    return out


def attach_reading(answer: Dict[str, Any], gene: str, *, allow_network: bool = True) -> None:
    """Join region calls and measured coverage to a retained catalogue answer."""
    from .engine.genomics import gene_layers
    try:
        answer["layers"] = gene_layers(gene)
    except Exception as exc:  # noqa: BLE001
        # A failed frame is a named gap, never an absent gene.
        answer["layers"] = {"gene": gene.upper(), "status": "unavailable",
                            "reason": type(exc).__name__}
    if answer.get("loci") is not None:
        region = report(gene, allow_network=allow_network)
        region["catalogue_loci"] = answer.get("loci") or []
        region["layers"] = answer.get("layers")
        answer["region_report"] = region


# Only read-only interval previews are cached. The signature includes the
# selected container and all local input witnesses; callers receive copies.
def _preview_file(path) -> tuple:
    if not path:
        return ()
    value = Path(path).resolve()
    try:
        stat = value.stat()
        return (str(value), stat.st_size, stat.st_mtime_ns)
    except OSError:
        return (str(value), None, None)


def preview(gene: str) -> Dict[str, Any]:
    """Read a panel interval once per selected person/input, without BAM work."""
    import copy
    from . import genome
    from .i18n import lang
    files = []
    vcf = genome.vcf_path()
    if vcf:
        files.extend([vcf, str(vcf) + '.tbi', str(vcf) + '.csi'])
    files.extend(genes.gff3_candidates())
    files.append(core.knowledge_path('gene_reference_regions.json'))
    # Prime only this symbol's coordinate cache; another gene being added must
    # not invalidate all previously read intervals.
    genes.resolve(gene, allow_network=False)
    from .knowledge_provenance import digest
    location_signature = digest(genes._load_cache().get(gene.upper()))
    for base in core.genome_bases():
        files.extend(sorted(Path(base).glob('clinvar*')))
    signature = (str(core.profile_dir().resolve()), lang(),
                 core.patient_source_env('SCHOLION_GENOME_SAMPLE'),
                 tuple(_preview_file(path) for path in files), location_signature, id(report))
    result = copy.deepcopy(_cached_preview(signature, gene.upper()))
    if result.get("status") == "ok" and result.get("location") and "variants" in result:
        coverage = _region_coverage(result["location"], measure=False)
        if coverage:
            return _with_coverage(result, coverage)
    return result


# Keep only measured coverage from the selected alignment revision. A panel may
# reuse an explicit region query without triggering a BAM scan for every gene.
_region_depths: OrderedDict = OrderedDict()
_region_depth_lock = Lock()


def _region_coverage(loc: Dict[str, Any], *, measure: bool) -> Optional[Dict[str, Any]]:
    import copy
    bam = bam_path()
    if bam is None:
        return (_coverage(loc["chrom"], loc["start"], loc["end"], loc.get("cds") or [],
                          loc.get("assembly")) if measure else None)
    from . import cram
    signature = tuple(_preview_file(path) for path in (bam, *cram.indexes(bam)))
    if bam.suffix.lower() == ".cram":
        reference = reference_path()
        signature += (_preview_file(reference), _preview_file(str(reference) + ".fai") if reference else ())
    cds = tuple(tuple(exon) for exon in loc.get("cds") or ())
    key = (str(core.profile_dir().resolve()), signature, loc["chrom"], loc["start"],
           loc["end"], loc.get("assembly"), cds, id(_coverage))
    with _region_depth_lock:
        if key in _region_depths:
            _region_depths.move_to_end(key)
            return copy.deepcopy(_region_depths[key])
    if not measure:
        return None
    coverage = _coverage(loc["chrom"], loc["start"], loc["end"], [list(exon) for exon in cds], loc.get("assembly"))
    if coverage.get("source"):
        with _region_depth_lock:
            _region_depths[key] = copy.deepcopy(coverage)
            _region_depths.move_to_end(key)
            if len(_region_depths) > 256:
                _region_depths.popitem(last=False)
    return coverage


def _with_coverage(report: Dict[str, Any], coverage: Dict[str, Any]) -> Dict[str, Any]:
    previous_reason = (report.get("coverage") or {}).get("why")
    gaps = [gap for gap in report.get("gaps") or [] if gap.get("what") != previous_reason]
    if not coverage.get("source"):
        gaps.append(_gap(coverage.get("why", ""), coverage.get("fix", "")))
    return {**report, "coverage": coverage, "gaps": gaps,
            "reading_summary": reading_summary(report["location"], report["variants"], coverage)}


def verify_empty_preview(report: Dict[str, Any]) -> Dict[str, Any]:
    """Measure a requested empty gene interval once per selected BAM revision."""
    if (report.get("reading_summary") or {}).get("vcf_state") != "no_records" or bam_path() is None:
        return report
    coverage = _region_coverage(report["location"], measure=True)
    return _with_coverage(report, coverage) if coverage else report


@_lru_cache(maxsize=2048)
def _cached_preview(signature: tuple, gene: str) -> Dict[str, Any]:
    return report(gene, allow_network=False, panel_preview=True)
