"""Screen a disease class using the selected standard and sourced panels.

Coverage and reportable findings stay separate. A screen with unread genes
cannot rule out a finding there. Shared System links use the same gene sets.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .. import core
from ..i18n import t
from . import panel_form
#: The four answers and their sentences live in `panel_form` since task 171:
#: this entry was the reference for them, and the other two now say the same
#: sentence through the same code. The names keep this address.
from .panel_form import VERDICTS, one_language as _one_language  # noqa: F401

# Cardiac findings belong to the cardiovascular System. Multiorgan standards
# have dedicated screening panels rather than assigning an artificial organ score.
PRIMARY_SYSTEMS = {"cardiac": "cardio", "oncology": "screening_oncology",
                   "metabolic": "screening_metabolic", "other": "screening_other",
                   "metabolic or other": "screening_metabolic_other"}


def _primary_system(category: str, count: int) -> dict | None:
    key = PRIMARY_SYSTEMS.get(category)
    if not key:
        return None
    label = t("radar.domain.cardio") if key == "cardio" else t("screen.system." + key)
    return {"key": key, "label": label, "count": count}


def screening_panels() -> list[dict]:
    return [{"key": primary["key"], "label": primary["label"], "positions": row["count"],
             "genes": row["count"], "screening": True, "on_demand": True,
             "why_no_domain": t("screen.system.no_score"), "class": row["key"]}
            for row in disease_classes()["held"]
            if (primary := row.get("primary_system")) and primary["key"] != "cardio"]


def system_card(key: str, register: str) -> dict | None:
    category = next((name for name, system in PRIMARY_SYSTEMS.items()
                     if system == key and system != "cardio"), None)
    if category is None:
        return None
    return {"status": "ok", "key": key, "label": t("screen.system." + key),
            "register": register, "on_demand": True, "why_no_domain": t("screen.system.no_score"),
            "screening_context": screen(category)}


def _panel() -> Dict[str, Any]:
    """The panel with its category fields UNRESOLVED, in both languages.

    The ordinary reader resolves a localizable field to the current language,
    and a class key that changes with the language is not a key: the same
    profile would answer to «oncology» in one session and to «онкология» in the
    next. The key is the English spelling, the label is whichever the reader
    speaks, and a class is looked up by either.
    """
    from .. import secondary_findings
    return secondary_findings.catalogue(raw=True)


def _curated() -> Dict[str, Any]:
    try:
        return core._read_knowledge("disease_class_panels.json") or {}
    except Exception:  # quiet: a lost class list answers «not held», verdict not_determined, never clear
        return {}


def _system_links(genes: list[str], membership: dict, domains: dict) -> tuple[list[dict], list[str]]:
    """Only explicit, sourced system memberships; the screening gene set stays intact."""
    links: dict[str, list[str]] = {}
    unmapped = []
    for gene in genes:
        systems = [key for key in (membership.get(gene) or {}).get("systems", []) if key in domains]
        if not systems:
            unmapped.append(gene)
        for key in systems:
            links.setdefault(key, []).append(gene)
    return ([{"key": key, "label": domains[key], "genes": sorted(members), "count": len(members)}
             for key, members in sorted(links.items(), key=lambda item: (-len(item[1]), item[0]))], unmapped)


def _guide() -> list[str]:
    return [t("screen.guide." + key) for key in ("purpose", "use", "result", "limits")]


def system_classes(system_key: str) -> list[dict]:
    """The reverse link, using exactly the same overlap exposed by screening."""
    return [{"key": row["key"], "label": row["label"], "count": link["count"],
             "genes": link["genes"], "source": row["source"]}
            for row in disease_classes()["held"]
            for link in row["systems"] if link["key"] == system_key]


@core.memo_in_reading
def disease_classes() -> Dict[str, Any]:
    """The classes this build can screen, and the ones it is asked about and cannot.

    Both halves are printed. A list of what we hold, without the list of what we
    do not, reads as the whole of what there is to ask.
    """
    held: Dict[str, Dict[str, Any]] = {}
    panel = _panel()
    from .. import secondary_findings
    source_label = "ACMG SF" if secondary_findings.active_id() == secondary_findings.DEFAULT else panel.get("_meta", {}).get("version")
    for gene, spec in (panel.get("genes") or {}).items():
        cat = (spec or {}).get("category")
        key = (cat.get("en") if isinstance(cat, dict) else str(cat or "")) or "—"
        row = held.setdefault(key, {"key": key, "label": _one_language(cat) or key,
                                    "aliases": _aliases(cat), "genes": [],
                                    "source": source_label or "Secondary findings"})
        row["genes"].append(gene)
    for row in held.values():
        row["genes"].sort()
        row["count"] = len(row["genes"])

    named: List[Dict[str, Any]] = []
    refused = 0
    book = _curated().get("classes") or {}
    for key, spec in book.items():
        if not isinstance(spec, dict):
            refused += 1
            continue
        source = _one_language(spec.get("source"))
        # The same gate as the prescription side, for the same reason: which
        # genes belong to a class of disease is a medical statement, and one
        # with nothing standing behind it cannot be told from one this program
        # made up.
        if not source:
            refused += 1
            continue
        genes = sorted({str(g).upper() for g in (spec.get("genes") or [])})
        named.append({"key": key, "label": key, "aliases": [key.strip().lower()],
                      "genes": genes, "count": len(genes), "source": source})

    from .system_panels import genes_index
    membership = {gene: {"systems": systems} for gene, systems in genes_index().items()}
    domains = {d["key"]: t("radar.domain." + d["key"])
               for d in core._read_knowledge("radar_domains.json").get("domains", [])}
    for row in [*held.values(), *named]:
        row["systems"], row["unmapped_genes"] = _system_links(row["genes"], membership, domains)
        row["primary_system"] = _primary_system(row["key"], row["count"])
    return {"guide": _guide(), "held": sorted(held.values(), key=lambda r: -r["count"]),
            "named": named, "refused": refused,
            "panel_version": (panel.get("_meta") or {}).get("version")
            or (panel.get("_meta") or {}).get("updated")}


def _aliases(cat: Any) -> List[str]:
    """Every spelling a reader might type for one class — both languages."""
    if isinstance(cat, dict):
        return sorted({str(v).strip().lower() for v in cat.values() if v})
    return [str(cat or "").strip().lower()]


def _find_class(key: str, listing: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    q = (key or "").strip().lower()
    for row in listing["held"] + listing["named"]:
        if q == row["key"].strip().lower() or q in (row.get("aliases") or []):
            return row
    return None


def screen(class_key: Optional[str] = None) -> Dict[str, Any]:
    """What this build can say about one class of disease, gene by gene.

    With no class, the answer is the list of classes — because a reader who does
    not know which classes are answerable cannot tell a class this build has
    nothing for from one where it has looked and found nothing.
    """
    listing = disease_classes()
    if not class_key:
        return {"status": "ok", "mode": "list", **listing}

    row = _find_class(class_key, listing)
    if row is None:
        # A class named and not held is not an error and not an empty result: it
        # is the gap this entry prints out loud, because a screen that answers
        # only for what it holds looks complete.
        return {"status": "ok", "mode": "class", "class": class_key,
                "class_source": None, "count": 0, "genes": [],
                "scan_status": None, "scanned": None,
                "unread_count": 0, "read_count": 0, "finding_count": 0,
                "reportable": None,
                "verdict": {"kind": "not_determined", "why": "class_not_held"},
                "classes": listing}

    from .genomics import acmg_findings
    try:
        scan = acmg_findings() or {}
    except Exception as exc:                                         # noqa: BLE001
        scan = {"status": "unavailable", "reason": type(exc).__name__}

    panel = _panel().get("genes") or {}
    # WHICH genes were read poorly, not how many. `unread_genes` on the scan is
    # a count, and the first version of this line treated it as a list: the
    # guard silently produced an empty set, and a class holding a gene read at
    # eighty-two per cent came back «read end to end, nothing found». A clear
    # that was never measured is the one answer this entry exists to prevent.
    cov = scan.get("coverage") or {}
    unread = {str((w or {}).get("gene") or "").upper()
              for w in (cov.get("weak") or []) if isinstance(w, dict)}
    unread |= {str(g).upper() for g in (cov.get("unmeasured") or [])}
    hits = [h for h in (scan.get("hits") or []) if isinstance(h, dict)] \
        if isinstance(scan.get("hits"), list) else []
    by_gene: Dict[str, List[Dict[str, Any]]] = {}
    for h in hits:
        by_gene.setdefault(str(h.get("gene") or "").upper(), []).append(h)

    # The scan's weak list names genes read poorly; the coverage table decides
    # whether a gene was read at all, by the same rule the system entry uses —
    # a table nobody made is «not measured», never «read» (task 175).
    from .. import limits as _limits
    try:
        table = _limits.callability()
    except Exception:                                                # noqa: BLE001
        table = None
    rows: List[Dict[str, Any]] = []
    for gene in row["genes"]:
        spec = panel.get(gene) or {}
        read, why = (None, None)
        if scan.get("status") == "ok":
            read, why = panel_form.bases_read(gene, rows=table or {})
            if gene in unread:
                read, why = False, why or "coverage_low"
        checked_hits = (by_gene.get(gene) or []) if scan.get("status") == "ok" else []
        coverage_row = (table or {}).get(gene.upper()) if scan.get("status") == "ok" else None
        rows.append({"gene": gene,
                     "phenotype": _one_language(spec.get("phenotype")) or None,
                     "inheritance": spec.get("inheritance"),
                     "in_panel": gene in panel,
                     "read": read, "read_why": why,
                     "findings": len(checked_hits),
                     "screen_coverage": coverage_row,
                     "screen_hits": checked_hits})

    from ..panel_reference import genome_context
    for item in rows:
        item.update(genome_context(item["gene"]))
    result_verdict = verdict(rows, scan)
    return {"status": "ok", "mode": "class", "class": row["key"],
            "class_label": row.get("label") or row["key"],
            "class_source": row.get("source"), "count": row["count"],
            "genes": rows, "scan_status": scan.get("status"),
            "scanned": scan.get("scanned"),
            "unread_count": sum(1 for r in rows if r["read"] is False),
            "read_count": sum(1 for r in rows if r["read"] is True),
            "finding_count": sum(r["findings"] for r in rows),
            "reportable": scan.get("reportable"),
            "coverage_threshold": (scan.get("coverage") or {}).get("threshold"),
            "primary_system": row["primary_system"], "systems": row["systems"], "unmapped_genes": row["unmapped_genes"],
            "verdict": result_verdict, "verdict_text": verdict_line(result_verdict), "classes": listing}


def verdict(rows: List[Dict[str, Any]], scan: Dict[str, Any]) -> Dict[str, Any]:
    """Four answers, and the third is why this module exists — see `panel_form.verdict`.

    «Nothing was found» over a gene nobody read is a statement about the file.
    On a screening screen a reader takes it for health, so the count of unread
    genes travels inside the verdict rather than in a footnote under it.
    """
    return panel_form.verdict(rows, scan)


def verdict_line(v: Dict[str, Any]) -> str:
    """The verdict in one sentence, for whichever face is printing it."""
    return panel_form.verdict_line(v)
