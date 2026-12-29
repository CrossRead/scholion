"""Source-reviewed system memberships, independent of clinical finding rules."""
from __future__ import annotations

from . import core, genome
from .i18n import t
from .engine.panel_intake import _intake_reading
from .panel_reference import catalogue_records, genome_context


def catalogue() -> dict:
    from .secondary_findings import cardiac_membership
    book = core._read_knowledge("system_gene_membership.json")
    genes = dict(book["genes"])
    for gene, standards in cardiac_membership().items():
        spec = genes.get(gene) or {}
        if "cardio" in spec.get("systems", []):
            continue
        evidence = {"reason": t("screen.cardiac_membership", standards=", ".join(s["version"] for s in standards)),
                    "sources": list(dict.fromkeys(s["source"] for s in standards)),
                    "checked_on": max((s["checked_on"] or "" for s in standards), default="") or None}
        genes[gene] = {**evidence, **spec,
                       "systems": [*spec.get("systems", []), "cardio"],
                       "positions": spec.get("positions", {}),
                       "system_evidence": {**spec.get("system_evidence", {}), "cardio": evidence}}
    return {**book, "genes": genes}


def position_matches(gene: str, rsid: str, annotations: dict) -> bool:
    """Require consistent registries and evidence scoped to this exact variant."""
    thematic = annotations.get(rsid)
    locus = core.loci().get("loci", {}).get(rsid)
    if thematic:
        if thematic.get("gene") != gene:
            return False
        if locus and any(str(locus.get(k)) != str(thematic.get(k))
                         for k in ("gene", "chrom", "pos", "ref", "alt")):
            return False
        return True
    if not locus or locus.get("gene") != gene:
        return False
    reviewed = core._read_knowledge("variant_scientific_review.json").get("variants", {})
    if reviewed.get(gene + "|" + rsid, {}).get("sources"):
        return True
    from .genetic_comparison import catalogue as lab_links
    return any(link.get("gene") == gene and link.get("rsid") == rsid
               and link.get("status") == "supported" and link.get("source")
               and link.get("catalogue_allele") in (locus.get("ref"), locus.get("alt"))
               for link in lab_links().get("links", []))


def attach(system: str, genetics: dict) -> None:
    """Attach the reason to an existing card or add a reference card."""
    book = catalogue()
    annotations = catalogue_records()
    existing: dict[tuple, list] = {}
    for field in ("rows", "positions", "reference_positions"):
        for row in genetics.get(field) or []:
            existing.setdefault((row["gene"], row.get("rsid") or ""), []).append(row)
    added = []
    state = None
    recorded = {}
    for gene, spec in book["genes"].items():
        if system not in spec["systems"]:
            continue
        evidence = spec.get("system_evidence", {}).get(system, spec)
        membership = {"system": system, "reason": evidence["reason"], "sources": evidence["sources"],
                      "checked_on": evidence.get("checked_on") or book["_meta"]["checked_on"], "scope": "gene_system_reference"}
        sites = [rsid for rsid, systems in spec["positions"].items()
                 if system in systems and position_matches(gene, rsid, annotations)]
        for rsid in sites or [""]:
            if (gene, rsid) in existing:
                for row in existing[gene, rsid]:
                    row["system_membership"] = membership
                continue
            row = genome_context(gene, rsid)
            row["system_membership"] = membership
            if rsid:
                if state is None:
                    state, recorded = genome.available(), core.profile_genotypes()
                identity = row["reference_context"].get("reference_identity") or row
                refusal = "indel_unsupported" if identity.get("personal_call_supported") is False else None
                row.update(unit="position", reading=_intake_reading(rsid, state, refusal, recorded.get(rsid)))
                from .genotype_reference import attach_reading_reference
                from .personal_meaning import reading_of
                attach_reading_reference(row, reading_of(row))
            else:
                row.update(unit="gene", level=None)
                row["reference_context"]["level"] = None
            added.append(row)
    genetics["membership_rows"] = added
