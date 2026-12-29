"""System-level descriptions of recorded changes, targets and treatment timing."""
from __future__ import annotations

from datetime import date, timedelta
import re
from statistics import median

from . import core
from .i18n import t, lang
from .trend_qualification import comparable_observations, observation_day, _number


def _num(value: float) -> str:
    text = f"{value:.3g}"
    return text.replace(".", ",") if lang() == "ru" else text


def _valid_bounds(low, high):
    return (any(_number(v) for v in (low, high))
            and all(v is None or _number(v) for v in (low, high))
            and (low is None or high is None or low <= high))


def _desirable_band(point):
    """Use an explicitly desirable category on a verified laboratory scale."""
    proof = point.get("verification") or {}
    if proof.get("measurement") is not True or proof.get("reference") != "category":
        return None
    table = point.get("reference_table") or []
    labels = {"желательный уровень", "оптимальный уровень", "desirable", "desirable level",
              "optimal", "optimal level"}
    desired = [r for r in table if isinstance(r, dict) and
               " ".join(str(r.get("label") or "").casefold().split()) in labels]
    if len(table) < 2 or len(desired) != 1:
        return None
    band = desired[0]
    low, high, relation = band.get("ref_low"), band.get("ref_high"), band.get("relation")
    if not _valid_bounds(low, high) or relation not in ("<", "<=", "≤", ">", ">=", "≥", "range"):
        return None
    return low, high, relation


def _point_bounds(point, row):
    band = _desirable_band(point)
    if band is not None:
        return "category", band
    if point.get("reference_withheld"):
        return None
    # A newer form's range never completes a partially specified older range.
    if "ref_low" in point or "ref_high" in point:
        low, high = point.get("ref_low"), point.get("ref_high")
    elif not row.get("reference_withheld"):
        low, high = row.get("ref_low"), row.get("ref_high")
    else:
        return None
    if not _valid_bounds(low, high):
        return None
    return "reference", (low, high, point.get("ref_relation") or row.get("ref_relation") or "range")


def _against_bounds(change, bounds):
    low, high, relation = bounds

    def distance(value):
        return max(low - value if low is not None else 0, value - high if high is not None else 0, 0)

    def side(value):
        if not _number(value):
            return None
        if high is not None and (value > high or value == high and relation == "<"):
            return "above"
        if low is not None and (value < low or value == low and relation == ">"):
            return "below"
        return "within"

    a, b = distance(change["before"]), distance(change["after"])
    status = ("toward" if b < a else "away" if b > a else
              "within" if side(change["before"]) == side(change["after"]) == "within" else "unchanged")
    latest = change.get("latest", {}).get("value")
    return {"status": status, "latest_side": side(latest),
            "latest_reversal": _number(latest) and status == "toward" and distance(latest) > b}


def assess_direction(change: dict, row: dict, points: list[dict]) -> dict:
    """Interpret movement against documented targets, intervals or desirable categories.

    A numerical movement can be favourable with respect to a reference without
    establishing clinical improvement or response to treatment.
    """
    if any(p.get("comparison_issue") or p.get("trend_withheld") or
           (p.get("verification") or {}).get("measurement") is False for p in points):
        return {"status": "unclassified", "basis": "measurement_unverified"}
    target = row.get("clinician_target") or row.get("target") or {}
    if isinstance(target, dict) and any(_number(target.get(k)) for k in ("low", "high", "value")):
        if target.get("unit") and core.unit_identity(target["unit"]) != core.unit_identity(row.get("unit") or ""):
            return {"status": "unclassified", "basis": "unit_conflict"}
        low, high = target.get("low"), target.get("high")
        if _number(target.get("value")):
            low = high = target["value"]
        if not _valid_bounds(low, high):
            return {"status": "unclassified", "basis": "invalid_bounds"}
        basis, bounds = "target", [(low, high, "range")]
    else:
        references = [_point_bounds(p, row) for p in points]
        if not references or any(r is None for r in references):
            reason = "category_unsupported" if any((p.get("verification") or {}).get("reference") == "category"
                                                   for p in points) else "no_target"
            return {"status": "unclassified", "basis": reason}
        kinds = {r[0] for r in references if r is not None}
        if len(kinds) != 1:
            return {"status": "unclassified", "basis": "reference_changed"}
        basis = next(iter(kinds))
        bounds = list(dict.fromkeys(r[1] for r in references if r is not None))
    results = [_against_bounds(change, bound) for bound in bounds]
    if len({r["status"] for r in results}) != 1:
        return {"status": "unclassified", "basis": "reference_changed"}
    sides = {r["latest_side"] for r in results}
    side = next(iter(sides)) if len(sides) == 1 else None
    low, high = bounds[0][:2] if len(bounds) == 1 else (None, None)
    return {"status": results[0]["status"], "basis": basis, "low": low, "high": high,
            "reference_bounds": [{"low": lo, "high": hi, "relation": relation} for lo, hi, relation in bounds],
            "latest_side": side, "latest_outside": side in ("above", "below"),
            "latest_reversal": all(r["latest_reversal"] for r in results),
            "variable_bounds": len(bounds) > 1}


