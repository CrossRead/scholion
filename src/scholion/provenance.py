"""provenance.py — the REVERSE check: every profile data point → its source report.

Why a separate module. `reconcile` goes one way: «it is in the PDF → is it in the
profile». That direction catches LOSSES. But it is inherently blind to the opposite
class of defects — a point that IS in the profile while no report holds it: a typo
during manual entry, a value from someone else's date, a «derived index» that does not
follow from its own components. The live case the module was written for: a HOMA-IR
index stored for a month where the profile holds insulin but no glucose at all — no
report contains that number, and recomputing it gives a value several times larger.

Verdict classes for each point:
  form        — the value was found in a report from the same month (provenance exists);
  alt_form    — a report for this marker/month exists, but the value comes from a
                DIFFERENT method of the same draw (LC-MS vs CLIA) and the marker has
                prefer_form set — legitimate;
  derived_ok  — the derived index agrees with its components in the profile;
  derived_bad — 🔴 the derived index CONTRADICTS the components — a data defect;
  derived_orphan — 🔴 a derived index that is in no report and cannot be recomputed
                (the components are not in the profile) — the point hangs in the air;
  conflict    — 🔴 a report for this marker/month exists, the value differs, and there
                is no «second method» explanation;
  manual      — legacy key for an unresolved report link. The index cannot establish
                how the result entered the profile.

Writes nothing to labs.json. Run with:
  python -m scholion provenance [--refresh] [--marker KEY] [--json]
"""
from __future__ import annotations
import json
from typing import Any, Dict, List, Optional

from . import core
from .i18n import t as _t

# --- derived indices: how they are computed from other points of THE SAME month ---
# `expr` holds a catalogue KEY, not the formula itself: the formula is printed into the
# report next to the numbers, and it names the markers in the reader's language.
# strict=True  → a discrepancy counts as a defect (the index definition is universal);
# strict=False → for reference only (the lab may have used a direct method).
def _ratio(num: str, den: str, expr: str) -> Dict[str, Any]:
    """A plain ratio of two markers of the same unit."""
    return {"needs": [num, den], "fn": lambda v: v[num] / v[den],
            "expr": expr, "tol": 0.10, "strict": False}


