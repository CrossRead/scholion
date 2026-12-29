"""The panel of a body system as the catalogue describes it — for the clinician, with the studies.

The radar shows a person the panel read against their genome; a clinician asked
for the panel itself: what each position is, why it is in the panel, which
guideline or study it rests on, what it expects of a marker, and who signed the
sentence (owner, 14.09.2026). That is a description of knowledge, not of a
person: panel_description reads neither genome nor labs, so its page is right for
anybody and carries no personal data. The radar keeps the reading; this page
carries the references. author_readings is a separate, explicitly patient-specific
supplement: every intake entry with a positive local call or a named refusal.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..i18n import t as _t
from ..panel_notes import author_note
from .. import core
from ..conclusion_basis import conclusion_basis, guard_subclaims
from ..panel_reference import genome_context, interpretation_context, reference_context
from ..genome_routes import decision_route
from . import panel_form, panel_gate
from ._helpers import DISCLAIMER
from .system_panels import _curated, _labels, domains

#: What a position carries, in the order the page prints it. `text` is the
#: authored sentence per genotype state, in both languages; the page prints the
#: reader's own.
_FIELDS = ("rsid", "gene", "transcript", "hgvs", "protein", "risk_allele", "mode", "kind", "source", "study",
           "effect_size", "classification", "moi", "disease", "submitter", "curated_on",
           "review", "disposition", "reason", "task", "read_refusal", "mechanism", "database_assertion")

def _position(p: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {k: p.get(k) for k in _FIELDS}
    out["mechanism"] = panel_form.one_language(p.get("mechanism")) or None
    if p.get("read_refusal") == "indel_unsupported":
        out["reason"] = _t("panel.reading.indel_unsupported")
    # The catalogue is read localised: a phrase is already the reader's string,
    # or still a {en, ru} pair when read raw — both are taken.
    text = p.get("text") if isinstance(p.get("text"), dict) else {}
    out["text"] = {state: (panel_form.one_language(v) if isinstance(v, dict) else str(v))
                   for state, v in text.items() if state in ("het", "hom", "hemi") and v}
    exp = p.get("expect") if isinstance(p.get("expect"), dict) else None
    out["expect"] = ({"marker": exp.get("marker"), "direction": exp.get("direction"),
                      "note": panel_form.one_language(exp.get("note"))} if exp else None)
    out["signature"] = panel_gate.review_state(p) or "open"
    out["signed_on"] = panel_gate.reviewed_on(p)
    out.update(panel_gate.level_of(p, {x["level"]: x for x in panel_gate.legend().get("levels") or []}))
    out["reference_context"] = reference_context(p, out.get("level"))
    out["interpretation"] = interpretation_context(p, out.get("level"), dict(out["text"]))
    if out.get("level") in ("C", "D", "E"):
        # Reference descriptions replace genotype-specific unvalidated wording.
        out["text"] = {}
        if out.get("level") == "E":
            out["mechanism"] = None
    out["conclusion_basis"] = conclusion_basis(p) if out.get("level") in ("A", "B") else None
    if out["conclusion_basis"] and out["conclusion_basis"]["status"] == "incomplete":
        out.update(text={}, mechanism=None, effect_size=None, expect=None)
    out["author_note"] = author_note(str(p.get("rsid") or ""), out.get("level"))
    out = guard_subclaims(p, out, reference=True)
    out['decision_route'] = decision_route(out, {}, reference=True)
    return out

def panel_description(key: Optional[str] = None) -> Dict[str, Any]:
    """One system's panel as the catalogue holds it; with no key, every system that has one."""
    from . import thematic_panels
    if key in (thematic_panels.thematic_catalogue().get("panels") or {}):
        return thematic_panels.thematic_reference(key)
    cur = _curated()
    systems = cur.get("systems") or {}
    meta = cur.get("_meta") or {}
    known = {d["key"] for d in domains()}
    from .system_panels import _on_demand
    on_demand = _on_demand().get("panels") or {}
    if key == "author_list":
        # Intake is a reference book, including the positions we cannot read.
        # Never assign a waiting rsID a coordinate or infer its evidence level.
        by_rsid: Dict[str, Dict[str, Any]] = {}
        for system in list(systems.values()) + list(on_demand.values()):
            for position in system.get("positions") or []:
                by_rsid.setdefault(position["rsid"], position)
        intake = core._read_knowledge("panel_intake.json")
        records = [p for spec in intake.get("lists", {}).values() for p in spec.get("positions", [])]
        systems = {**systems, key: {"positions": [
            {**by_rsid.get(p["rsid"], {}), **p} for p in records]}}
        known.add(key)
    if key in on_demand:
        # A panel without a domain (task 199 F) is described the same way; its
        # label is its own, not a radar domain's.
        systems = dict(systems); systems[key] = on_demand[key]; known = known | {key}
    if key and key not in known:
        return {"status": "unknown_system", "key": key, "systems": sorted(known)}
    if not key:
        return {"status": "ok", "systems": [
            {"key": k, "label": _t("radar.domain." + k), "positions": len((s or {}).get("positions") or []),
             "unreadable": len((s or {}).get("unreadable") or {})}
            for k, s in systems.items() if k in known] + [{
                "key": "author_list", "label": _t("panel.author_list"),
                "positions": sum(len(s.get("positions", [])) for s in
                                 core._read_knowledge("panel_intake.json").get("lists", {}).values()),
                "unreadable": 0}] + thematic_panels.thematic_summaries()}
    spec = systems.get(key) if isinstance(systems.get(key), dict) else {}
    positions = [_position(p) for p in spec.get("positions") or [] if isinstance(p, dict)]
    by_gene: Dict[str, List[Dict[str, Any]]] = {}
    for p in positions:
        by_gene.setdefault(str(p.get("gene") or "—").upper(), []).append(p)
    unreadable = [{**genome_context(g), "gene": g, "reason": panel_form.one_language((u or {}).get("reason")),
                   "source": (u or {}).get("source")}
                  for g, u in (spec.get("unreadable") or {}).items()]
    # The catalogue's `_meta` notes and the spec's `source` are written to the
    # panel's authors — a repository path, a note on how `review` is read.
    # The page for a clinician carries each row's own source and study instead.
    label = (panel_form.one_language(spec.get("label")) if key in on_demand else _t("radar.domain." + key))
    if key == "author_list":
        label = _t("panel.author_list")
    return {"status": "ok", "key": key, "label": label, "labels": _labels(key) if key not in on_demand else spec.get("label"),
            "catalogue_updated": meta.get("updated"), "source_tier": meta.get("source_tier"),
            "positions": positions, "genes": [{"gene": g, "positions": v} for g, v in sorted(by_gene.items())],
            "unreadable": unreadable,
            "counts": {"positions": len(positions), "genes": len(by_gene),
                       "signed_by_clinician": sum(1 for p in positions if p["signature"] == "clinician"),
                       "withheld_interpretations": sum(1 for p in positions if
                           (p.get("conclusion_basis") or {}).get("status") == "incomplete"),
                       "with_study": sum(1 for p in positions if p.get("study")),
                       "with_expectation": sum(1 for p in positions if p.get("expect"))},
            "disclaimer": DISCLAIMER()}
