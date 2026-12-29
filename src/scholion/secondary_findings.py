"""Versioned secondary-findings standards and explicit per-profile selection."""
from __future__ import annotations

import re
from typing import Any

from . import core
from .i18n import t

DEFAULT = "acmg-sf-v3.3"
ROMG = "romg-2018-v2"
STANDARD_FILES = {DEFAULT: "acmg_sf.json", ROMG: "romg_sf.json"}
SELECTION_FILE = "secondary_findings.json"


def active_id() -> str:
    """Old profiles have ACMG. A damaged explicit choice must not silently fall back."""
    path = core.profile_dir() / SELECTION_FILE
    if not path.exists():
        return DEFAULT
    value = core.read_profile_json(path).get("standard")
    if value not in STANDARD_FILES:
        raise ValueError("Unknown saved secondary-findings standard")
    return value


def catalogue_file(standard: str | None = None) -> str:
    return STANDARD_FILES[active_id() if standard is None else standard]


def catalogue(standard: str | None = None, *, raw: bool = False) -> dict:
    name = catalogue_file(standard)
    return core._read_knowledge_raw(name) if raw else core._read_knowledge(name)


def cardiac_membership() -> dict[str, list[dict]]:
    """Published cardiac class memberships, including lipid-related genes."""
    out: dict[str, list[dict]] = {}
    for standard in STANDARD_FILES:
        panel = catalogue(standard, raw=True)
        meta = panel.get("_meta") or {}
        if not meta.get("source") or not meta.get("version"):
            continue
        for gene, spec in (panel.get("genes") or {}).items():
            category = spec.get("category")
            if (category.get("en") if isinstance(category, dict) else category) != "cardiac":
                continue
            out.setdefault(gene, []).append({"version": meta["version"], "source": meta["source"],
                                             "checked_on": meta.get("updated")})
    return out


def table_name(standard: str | None = None) -> str:
    return "acmg_sf_hits.tsv" if (standard or active_id()) == DEFAULT else "romg_sf_hits.tsv"


def meta_name(standard: str | None = None) -> str:
    return table_name(standard).replace(".tsv", ".meta.json")


def selection() -> dict:
    options = []
    for standard in STANDARD_FILES:
        book = catalogue(standard, raw=True)
        meta = book["_meta"]
        options.append({"id": standard, "version": meta["version"],
                        "gene_count": len(book["genes"]), "source": meta.get("source") or meta.get("published")})
    return {"active": active_id(), "available": options}


def choose(standard: str) -> dict:
    """A deliberate person-only choice; the previously computed tables stay intact."""
    if standard not in STANDARD_FILES:
        return {"ok": False, "reason": "invalid_standard", "message": t("acmg.standard.invalid")}
    with core.profile_write_lock():
        changed = active_id() != standard
        if changed:
            core.write_json(core.profile_dir() / SELECTION_FILE, {"standard": standard})
            core.reset_cache()
    return {"ok": True, "changed": changed, "selection": selection(),
            "message": t("acmg.standard.changed" if changed else "acmg.standard.same")}


def romg_scope(row: dict[str, Any], gene_spec: dict) -> tuple[str, str, str]:
    """Apply only a condition-bound assertion. Return rule, condition and mode.

    ClinVar VCF may concatenate aggregate conditions; those are not sufficient
    to associate a particular significance or inheritance with one condition.
    A single condition with one exact OMIM identifier is an admitted scope.
    """
    ids = str(row.get("clndisdb") or "")
    conditions = re.findall(r"OMIM:(\d+)", ids, flags=re.I)
    if "|" in ids or ";" in ids or "|" in str(row.get("clndn") or "") or len(set(conditions)) != 1:
        return "condition_review", "", "Unknown"
    condition = conditions[0]
    matches = [c for c in gene_spec.get("conditions", []) if c["omim"] == condition]
    if not matches:
        return "condition_review", condition, "Unknown"
    classification = str(row.get("clnsig") or "").lower()
    matches = [c for c in matches
               if c["classification"] == "PLP" or classification == "pathogenic"]
    if not matches:
        return "classification_review", condition, "Unknown"
    modes = {str(c["inheritance"]) for c in matches}
    if modes == {"AD"}:
        return "any", condition, "AD"
    if modes == {"AR"}:
        return "biallelic", condition, "AR"
    if modes == {"XL"}:
        return "xlinked_multiallele", condition, "XL"
    return "condition_review", condition, "Unknown"


def acmg_scope(row: dict[str, Any], gene_spec: dict[str, Any]) -> tuple[str, str]:
    """Exact OMIM identity for the published ACMG table. An aggregate or
    absent condition is retained for review, as are the explicit molecular gates.
    """
    rule = str(gene_spec['report_rule'])
    if rule in ('truncating_only', 'mh_associated_only', 'cardiac_associated_only'):
        return rule, ''
    wanted = gene_spec.get('condition_omim')
    if not wanted:  # isolated test catalogues can define their own rules
        return rule, ''
    ids = str(row.get('clndisdb') or '')
    conditions = re.findall(r'OMIM:(\d+)', ids, flags=re.I)
    if '|' in ids or ';' in ids or '|' in str(row.get('clndn') or '') or len(set(conditions)) != 1:
        return 'condition_review', ''
    condition = conditions[0]
    return (rule if condition in wanted else 'condition_review'), condition