DERIVED: Dict[str, Dict[str, Any]] = {
    "homa_ir": {
        "needs": ["insulin", "glucose"],
        "fn": lambda v: v["insulin"] * v["glucose"] / 22.5,
        "expr": "provenance.expr.homa_ir", "tol": 0.12, "strict": True},
    "atherogenic_index": {
        "needs": ["cholesterol_total", "hdl"],
        "fn": lambda v: (v["cholesterol_total"] - v["hdl"]) / v["hdl"],
        "expr": "provenance.expr.atherogenic_index", "tol": 0.10, "strict": True},
    "free_androgen_index": {
        "needs": ["testosterone", "shbg"],
        "fn": lambda v: v["testosterone"] / v["shbg"] * 100.0,
        "expr": "provenance.expr.free_androgen_index", "tol": 0.10, "strict": True},
    # `total_protein`, the key the base has. Until 0.5.4 this said `protein_total`,
    # a key nothing ever stores, so the index was never recomputed and a printed
    # A/G ratio could not be checked against its own components.
    "ag_ratio": {
        "needs": ["albumin", "total_protein"],
        "fn": lambda v: v["albumin"] / (v["total_protein"] - v["albumin"]),
        "expr": "provenance.expr.ag_ratio", "tol": 0.10, "strict": True},
    "non_hdl": {
        "needs": ["cholesterol_total", "hdl"],
        "fn": lambda v: v["cholesterol_total"] - v["hdl"],
        "expr": "provenance.expr.non_hdl", "tol": 0.05, "strict": True},
    "ldl": {
        "needs": ["cholesterol_total", "hdl", "triglycerides"],
        "fn": lambda v: v["cholesterol_total"] - v["hdl"] - v["triglycerides"] / 2.2,
        "expr": "provenance.expr.ldl", "tol": 0.15, "strict": False,
        "skip_if": lambda v: v["triglycerides"] >= 4.5},
    # The amino acid panel read as a picture (task 200, stage C; task 68). A
    # laboratory that prints a ratio is checked against its own components; one
    # that does not gets the ratio computed. None of these is strict: a
    # laboratory may round its components before dividing.
    "aa_ratio_phe_tyr": _ratio("aa_phenylalanine", "aa_tyrosine", "provenance.expr.aa_ratio_phe_tyr"),
    "aa_ratio_hyp_pro": _ratio("aa_hydroxyproline", "aa_proline", "provenance.expr.aa_ratio_hyp_pro"),
    "aa_ratio_gly_ser": _ratio("aa_glycine", "aa_serine", "provenance.expr.aa_ratio_gly_ser"),
    "aa_ratio_gln_glu": _ratio("aa_glutamine", "aa_glutamate", "provenance.expr.aa_ratio_gln_glu"),
    "aa_ratio_glu_gln": _ratio("aa_glutamate", "aa_glutamine", "provenance.expr.aa_ratio_glu_gln"),
    "aa_ratio_met_hcy": _ratio("aa_methionine", "homocysteine", "provenance.expr.aa_ratio_met_hcy"),
    "aa_ratio_aaba_leu": _ratio("aa_aaba", "aa_leucine", "provenance.expr.aa_ratio_aaba_leu"),
    "aa_ratio_kyn_trp": _ratio("kynurenine", "aa_tryptophan", "provenance.expr.aa_ratio_kyn_trp"),
    "aa_fischer_ratio": {
        "needs": ["aa_leucine", "aa_isoleucine", "valine", "aa_phenylalanine", "aa_tyrosine"],
        "fn": lambda v: (v["aa_leucine"] + v["aa_isoleucine"] + v["valine"])
        / (v["aa_phenylalanine"] + v["aa_tyrosine"]),
        "expr": "provenance.expr.aa_fischer_ratio", "tol": 0.10, "strict": False},
    # Tryptophan against the large neutral amino acids competing with it for the
    # carrier into the brain — the author's denominator (23.09.2026), the classic
    # one of Fernstrom and Wurtman: leucine, isoleucine, valine, phenylalanine,
    # tyrosine. A value only; no corridor is carried for it.
    "aa_ratio_trp_lnaa": {
        "needs": ["aa_tryptophan", "aa_leucine", "aa_isoleucine", "valine", "aa_phenylalanine", "aa_tyrosine"],
        "fn": lambda v: v["aa_tryptophan"] / (v["aa_leucine"] + v["aa_isoleucine"] + v["valine"]
                                             + v["aa_phenylalanine"] + v["aa_tyrosine"]),
        "expr": "provenance.expr.aa_ratio_trp_lnaa", "tol": 0.10, "strict": False},
    # Urea in mmol/L over creatinine in µmol/L, brought to mmol/L.
    "urea_creatinine_ratio": {
        "needs": ["urea", "creatinine"],
        "fn": lambda v: v["urea"] / (v["creatinine"] / 1000.0),
        "expr": "provenance.expr.urea_creatinine_ratio", "tol": 0.10, "strict": False},
    # Task 200, decision 10: the urine half is declared, never invented. These
    # three compute only when a urine amino acid panel has been taken; until
    # then they say what is missing.
    "urine_cystine_creatinine_ratio": {
        "needs": ["urine_aa_cystine", "urine_creatinine"],
        "fn": lambda v: v["urine_aa_cystine"] / v["urine_creatinine"] * 1000.0,
        "expr": "provenance.expr.urine_cystine_creatinine_ratio", "tol": 0.10, "strict": False},
    "urine_plasma_cystine_ratio": {
        "needs": ["urine_aa_cystine", "aa_cystine"],
        "fn": lambda v: v["urine_aa_cystine"] / v["aa_cystine"],
        "expr": "provenance.expr.urine_plasma_cystine_ratio", "tol": 0.10, "strict": False},
    "urine_plasma_lysine_ratio": {
        "needs": ["urine_aa_lysine", "aa_lysine"],
        "fn": lambda v: v["urine_aa_lysine"] / v["aa_lysine"],
        "expr": "provenance.expr.urine_plasma_lysine_ratio", "tol": 0.10, "strict": False},
    "omega6_omega3_ratio": {
        "needs": ["omega6", "omega3"],
        "fn": lambda v: v["omega6"] / v["omega3"],
        "expr": "provenance.expr.omega6_omega3_ratio", "tol": 0.10, "strict": False},
}


def _rec_same_draw(a: str, b: str) -> bool:
    from .reconcile import same_draw
    return same_draw(a, b)


def _close(a: float, b: float, tol: float = 0.02) -> bool:
    return abs(a - b) <= max(0.05, abs(b) * tol)


