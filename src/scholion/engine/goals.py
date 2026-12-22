"""Goal dashboards and proposed targets.

Reads the person's health_goals.json and the observation series behind each
goal; proposes targets from three sources (own best sustained period, clinical
guideline candidates, the person's explicit choice) and never writes any of
them -- a goal is accepted by the person or it does not exist.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from .. import core
from ..i18n import lang as _lang, plural as _plural, t as _t
from ..goal_basis import guard_goal_candidate
from ..goal_entities import goal_entities
from ._helpers import DISCLAIMER


def _goal_series(ref: str) -> List[Dict[str, Any]]:
    """Resolve a source of the SINGLE data model into a sorted series [{date,value}].

    ref of the form 'lab:<marker>' (labs.json markers[key].series) or
    'wear:<Metric>' (wearable_trends.json metrics[Metric] = {YYYY-MM: value}).
    That way the goal chart feeds on the project's LIVE data and not on a copy of its own.
    """
    return _goal_resolve(ref)[0]


#: Why a source resolved to nothing. A goal row whose «now» is a dash is a
#: sentence about the person — «no number for this» — and it was printed for
#: seven of thirteen rows for a month while every one of those series sat in the
#: file, because the reader below knew a shape the file had stopped being in. A
#: reason is what turns that dash back into a question somebody can answer.
_NO_SERIES, _SEVERAL_DEVICES, _EMPTY = "unknown_metric", "several_devices", "empty_series"
_NO_NOW = (_NO_SERIES, _SEVERAL_DEVICES, _EMPTY)


def _goal_resolve(ref: str) -> Tuple[List[Dict[str, Any]], Optional[str], Optional[str]]:
    """`(points, device, reason)` for one source reference.

    ref is `lab:<marker>`, `wear:<Metric>` or `wear:<device>:<Metric>`. Points
    are sorted `[{date, value}]`; `device` names the watch when there is one;
    `reason` is set only when the list came back empty, and says which of the
    three things went wrong rather than leaving a dash to mean all of them.
    """
    if not ref:
        return [], None, _NO_SERIES
    kind, _, key = ref.partition(":")
    pts: List[Dict[str, Any]] = []
    if kind in ("life", "metric") or (kind == "wear" and ":" not in key and (key == "BMI" or (core.wearable_metrics().get("metrics", {}).get(key) or {}).get("person_metric"))):
        from ..measurements import history, bmi_history
        resolved = bmi_history() if key in ("BMI", "bmi") else history(key)
        if resolved["series"]:
            latest = resolved["latest"]
            src = latest["measurement_source"] if latest else None
            return resolved["series"], (src if src != "recorded" else None), resolved["missing"]
        if kind in ("life", "metric"):
            return [], None, _EMPTY
    if kind == "lab":
        markers = core.labs().get("markers", {})
        if key not in markers:
            return [], None, _NO_SERIES
        for p in (markers[key] or {}).get("series", []) or []:
            if p.get("value") is not None and p.get("date"):
                pts.append({**p, "date": str(p["date"]), "value": float(p["value"])})
        return sorted(pts, key=lambda p: p["date"]), None, (None if pts else _EMPTY)
    if kind == "wear":
        return _wear_series(key)
    return [], None, _NO_SERIES


def _wear_series(key: str) -> Tuple[List[Dict[str, Any]], Optional[str], Optional[str]]:
    """A monthly series out of the wearables file, through its own accessor.

    The file keeps one block per device on purpose — two watches do not measure
    resting heart rate the same way — and this reader may not undo that. A
    metric that more than one device reports resolves to NOTHING unless the
    reference names which one (`wear:garmin:RestingHeartRate`): averaging them,
    or taking whichever sorts first, would draw a step on the month the second
    export was loaded and let a reader take it for a change in themselves.

    It goes through `wearables.series` rather than reaching into the dictionary,
    which is the whole repair: the shape moved to one block per device, this
    function kept the old one, and every wearable row of the goal table printed
    a dash for a month without anything failing or being logged.
    """
    from .. import wearables
    blocks = dict(wearables.series(core.wearable_trends()))
    dev, _, name = key.rpartition(":")
    if dev:
        block = blocks.get(dev)
        if not block or name not in (block.get("metrics") or {}):
            return [], None, _NO_SERIES
        found = {dev: block}
    else:
        found = {s: b for s, b in blocks.items() if name in (b.get("metrics") or {})}
    if not found:
        return [], None, _NO_SERIES
    if len(found) > 1:
        return [], None, _SEVERAL_DEVICES
    src, block = next(iter(found.items()))
    pts = [{"date": str(month), "value": float(v)}
           for month, v in ((block.get("metrics") or {}).get(name) or {}).items()
           if isinstance(v, (int, float))]
    return sorted(pts, key=lambda p: p["date"]), src, (None if pts else _EMPTY)


def _goal_lv(ref: str) -> Dict[str, Any]:
    """Series → {l:[dates], v:[values]} for Chart.js."""
    s = _goal_series(ref)
    return {"l": [p["date"] for p in s], "v": [p["value"] for p in s], "points": s}


def _goal_merge(ref_a: str, ref_b: str) -> Dict[str, Any]:
    """Two series on a common sorted date axis (gaps = null, spanGaps on the client)."""
    a, b = _goal_series(ref_a), _goal_series(ref_b)
    da = {p["date"]: p["value"] for p in a}
    db = {p["date"]: p["value"] for p in b}
    labels = sorted(set(da) | set(db))
    return {"l": labels,
            "a": [da.get(x) for x in labels],
            "b": [db.get(x) for x in labels]}


def _goal_num(v: Optional[float]) -> str:
    """Number → a string, with the decimal separator the OUTPUT LANGUAGE uses.

    The comma was hard-coded. On the English page it put «TSH 6,4» in the goal
    table three centimetres above a card reading «6.42» — the same value in two
    notations, which reads as two measurements. The interface has a rule for this
    already (a comma in Russian, a point in English); this function was outside it.
    """
    if v is None:
        return "—"
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    out = f"{v:.1f}"
    return out.replace(".", ",") if _lang() == "ru" else out


def _goal_now(source: str) -> Dict[str, Any]:
    """Current value(s) for the source(s), and what stands behind them.

    `'lab:a|lab:b'` → `a_last / b_last`, as before. What is new is everything
    around the string: the date the number carries, the device that measured it,
    and — when a part came back empty — the reason, so the row says «no series
    for this» or «two devices measure it» instead of a dash that means both.
    """
    parts, dates, devices, reasons = [], [], [], []
    for ref in source.split("|"):
        pts, dev, why = _goal_resolve(ref.strip())
        from ..measurements import current
        latest = current(pts) if not why else None
        parts.append(_goal_num(latest["value"]) if latest else "—")
        if latest:
            dates.append(latest["date"])
        if dev:
            devices.append(dev)
        if why:
            reasons.append(why)
    return {"text": " / ".join(parts),
            "date": max(dates) if dates else None,
            # One device across the parts of a row, or none: a row whose two
            # halves were measured by two different watches names neither,
            # because the sentence «measured by X» would be false for half of it.
            "device": devices[0] if len(set(devices)) == 1 and devices else None,
            "missing": reasons[0] if reasons and not any(p != "—" for p in parts) else None}


def _phenotype_rows(targets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """One measurement table with dated, source-specific annual series.

    Explicit quantity mappings join stored measurements to device metrics.
    Composite targets retain separate values/dates: they are not new indices.
    A device-specific target never substitutes another device's observations.
    """
    from datetime import date
    from .profile_view import metrics_summary
    today = date.today()
    try:
        edge = today.replace(year=today.year - 1)
    except ValueError:  # February 29 in a non-leap reference year
        edge = today.replace(year=today.year - 1, day=28)
    ms = metrics_summary()
    personal = {r["key"]: r for r in ms["metrics"]}
    catalogue = core.wearable_metrics().get("metrics") or {}
    covered = set()

    def component(ref):
        kind, _, name = ref.partition(":")
        info = catalogue.get(name, {}) if kind == "wear" else (core.labs().get("markers") or {}).get(name, {})
        points, device, reason = _goal_resolve(ref)
        unit = info.get("unit") or ""
        person_key = "bmi" if ref == "wear:BMI" else info.get("person_metric")
        if kind in ("life", "metric"):
            person_key = name
        row = personal.get(person_key) if person_key else None
        if row and reason != _SEVERAL_DEVICES:
            covered.add(person_key)
            unit = row.get("unit") or unit
            if row.get("origin") == "manual":
                points, device, reason = row["series"], None, None
                unit = row.get("unit") or unit
        if ref == "wear:BMI" and ms.get("bmi"):
            unit = "kg/m²"
        out = observation(ref, points, unit, device or ("lab" if kind == "lab" else "recorded"), reason)
        if kind == "lab" and points:
            from ..trend_qualification import reading_status
            latest = max(points, key=lambda p: str(p.get("date") or ""))
            out["reading_status"] = reading_status({**info, **latest})
        out["label"] = (core.marker_name({"key": name, "name": info.get("name")})
                        if kind == "lab" else info.get("name") or info.get("label") or name)
        if ref == "wear:BMI" and ms.get("bmi"):
            out.update(method=ms["bmi"]["method"], height_cm=ms["bmi"]["height_cm"])
        return out

    def observation(ref, points, unit, source, reason=None):
        numeric = [p for p in points if isinstance(p.get("value"), (int, float))
                   and not isinstance(p.get("value"), bool) and p.get("date")
                   and str(p["date"]) <= today.isoformat()]
        numeric.sort(key=lambda p: str(p["date"]))
        recent = [p for p in numeric if str(p["date"])[:7] >= edge.isoformat()[:7]
                  and str(p["date"])[:10] <= today.isoformat()
                  and (len(str(p["date"])) == 7 or str(p["date"])[:10] >= edge.isoformat())]
        from ..measurements import current
        latest = (current(numeric) or {}) if not reason else {}
        if latest.get("measurement_source"):
            source = latest["measurement_source"]
        aggregations = {p.get("aggregation") for p in recent if p.get("aggregation")}
        aggregation = "mixed" if len(aggregations) > 1 else next(iter(aggregations)) if aggregations else "monthly_mean" if ref.startswith("wear:") and source not in ("recorded", "lab", "derived") else "observation"
        delta = round(recent[-1]["value"] - recent[0]["value"], 2) if len(recent) > 1 else None
        if aggregation == "mixed" or len({p.get("measurement_source") for p in recent}) > 1:
            delta = None
        return {"ref": ref, "value": latest.get("value"), "date": latest.get("date"),
                "unit": unit, "unit_display": core.unit_label(unit), "source": source,
                "series_source": source, "missing": reason,
                "series": recent, "aggregation": aggregation, "year_delta": delta,
                "current_observation": latest, "series_record": latest.get("record"),
                "year_from": recent[0]["date"] if recent else None,
                "year_to": recent[-1]["date"] if recent else None}

    rows = [{"label": r.get("label") or "", "best": r.get("best") or "",
             "target": r.get("target") or "",
             "components": [component(ref.strip()) for ref in str(r.get("source") or "").split("|")]}
            for r in targets]
    for key, r in personal.items():
        if key not in covered:
            rows.append({"label": r["name"], "best": "", "target": "",
                         "components": [observation("metric:" + key, r["series"], r["unit"],
                                        r["device"]["source"] if r["origin"] == "device" and r["device"] else "recorded", r.get("missing"))]})
    return rows


@core.in_reading
def goal_dashboard() -> Dict[str, Any]:
    """Dashboard of the GOAL ("get the 2021–2022 shape back") on the project's SINGLE data model.

    The curated part (the wording, the anchor points, the reference values, the chart parameters)
    comes from profile/health_goals.json. The current values and all the series are LIVE from
    labs.json and wearable_trends.json (the same sources the rest of the application sees).
    """
    g = core.health_goals()
    entities = goal_entities()
    if not g or not g.get("targets"):
        return {"available": bool(entities), "disclaimer": DISCLAIMER(), "entities": entities,
                "targets": [], "phenotype": _phenotype_rows([]), "charts": {}, "message": _t("goal.not_set")}

    targets = []
    for t in g.get("targets", []):
        now = _goal_now(t.get("source", ""))
        targets.append({"label": t["label"], "now": now["text"],
                        "now_date": now["date"], "now_device": now["device"],
                        # Not a message key composed at the page — a token this
                        # module owns, turned into a sentence here, so that a
                        # reason nobody wrote a phrase for cannot reach a reader
                        # as ⟦goal.no_now.…⟧.
                        "now_missing": now["missing"],
                        "now_missing_text": (_t("goal.no_now." + now["missing"])
                                             if now["missing"] in _NO_NOW else None),
                        "best": t.get("best", ""), "target": t.get("target", "")})

    phenotype = _phenotype_rows(g.get("targets") or [])
    for target, row in zip(targets, phenotype):
        readings = row["components"]
        target["now"] = " / ".join(_goal_num(p["value"]) for p in readings)
        target["now_date"] = max((p["date"] for p in readings if p["date"]), default=None)
        devices = {p["source"] for p in readings} - {"lab", "recorded", "derived"}
        target["now_device"] = next(iter(devices)) if len(devices) == 1 else None
    ch = g.get("charts", {}) or {}
    charts: Dict[str, Any] = {}

    if "weight" in ch:
        c = ch["weight"]
        charts["weight"] = {**{k: c[k] for k in ("title", "cap", "band", "targets", "min", "max") if k in c},
                            **_goal_lv(c.get("source", ""))}
    if "bodycomp" in ch:
        c = ch["bodycomp"]
        m = _goal_merge(c.get("fat", ""), c.get("mus", ""))
        charts["bodycomp"] = {**{k: c[k] for k in ("title", "cap", "targets", "ymin", "ymax", "y2min", "y2max") if k in c},
                              "l": m["l"], "fat": m["a"], "mus": m["b"]}
    if "minis" in ch:
        minis = []
        for c in ch["minis"]:
            minis.append({**{k: c[k] for k in ("id", "title", "cap", "color", "tgt", "tlabel", "min", "max") if k in c},
                          **_goal_lv(c.get("source", ""))})
        charts["minis"] = minis
    for dual in ("fit", "la"):
        if dual in ch:
            c = ch[dual]
            m = _goal_merge(c.get("a", ""), c.get("b", ""))
            charts[dual] = {**{k: c[k] for k in ("title", "cap", "band", "targets", "ymin", "ymax",
                                                 "y2min", "y2max", "a_label", "b_label", "a_color", "b_color") if k in c},
                            "l": m["l"], "a": m["a"], "b": m["b"]}

    return {
        "available": True,
        "title": g.get("title") or _t("goal.title_default"),
        "headline": g.get("headline", ""),
        # The newest point on the board rather than the date of one of the files
        # behind it. It read the wearables file's own timestamp while half these
        # rows come from the laboratory, so a table carrying a draw from the 3rd
        # was headed «data as of the 23rd» of the month before. Every row states
        # its own date now; this is the latest of them, and nothing else.
        # Cut to the day: a lab point carries the hour it was drawn, and a heading
        # reading «data as of 2026-09-03T08:22» states a precision the board has not got.
        "as_of": (str(max((t["now_date"] for t in targets if t.get("now_date")), default="") or "")[:10]
                  or core.file_date(core.profile_dir() / "wearable_trends.json")
                  or g.get("_meta", {}).get("updated")),
        "peaks": g.get("peaks", []),
        "targets": targets,
        "phenotype": phenotype,
        "entities": entities,
        "charts": charts,
        "disclaimer": DISCLAIMER(),
    }


# ======================= proposing a goal, rather than shipping one ==========
# A goal used to arrive with the product: `health_goals.json` carried one
# person's targets, and every new profile opened under them. The mechanism was
# always general — a target, a reference point, a line on a chart — but the
# numbers in it belonged to whoever wrote the file.
#
# What replaces it is a PROPOSAL, and the whole design is in where a proposal may
# come from. There are exactly three honest sources and they are not
# interchangeable:
#
#   guideline      A clinical association published a target for this marker, for
#                  a named population, and it is quoted with its citation. The
#                  strongest source and the rarest: most markers have no such
#                  target, and for at least one — 25(OH)D — a society looked and
#                  withdrew the one it had.
#   personal_best  The best value this person has actually reached, taken from
#                  their own series. Not a recommendation from anybody; a
#                  statement that they have been there before, with the date and
#                  the number of readings behind it.
#   reference      The wall of the laboratory corridor. Weakest of the three and
#                  offered last, because «inside the range» is where most people
#                  already are and is not an aim.
#
# The rule the rest of the project runs on applies here too: a value is
# inseparable from its evidential status. So every candidate carries where it
# came from, and the proposal says which one it chose and what it assumed.

_GOAL_MIN_POINTS = 3          # fewer than three readings is not a trend


_GOAL_MIN_SPAN_MONTHS = 6     # nor is three readings inside one week


_GOAL_MIN_GAIN = 0.05         # a «best» within 5 % of now is not a goal, it is noise


def _months_between(a: str, b: str) -> Optional[int]:
    """Whole months between two 'YYYY-MM…' stamps. Dates here are never times.

    None when either stamp does not read as one. It used to be 0, and 0 printed
    as «every reading falls inside six months» — a statement about the person's
    own readings made from a date nobody could read.
    """
    try:
        ya, ma = int(a[:4]), int(a[5:7] or 1)
        yb, mb = int(b[:4]), int(b[5:7] or 1)
        return abs((yb - ya) * 12 + (mb - ma))
    except (TypeError, ValueError):
        return None


def _marker_direction(spec: Dict[str, Any], now: Optional[Dict[str, Any]]) -> str:
    """Which way is better — for THIS marker and THIS person, right now.

    The first version asked only the catalogue and answered «unknown» for every
    marker with two bounds, which is most of them: ferritin, B12, glucose,
    creatinine. Those are exactly the markers a goal is worth setting for, so the
    proposer skipped the interesting half of the profile.

    The mistake was treating direction as a property of the marker in the
    abstract. Ferritin has no direction in the abstract — it can be too low and
    too high. It has a very definite one for somebody sitting at 13 against a
    floor of 20, and that is not a guess, it is where they are.

    So: the catalogue wins where it states a direction, a single bound implies
    one, and otherwise the person's own position against their corridor decides.
    Inside the corridor there is genuinely no direction, and the answer is
    «inside» — not «unknown», because those call for different sentences.
    """
    d = (spec or {}).get("direction")
    if d in ("higher_better", "lower_better"):
        return d
    lo, hi = (spec or {}).get("ref_low"), (spec or {}).get("ref_high")
    if hi is not None and lo is None:
        return "lower_better"
    if lo is not None and hi is None:
        return "higher_better"
    if lo is not None and hi is not None and now is not None:
        if now["value"] < lo:
            return "higher_better"
        if now["value"] > hi:
            return "lower_better"
        return "inside"
    return "unknown"


def _meets(value: float, comparator: str, target: float) -> bool:
    return {"<": value < target, "<=": value <= target,
            ">": value > target, ">=": value >= target}.get(comparator, False)


def _best_of(series: List[Dict[str, Any]], direction: str) -> Optional[Dict[str, Any]]:
    if not series or direction not in ("higher_better", "lower_better"):
        return None
    pick = max if direction == "higher_better" else min
    return pick(series, key=lambda p: p["value"])


def _guideline_candidate(key: str, unit: str) -> Optional[Dict[str, Any]]:
    """The published target for this marker, or the published refusal to set one."""
    entry = (core.goal_targets().get("targets") or {}).get(key)
    if not entry:
        return None
    src = entry.get("source") or {}
    base = {"source": "guideline", "unit": entry.get("unit"), "observation_unit": unit,
            "citation": {k: src.get(k) for k in ("body", "document", "year", "url") if src.get(k)},
            "quote": src.get("quote"), "note": entry.get("note")}
    # A society that looked and declined. Carried as a candidate with no number,
    # because the absence is the finding and hiding it would let the personal-best
    # route quietly invent the target the society refused to write.
    if entry.get("no_target"):
        return guard_goal_candidate(entry, {**base, "no_target": True,
                "why": _t("goalgen.why.no_target", body=src.get("body", "")),
                "still_matters_when": entry.get("still_matters_when")})
    # Risk stratification is not computed here. Keep the old numerical candidate
    # only as a diagnostic; the guard refuses the assumed category as a target.
    if entry.get("by_category"):
        cats = entry["by_category"]
        default = entry.get("default_category")
        chosen = next((c for c in cats if c["category"] == default), cats[0])
        return guard_goal_candidate(entry, {**base, "comparator": chosen["comparator"], "value": chosen["value"],
                "assumed": {"field": entry.get("depends_on"), "value": chosen["category"],
                            "note": entry.get("default_note")},
                "alternatives": [{"category": c["category"], "comparator": c["comparator"],
                                  "value": c["value"], "and_also": c.get("and_also")} for c in cats],
                "cannot_be_decided_here": entry.get("cannot_be_decided_here"),
                "why": _t("goalgen.why.guideline", body=src.get("body", ""),
                          year=src.get("year", ""))})
    if entry.get("value") is None:
        return None
    out = {**base, "comparator": entry.get("comparator", "<"), "value": entry["value"],
           "why": _t("goalgen.why.guideline", body=src.get("body", ""), year=src.get("year", ""))}
    # A target written for people with a condition is not a target for people
    # without it. Where the profile cannot confirm the condition, the candidate is
    # still offered — but marked, so it is never chosen silently.
    aw = entry.get("applies_when") or {}
    if aw.get("has_condition"):
        out["applies_when"] = aw["has_condition"]
        out["why"] = _t("goalgen.why.guideline_conditional", body=src.get("body", ""),
                        year=src.get("year", ""), condition=aw["has_condition"])
    return guard_goal_candidate(entry, out)


def suggest_goal_targets(marker_keys: Optional[List[str]] = None) -> Dict[str, Any]:
    """Propose a target for each marker there is enough evidence to propose one for.

    Returns proposals, and — as importantly — the markers it declined to propose
    for and the reason. A list of five suggestions with no account of the forty it
    passed over reads as «these are the five that matter», which is a different
    and false claim.
    """
    labs = core.labs().get("markers", {}) or {}
    cat = {m["key"]: m for m in core.marker_catalog()}
    known = core.lab_markers().get("markers", {}) or {}
    keys = marker_keys or sorted(labs.keys())
    proposals: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []
    already_met: List[Dict[str, Any]] = []

    for key in keys:
        m = labs.get(key) or {}
        # The catalogue for the label and the corridor, the dictionary for the
        # direction — the profile does not record which way is better.
        spec = {**(known.get(key) or {}), **(cat.get(key) or {}),
                **{k: m[k] for k in ("unit", "ref_low", "ref_high", "direction") if k in m}}
        name = m.get("name") or (cat.get(key) or {}).get("name") or key
        unit = m.get("unit") or (cat.get(key) or {}).get("unit") or ""
        series = sorted([{"date": str(p["date"]), "value": float(p["value"]), "censored": p.get('censored')}
                         for p in (m.get("series") or []) if p.get("value") is not None
                         and p.get("date")], key=lambda p: p["date"])
        now = series[-1] if series else None
        direction = _marker_direction(spec, now)

        candidates = []
        g = _guideline_candidate(key, unit)
        if g:
            candidates.append(g)

        # --- the person's own best -------------------------------------------
        span = _months_between(series[0]["date"], series[-1]["date"]) if len(series) > 1 else 0
        best = _best_of([p for p in series if not p.get('censored')], direction)
        if best is None:
            pb_reason = ("no_direction" if direction == "unknown" else "no_series")
        elif len(series) < _GOAL_MIN_POINTS:
            pb_reason = "too_few_points"
        elif span is None:
            pb_reason = "dates_unreadable"
        elif span < _GOAL_MIN_SPAN_MONTHS:
            pb_reason = "too_short_a_window"
        elif now and now["value"] and abs(best["value"] - now["value"]) / abs(now["value"]) < _GOAL_MIN_GAIN:
            pb_reason = "already_there"
        else:
            pb_reason = None
        if pb_reason is None and best is not None:
            candidates.append({
                "source": "personal_best",
                "proposal_status": "observation",
                "comparator": ">=" if direction == "higher_better" else "<=",
                "value": best["value"], "unit": unit,
                "observed": {"date": best["date"], "n": len(series),
                             "from": series[0]["date"], "to": series[-1]["date"],
                             "span_months": span},
                # Deliberately not «what you should reach» — «where you have been».
                # Nobody recommended this number; the person's own body produced it.
                "why": _t("goalgen.why.personal_best", date=best["date"],
                          readings=_plural(len(series), "count.readings"),
                          months=span),
            })

        # --- the wall of the corridor ----------------------------------------
        lo, hi = spec.get("ref_low"), spec.get("ref_high")
        if direction == "lower_better" and hi is not None:
            candidates.append({"source": "reference", "proposal_status": "observation", "comparator": "<", "value": hi,
                               "unit": unit, "why": _t("goalgen.why.reference")})
        elif direction == "higher_better" and lo is not None:
            candidates.append({"source": "reference", "proposal_status": "observation", "comparator": ">=", "value": lo,
                               "unit": unit, "why": _t("goalgen.why.reference")})

        usable = [c for c in candidates if c.get('proposal_status') == 'held'
                  and not c.get("no_target") and c.get("value") is not None]
        # A target the person already meets is not a goal. Saying «aim for ALT
        # under 33» to somebody at 19 spends their attention on a problem they do
        # not have, and a screen of such lines makes the two that matter invisible.
        # They are not thrown away — they go to `already_met`, which is a different
        # and true statement: there is nothing to reach here, only to hold.
        reachable = [c for c in usable
                     if not (now and _meets(now["value"], c["comparator"], c["value"]))]
        # A target written for people with a condition is not chosen on a condition
        # nobody confirmed. It stays visible as an alternative, and is offered as
        # THE proposal only where the profile can say the condition applies.
        auto = [c for c in reachable if not c.get("applies_when")]

        if now and now.get('censored'):
            skipped.append({'key': key, 'name': name, 'reason': 'censored', 'candidates': candidates})
            continue
        if not usable:
            skipped.append({"key": key, "name": name,
                            "reason": ("target_basis" if any(c.get('proposal_status') == 'withheld' for c in candidates)
                                       else "observation_only" if any(c.get('proposal_status') == 'observation' for c in candidates)
                                       else "society_withdrew_the_target"
                                       if any(c.get("no_target") for c in candidates)
                                       else ("inside_the_corridor" if direction == "inside"
                                             else (pb_reason or "nothing_to_go_on"))),
                            "candidates": candidates})
            continue
        if not auto:
            already_met.append({"key": key, "name": name, "unit": unit, "now": now,
                                "met": [{"source": c["source"], "comparator": c["comparator"],
                                         "value": c["value"], "why": c.get("why")}
                                        for c in usable
                                        if now and _meets(now["value"], c["comparator"], c["value"])],
                                "candidates": candidates})
            continue

        order = {"guideline": 0, "personal_best": 1, "reference": 2}
        auto.sort(key=lambda c: order.get(c["source"], 9))
        chosen = auto[0]
        # Where a society looked at this marker and declined to set a target, that
        # refusal travels with whatever else is proposed. Otherwise the corridor
        # quietly supplies the number the society refused to write, and the reader
        # cannot tell the two apart.
        withdrawn = next((c for c in candidates if c.get("no_target")), None)
        proposals.append({
            "key": key, "name": name, "unit": unit, "direction": direction,
            "caveat": (" ".join(x for x in (withdrawn.get("why"), withdrawn.get("note")) if x)
                       if withdrawn else None),
            "now": now, "proposed": chosen["source"],
            "target": {"comparator": chosen["comparator"], "value": chosen["value"]},
            "candidates": candidates,
            "reached_before": bool(best and now and (
                best["value"] >= chosen["value"] if direction == "higher_better"
                else best["value"] <= chosen["value"])),
        })

    return {"status": "ok", "proposals": proposals, "skipped": skipped,
            "already_met": already_met, "count": len(proposals),
            "unresolved_count": sum(any(c.get('proposal_status') == 'withheld' for c in s['candidates']) for s in skipped),
            "how_to_read": _t("goalgen.how_to_read"),
            "disclaimer": DISCLAIMER()}