def assessment_text(assessment: dict) -> str:
    status = assessment["status"]
    basis = assessment["basis"]
    if status == "unclassified":
        return t("insight.direction.reason." + basis)
    label = t("insight.basis." + basis)
    if assessment.get("variable_bounds"):
        label = t("insight.basis.consensus", basis=label)
    elif status in ("toward", "away"):
        return t("insight.direction." + status + "." + basis)
    return t("insight.direction." + status, basis=label)


def latest_text(assessment: dict) -> str:
    side = assessment.get("latest_side")
    if not assessment.get("latest_outside"):
        return ""
    return t("insight.latest_" + side) if side in ("above", "below") else t("insight.latest_outside")


@core.memo_in_reading
def _active_medication_links() -> list:
    """Classify a regimen once for all highlights in this reading."""
    from .engine.system_panels import medication_system_context
    return [(med, medication_system_context(med))
            for med in core.medications_json().get("medications") or []
            if core.is_active_medication(med)]


def _responses(system: str, events: list[dict]) -> list[dict]:
    """An explicit monitored marker can support a temporal comparison, not causation."""
    # Reuse the year's exact observations already present in the feed.
    series: dict[str, dict[str, dict]] = {}
    for e in events:
        for f in e["facts"]:
            if f.get("record") == "labs.json":
                series.setdefault(f["key"], {})[f["date"]] = f
    results = []
    mapped = [(med, links) for med, links in _active_medication_links() if system in links["systems"]]
    for med, links in mapped:
        start = observation_day(med.get("start_date"))
        plans = med.get("monitoring_schedule") or []
        keys: list[str] = [p["marker"] for p in plans if isinstance(p, dict) and isinstance(p.get("marker"), str)] if isinstance(plans, list) else []
        explicit = bool(keys)
        # An unambiguous system association is chronology, not a monitoring plan.
        if not explicit and len(mapped) == 1:
            domains = core._read_knowledge_raw("radar_domains.json").get("domains") or []
            keys = [key for d in domains if d["key"] == system for key in d.get("markers", []) if key in series]
        result = {"drug": med.get("name"), "start": med.get("start_date"), "current": True,
                  "status": "not_assessable", "comparisons": [], "causal": False,
                  "selection": "recorded_monitoring" if explicit else "system_context", "response_assessed": False,
                  "system_links": [x for x in links["system_links"] if x["system"] == system]}
        reason = "no_baseline" if keys else "no_marker"
        if not start:
            reason = "no_start"
        if start and start <= date.today():
            for key in keys:
                points = sorted(series.get(key, {}).values(), key=lambda p: p["date"])
                dated = [(p, observation_day(p["date"])) for p in points]
                before = [p for p, day in dated if day is not None and start - timedelta(days=365) <= day < start]
                after = [p for p, day in dated if day is not None and start < day <= date.today()]
                combined = before + after
                qualification = comparable_observations(combined)
                if "date_approximate" in qualification["reasons"]:
                    reason = "date_uncertain"
                if min(len(before), len(after)) < 2 or not qualification["eligible"]:
                    continue
                a, b = [p["value"] for p in before], [p["value"] for p in after]
                separated = max(a) < min(b) or max(b) < min(a)
                result["comparisons"].append({"marker": key, "before": median(a), "after": median(b),
                    "before_n": len(a), "after_n": len(b), "separated": separated,
                    "from": before[0]["date"], "to": after[-1]["date"], "facts": combined})
            if result["comparisons"]:
                result["status"] = "temporal_comparison"
                reason = "temporal_only" if explicit else "system_temporal_only"
        result["summary"] = t("insight.rx." + reason, drug=result["drug"])
        for comparison in result["comparisons"]:
            key = comparison["marker"]
            event = next((e for e in events if e["kind"] == "period_shift" and e["facts"][0].get("key") == key), None)
            assessment = ((event or {}).get("detail") or {}).get("assessment") or {}
            target = {"low": assessment.get("low"), "high": assessment.get("high")}
            row = {**comparison["facts"][0]}
            if assessment.get("basis") == "target":
                row["target"] = target
            direction = assess_direction(comparison, row, comparison["facts"])
            if not comparison["separated"]:
                direction = {"status": "unclassified", "basis": "overlapping_ranges"}
            comparison["assessment"] = direction
            comparison["summary"] = t("insight.rx_pair", name=(event or {}).get("name") or key,
                before=_num(comparison["before"]), after=_num(comparison["after"]),
                unit=row.get("unit_display") or row.get("unit") or "",
                meaning=assessment_text(direction))
            annual = (event or {}).get("detail") or {}
            if (annual.get("before"), annual.get("after")) != (comparison["before"], comparison["after"]):
                result["summary"] += " " + comparison["summary"]
        results.append(result)
    return results