def _load_coverage(refresh: bool, lab_dir: Optional[str]) -> Dict[str, Any]:
    # Same path as `reconcile` writes — built from the profile, not from the code.
    p = core.profile_dir() / "labs_coverage.json"
    if refresh or not p.exists():
        from . import reconcile as _rec
        _rec.reconcile(lab_dir)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8")).get("coverage", {})


def _sources(cov, key, date):
    slot = cov.get(key, {}).get(str(date)[:7]) or {}
    return [s for s in slot.get("sources") or ([slot] if slot else [])
            if not s.get("draw_date") or _rec_same_draw(str(s["draw_date"]), str(date))]


def _components(labs, cov, key, point, needs, citations):
    """Resolve a single compatible draw, independently of series iteration order."""
    stamp = str(point["date"])
    chosen = {key: point}
    for name in needs:
        rows = [p for p in labs.get(name, {}).get("series", [])
                if p.get("date") and _rec_same_draw(str(p["date"]), stamp)
                and isinstance(p.get("value"), (float, int))]
        if len(rows) == 1:
            chosen[name] = rows[0]
    points = list(chosen.values())
    finest = max((str(p["date"]) for p in points), key=len)
    if any(p.get("censored") or not finest.startswith(str(p["date"])) for p in points):
        return {}
    for field in ("subject", "sample_id", "draw_id", "form_id"):
        if len({p[field] for p in points if p.get(field)}) > 1:
            return {}
    # A shared clock time alone cannot join two panels. When both sides
    # have indexed witnesses, require a common document and section.
    common = None
    for name, row in chosen.items():
        citation = citations.check(name, row, labs[name].get("unit"))
        if citation is not None and "value" not in citation:
            return {}
        sources = [citation] if citation else _sources(cov, name, finest)
        witnesses = {(s["file"], str(s.get("section", ""))) for s in sources
                     if s.get("file") and s.get("value") is not None
                     and _close(float(s["value"]), float(row["value"]))}
        if witnesses:
            common = witnesses if common is None else common & witnesses
            if not common:
                return {}
    return {n: float(chosen[n]["value"]) for n in needs if n in chosen}


