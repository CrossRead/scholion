"""Source-reviewed system memberships, independent of clinical finding rules."""
from __future__ import annotations

from . import core, genome
from .engine.panel_intake import _intake_reading
from .panel_reference import catalogue_records, genome_context


def catalogue() -> dict:
    return core._read_knowledge("system_gene_membership.json")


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
        membership = {"system": system, "reason": spec["reason"], "sources": spec["sources"],
                      "checked_on": book["_meta"]["checked_on"], "scope": "gene_system_reference"}
        sites = [rsid for rsid, systems in spec["positions"].items()
                 if system in systems and annotations.get(rsid, {}).get("gene") == gene]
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
            else:
                row.update(unit="gene", level=None)
                row["reference_context"]["level"] = None
            added.append(row)
    genetics["membership_rows"] = added