def enrich_system(group: dict) -> None:
    """One conclusion and compact supporting findings, shared by all entry points."""
    changes = []
    for event in group["events"]:
        if event["kind"] != "period_shift":
            continue
        d = event["detail"]
        a = d.get("assessment") or {"status": "unclassified", "basis": "no_target"}
        meaning = assessment_text(a)
        latest = latest_text(a)
        status = a["status"]
        unit = event["facts"][0].get("unit_display") or event["facts"][0].get("unit") or ""
        line = t("insight.change_line", name=event["name"], before=_num(d["before"]),
                 after=_num(d["after"]), unit=unit, direction=t("insight.window_direction", window=t("insight.window." + str(d.get("window", 365))), direction=t("insight.arrow." + d["direction"])), meaning=meaning.rstrip("."))
        if d.get("stage") == "forming":
            line = t("insight.forming_short" if d.get("window", 365) < 365 else "insight.forming") + " " + line
        if latest:
            line += " " + latest
        if a.get("latest_reversal"):
            line += " " + t("insight.latest_reversal")
        guidance = d.get("trend_context") or {}
        if guidance.get("text"):
            line += " " + guidance["text"]
        changes.append({"event_id": event["id"], "marker": event["facts"][0]["key"], "name": event["name"], "status": status,
                        "basis": a, "summary": line, "meaning": meaning, "latest_note": latest, "guidance": guidance, "comparison": d, "window": d.get("window", 365),
                        "series": [f for f in event["facts"] if f.get("value") is not None]})
    reported = sorted([e for e in group["events"] if e["kind"] == "reported_response"],
                      key=lambda e: e["date"], reverse=True)
    if not changes and not reported:
        return
    kinds = {c["status"] for c in changes}
    status = "mixed" if {"toward", "away"} <= kinds else "away" if "away" in kinds else "toward" if "toward" in kinds else "observed"
    if not changes:
        status = "reported"
    group["trajectory"] = {"status": status, "period": 365, "changes": changes,
                           "windows": [365, 90, 30], "reported_observations": [e["facts"][0] for e in reported]}
    group["title"] = group["name"] + ": " + t("insight.system." + status)
    group["detail_summaries"] = group["summaries"]
    changes.sort(key=lambda c: (-c["window"], c["status"] != "away", c["status"] != "toward", c["name"]))
    group["summaries"] = ([reported[0]["detail"]["summary"]] if reported else []) + [c["summary"] for c in changes]
    group["summaries"].extend(e["detail"]["summary"] for e in reported[1:])
    if reported and changes:
        reported_kinds = {e["detail"]["change"] for e in reported}
        if ("better" in reported_kinds and "away" in kinds) or ("worse" in reported_kinds and "toward" in kinds):
            group["summaries"].insert(0, t("response.divergent"))
    if status in ("toward", "away", "mixed"):
        group["priority"] = min(group["priority"], 2)
    else:
        group["priority"] = max(group["priority"], 3)
    responses = _responses(group["system"], group["events"]) if group.get("system") else []
    group["treatment_review"] = responses
    group["summaries"].extend(r["summary"] for r in responses if r["comparisons"])
    group["detail_summaries"].extend(r["summary"] for r in responses if not r["comparisons"])
    group["questions"] = ([t("insight.question." + status, system=group["name"])]
        if status in ("away", "mixed") or any(r["comparisons"] for r in responses) else [])
    if reported:
        group["questions"].insert(0, t("response.question", system=group["name"]))


def treatment_context(marker: str, start: str, end: str) -> list[dict]:
    """Recorded treatment chronology in the same system, without attribution."""
    from .engine.treatment import _treatment_medications

    domains = core._read_knowledge_raw("radar_domains.json").get("domains") or []
    systems = {d["key"] for d in domains if marker in d.get("markers", [])}
    context = []
    for row in _treatment_medications():
        med = row['medication']
        if not systems.intersection(row['systems']):
            continue
        begin = str(med.get("start_date") or "")
        stop = str(med.get("end_date") or "")
        matched = re.fullmatch(r"(?:stopped|completed|discontinued)_(\d{4}-\d{2}(?:-\d{2})?)", str(med.get("status") or ""))
        if not stop and matched:
            stop = matched.group(1)
        current = core.is_active_medication(med)
        if any(stamp and observation_day(stamp + ("-01" if len(stamp) == 7 else "")) is None
               for stamp in (begin, stop)):
            continue
        if stop and stop < begin[:len(stop)]:
            continue
        if not begin or begin > end or (stop and stop < start[:len(stop)]):
            continue
        if not current and not stop:
            continue
        context.append({"record": "medications.json", "drug": med.get("name"),
                        "date": begin, "end_date": stop or None, "current": current,
                        "state": med.get("status"), "source": "medications.json"})
    return context