def audit(refresh: bool = False, lab_dir: Optional[str] = None,
          marker: Optional[str] = None) -> Dict[str, Any]:
    labs = core.labs().get("markers", {})
    if not labs:
        return {"ok": False, "error": _t("provenance.no_labs")}
    cov = _load_coverage(refresh, lab_dir)
    from .reconcile import CitedForms
    if not cov and not any(isinstance(p.get("source_record"), dict) and p["source_record"].get("source_sha256")
                           for series in labs.values() for p in series.get("series", [])):
        return {"ok": False, "error": _t("provenance.no_coverage")}
    dictionary = core.lab_markers().get("markers", {})

    citations = CitedForms(lab_dir, dictionary)
    points: List[Dict[str, Any]] = []
    for k, m in sorted(labs.items()):
        if marker and k != marker:
            continue
        prefer = [x.lower() for x in core.marker_rules(dictionary.get(k, {}), "prefer_form")]
        for pt in m.get("series", []):
            ym, val = pt.get("date"), pt.get("value")
            if ym is None or not isinstance(val, (int, float)):
                continue
            rec: Dict[str, Any] = {"marker": k, "date": ym, "value": val,
                                   "unit": m.get("unit"), "verdict": "", "detail": ""}
            # The coverage is kept by month; a point may carry the day or the clock
            # time. Look the month up, then keep only the sources of THIS draw —
            # every stamped point used to miss its month slot and read as «manual».
            srcs = _sources(cov, k, ym)
            citation = citations.check(k, pt, m.get("unit"))
            if citation is not None:
                from .lab_cells import review, explain
                rec["verification"] = review(k, pt, citation)["verification"]
                rec["source_check"] = ("measurement" if "value" in citation else
                                       "file_only" if citation else "unverified")
                # A stale index or a nearby rounded value cannot validate a citation.
                hit = citation if "value" in citation else None
                srcs = [s for s in srcs if s.get("value") != val]
            else:
                hit = next((s for s in srcs if s.get("value") is not None
                            and s.get("censored") == pt.get("censored")
                            and _close(float(s["value"]), float(val))), None)
            if hit:
                rec["verdict"] = "form"
                rec["detail"] = hit.get("file", "")
                rec["form"] = hit.get("form", "")
            elif srcs:
                other = ", ".join(f"{s.get('value')} [{s.get('form','—')}]" for s in srcs)
                if prefer:
                    rec["verdict"] = "alt_form"
                    rec["detail"] = _t("provenance.alt_form", values=other,
                                       prefer='/'.join(prefer))
                else:
                    rec["verdict"] = "conflict"
                    rec["detail"] = _t("provenance.conflict", values=other, value=val)
            else:
                rec["verdict"] = "manual"
                rec["detail"] = _t("provenance.file_only" if citation else "provenance.no_form")

            # derived indices are checked ALWAYS — even if the value is printed in a report:
            # a printed index is not an independent measurement (see Step 0.6 item 11).
            d = DERIVED.get(k)
            if d:
                comp = _components(labs, cov, k, pt, d["needs"], citations)
                if len(comp) == len(d["needs"]):
                    try:
                        exp = None if d.get("skip_if") and d["skip_if"](comp) else d["fn"](comp)
                    except ZeroDivisionError:
                        exp = None
                    if exp is None:
                        rec["derived"] = _t("provenance.derived_skipped")
                    else:
                        okd = _close(float(val), exp, d["tol"])
                        rec["derived"] = (f"{_t(d['expr'])} = {exp:.2f} "
                                          f"({', '.join(f'{n}={comp[n]}' for n in d['needs'])})")
                        if okd:
                            if rec["verdict"] in ("manual", "form"):
                                rec["verdict"] = "derived_ok"
                        elif d["strict"]:
                            rec["verdict"] = "derived_bad"
                            rec["detail"] = _t("provenance.derived_mismatch", value=val,
                                               expected=f"{exp:.2f}", expr=_t(d["expr"]))
                else:
                    miss = [n for n in d["needs"] if n not in comp]
                    rec["derived"] = _t("provenance.derived_nothing", missing=', '.join(miss))
                    # A derived index that is in no report at all and that cannot be
                    # recomputed hangs in the air. This is not «manual entry», it is a
                    # point with no grounds whatsoever: a separate, stricter class.
                    if rec["verdict"] == "manual" and not citation:
                        rec["verdict"] = "derived_orphan"
                        present = [n for n in d["needs"] if n in comp]
                        rec["detail"] = (_t("provenance.derived_orphan", missing=', '.join(miss))
                                         + (_t("provenance.derived_orphan_partial",
                                               present=', '.join(present)) if present else ""))
            if citation and citation.get("ordered_results"):
                rec["verdict"] = "conflict"
                rec["detail"] = citation["file"]
            if citation is not None and rec["verification"]["reason"]:
                rec["detail"] += " · " + explain(rec["verification"])
            points.append(rec)

    order = ["derived_bad", "derived_orphan", "conflict", "manual", "alt_form", "derived_ok", "form"]
    counts = {v: sum(1 for p in points if p["verdict"] == v) for v in order}
    return {"ok": True, "total": len(points), "counts": counts, "points": points,
            "defects": [p for p in points if p["verdict"] in ("derived_bad", "derived_orphan", "conflict")],
            "unverified": [p for p in points if p["verdict"] == "manual"]}


def format_report(res: Dict[str, Any]) -> str:
    if not res.get("ok"):
        return "⚠️ " + str(res.get("error", ""))
    c, t = res["counts"], res["total"]
    out = [_t("provenance.title"),
           _t("provenance.total", n=t),
           "",
           _t("provenance.count_form", n=c["form"]),
           _t("provenance.count_alt_form", n=c["alt_form"]),
           _t("provenance.count_derived_ok", n=c["derived_ok"]),
           _t("provenance.count_manual", n=c["manual"]),
           _t("provenance.count_conflict", n=c["conflict"]),
           _t("provenance.count_derived_bad", n=c["derived_bad"]),
           _t("provenance.count_derived_orphan", n=c["derived_orphan"]),
           ""]
    if res["defects"]:
        out.append(_t("provenance.defects_header"))
        for p in res["defects"]:
            out.append(f"- **{p['marker']} {p['date']} = {p['value']}** — {p['detail']}")
        out.append("")
    if res["unverified"]:
        out.append(_t("provenance.unverified_header", n=len(res["unverified"])))
        by_m: Dict[str, List[str]] = {}
        for p in res["unverified"]:
            note = f" ({p['detail']})" if p.get("source_check") == "file_only" else ""
            by_m.setdefault(p["marker"], []).append(p["date"] + note)
        for k in sorted(by_m):
            out.append(f"- {k}: {', '.join(sorted(by_m[k]))}")
    return "\n".join(out)
