"""Laboratory series: flags, trends, decision limits, suggested tests.

The empty state distinguishes "measured and clean" from "nothing measured";
a reference bound travels through the same unit gateway as the value it bounds.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from .. import core
from ..threshold_basis import compare_threshold, guard_threshold, upper_bound_known
from ..test_proposals import guard_test_proposal
from .targets import outside_target, target_reading, target_view
from ..i18n import t as _t, lang
from ._helpers import _OPS, _recent_or_unknown, _lab_display_recency, _active_names_by_class, DISCLAIMER
from .corridor import point_corridor, flags_comparable


# ==========================================================================
# 2. Analysis of the lab results: flags + trends
# ==========================================================================
def _fasting_test(key: str) -> bool:
    return bool((core.lab_test_meta().get("tests", {}).get(key) or {}).get("fasting"))


def same_day_repeats(series: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Pairs of measurements taken on one day.

    Two draws in a day are ordinary — before a procedure and after it, before a
    dose and after it — and the difference between them is the point of taking
    them, not a fault in the data. What the engine must not do is compare them as
    if they were a trend: an eight-hour gap is not a month, and a change across it
    says something about the procedure, not about the person's baseline.

    The pair carries whatever context the person recorded. When there is none, the
    caller asks for it — the question «what happened between these two?» is the
    only thing that turns two numbers into a reading.
    """
    by_day: Dict[str, List[Dict[str, Any]]] = {}
    for pt in series:
        d = str(pt.get("date", ""))
        if len(d) < 10:           # a month-granular point cannot be placed in a day
            continue
        by_day.setdefault(d[:10], []).append(pt)
    out = []
    for day, pts in sorted(by_day.items()):
        if len(pts) < 2:
            continue
        pts = sorted(pts, key=lambda p: str(p.get("date")))
        out.append({
            "day": day,
            "points": [{"at": str(p.get("date"))[11:] or None, "value": p.get("value"),
                        **({"censored": p["censored"]} if p.get("censored") else {}),
                        "_stamp": str(p.get("date"))} for p in pts],
            "delta": (pts[-1].get("value") - pts[0].get("value"))
                     if all(isinstance(p.get("value"), (int, float)) and not p.get("censored")
                            for p in (pts[0], pts[-1]))
                     else None,
            "context": next((p.get("draw_context") for p in reversed(pts)
                             if p.get("draw_context")), None),
        })
    return out


def _latest(series: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    return sorted(series, key=lambda p: p["date"])[-1] if series else None


def _flag_value(m: Dict[str, Any], value: float, censored: Optional[str] = None) -> str:
    """Flag of a marker relative to the reference interval.

    censored — the sign from the lab form when a bound is printed instead of a number ("<" / ">").
    The value is stored at the bound, so an ordinary comparison lies exactly at the edge: a result of
    "less than 10^5" with a lower bound of 10^5 is strictly BELOW the reference, although
    value == ref_low. Likewise "more than 10^8" with an upper bound of 10^8 is strictly above.
    """
    lo, hi = m.get("ref_low"), m.get("ref_high")
    strict_low = m.get("ref_relation") == ">"
    strict_high = m.get("ref_relation") == "<"
    # Offer a verdict only if it holds for every possible result on the
    # reported side. Keep the actual limits even for a neutral verdict.
    if censored in ("<", "<=", "≤"):
        if lo is not None and (value < lo or (value == lo and (censored == "<" or strict_low))):
            return "low"
        if lo is None and hi is not None and (value < hi or (value == hi and (not strict_high or censored == "<"))):
            return "ok"
        return "norange"
    if censored in (">", ">=", "≥"):
        if hi is not None and (value > hi or (value == hi and (censored == ">" or strict_high))):
            return "high"
        if hi is None and lo is not None and (value > lo or (value == lo and (not strict_low or censored == ">"))):
            return "ok"
        return "norange"
    if censored:
        return "norange"
    if hi is not None and (value > hi or (strict_high and value == hi)):
        return "high"
    if lo is not None and (value < lo or (strict_low and value == lo)):
        return "low"
    if lo is None and hi is None:
        # No corridor at all — and «ok» here would be a claim, not an absence of
        # one. A green tick beside a number nobody has anything to compare with
        # reads as «this is fine», which is exactly what cannot be said; the very
        # first marker a new user enters by hand has no bounds, so this is the
        # first screen of every person who starts without a lab form.
        return "norange"
    return "ok"


MOVE_MIN_PCT = 10.0          # below this, a shift from the personal baseline is treated as noise


MOVE_MIN_SD = 1.5            # or this many personal standard deviations

#: How many consecutive pairs before this marker's own history is allowed to say
#: anything about its own scatter. Below this the estimate is itself scatter —
#: the wearable layer's own lesson, applied here before the same mistake is made
#: in the other direction. NOT underscored, and that is deliberate: the gate that
#: enumerates unregistered numbers skips private names, and hiding a threshold
#: behind an underscore to get past it would be the same move as splitting a
#: string to get past a scanner. AN AUTHOR SETTING — see AUTHOR_SETTINGS below.
CHANGE_MIN_PAIRS = 5
#: AUTHOR SETTINGS, both of them: `NEAR_LIMIT_FRACTION` above and `MOVE_MIN_SD`
#: here. Neither is published anywhere. The correct measure for both is the
#: reference change value, which rests on within-person biological variation and
#: differs between analytes by an order of magnitude; until an EFLM-derived RCV
#: is in place these two numbers are a user preference wearing the clothes of a
#: rule. Registered so the gate can see them — see limits.AUTHOR_SETTINGS.


def _personal_move(series: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Shift of the last point relative to the marker's OWN history.

    Why: the position inside the reference corridor is nearly uninterpretable for an individual
    person. The corridor is the central 95 % of a healthy population, so any healthy person lands
    in the outer 10–13 % of its width in about 5 % of cases at each edge by construction alone.
    For most analytes the index of individuality is below 0.6, that is, the population interval
    senses the changes of a particular person poorly, and what has to be watched is the deviation
    from that person's own level.

    A shift counts as significant when it exceeds BOTH 10 % of the personal baseline AND one and
    a half personal standard deviations (when there is enough history to estimate the scatter)."""
    if not series or len(series) < 2 or any(p.get("censored") for p in series):
        return None
    s = sorted(series, key=lambda p: p["date"])
    prior = [p["value"] for p in s[:-1] if isinstance(p.get("value"), (int, float))]
    v = s[-1].get("value")
    if not prior or not isinstance(v, (int, float)):
        return None
    prior_sorted = sorted(prior)
    n = len(prior_sorted)
    base = (prior_sorted[n // 2] if n % 2 else (prior_sorted[n // 2 - 1] + prior_sorted[n // 2]) / 2)
    if base == 0:
        return None
    delta_pct = (v - base) / abs(base) * 100
    sd = None
    if n >= 3:
        mean = sum(prior) / n
        sd = (sum((x - mean) ** 2 for x in prior) / (n - 1)) ** 0.5
    sig = abs(delta_pct) >= MOVE_MIN_PCT
    if sd is not None and sd > 0:
        sig = sig and abs(v - base) >= MOVE_MIN_SD * sd
    # Task 100. A shift is the one place where an inexact date stops being a
    # cell in a table and becomes a statement. If any point of the series was
    # dated by the day the tests were ORDERED, or by the name of the file, the
    # claim «this moved between A and B» rests partly on a date the form never
    # printed, and it has to say so.
    from ..store import DATE_APPROXIMATE
    approx = sorted({str(p.get("date"))[:10] for p in series
                     if p.get("date_source") in DATE_APPROXIMATE})
    return {"baseline": round(base, 4), "points": n, "delta_pct": round(delta_pct, 1),
            "significant": bool(sig), "approximate_dates": approx,
            "direction": "up" if v > base else ("down" if v < base else "flat")}


def _threshold_value(key: str, t: Dict[str, Any], reference_high: Optional[float] = None) -> Dict[str, Any]:
    """A threshold stated as a multiple of the reference bound is computed here.

    «3× the upper limit of normal» is a RULE, and the upper limit of normal is
    published as a sex pair. The catalogue used to carry the product instead of
    the rule — 123 for ALT and 570 for CK, both computed from the male bound —
    so a woman on a statin with ALT 110 got no signal (her 3×ULN is about 99)
    and with CK 520 got no signal (hers is about 510). Both are misses in the
    dangerous direction: drug-induced liver injury and statin myopathy.
    `clinical_thresholds.json` said in its own `_meta` that the fix was an
    `applies_when_sex` field plus two lines here, «otherwise the field is
    decoration rather than a rule». This is those lines, generalised: the rule is
    stored, the number follows from it, and the two cannot drift apart.

    Sex not recorded is not a reason to fall silent, and it is not a reason to
    pick a side either. A decision threshold is not a reference interval: here
    the cost of flagging early is a question to a doctor, while the cost of
    missing is a missed injury, so the MORE SENSITIVE bound is used and the
    answer says it was.
    """
    if not t.get("multiple_of_ref_high"):
        return t
    if reference_high is not None:
        if not upper_bound_known(reference_high):
            return {**t, "value": None}
        return {**t, "value": round(float(reference_high) * float(t["multiple_of_ref_high"]), 2),
                "ref_high_used": reference_high, "from_rule": f"{t['multiple_of_ref_high']:g}× ref_high"}
    spec = (core.lab_markers().get("markers") or {}).get(key) or {}
    by_sex = spec.get("ref_by_sex") or {}
    sex = core.profile_sex()
    factor = float(t["multiple_of_ref_high"])
    if by_sex and sex in by_sex:
        base = (by_sex[sex] or {}).get("ref_high")
        cautious = False
    elif by_sex:
        bounds = [b.get("ref_high") for b in by_sex.values() if b.get("ref_high")]
        base = min(bounds) if bounds else spec.get("ref_high")
        cautious = len(set(bounds)) > 1
    else:
        base = spec.get("ref_high")
        cautious = False
    if base is None:
        return {**t, "value": None}
    out = {**t, "value": round(float(base) * factor, 2), "ref_high_used": base,
           "from_rule": f"{factor:g}× ref_high"}
    if cautious:
        out["sex_unknown_most_cautious"] = True
        out["note"] = _t("decision.sex_unknown_most_cautious")
    return out


def _decision_limits(key: str, value: float, active_classes: Optional[set] = None, *,
                     reference_high: Optional[float] = None, censored: Optional[str] = None) -> List[Dict[str, Any]]:
    """Clinical action thresholds for a marker: which are crossed and which are not.

    This is a DIFFERENT object from the reference interval: a threshold is derived from
    outcomes, not from the distribution of the healthy. It can lie inside the lab corridor
    (prediabetes at HbA1c 5.7 with a reference up to 6.0) or far outside it (haematocrit 54 %
    on testosterone therapy with a lab ceiling of 49.0)."""
    out = []
    for t in core.clinical_thresholds().get("markers", {}).get(key, []):
        need = t.get("applies_when_class")
        if need and (active_classes is None or need not in active_classes):
            continue
        rule = t
        t = _threshold_value(key, t, reference_high)
        compared = {**t, "reference_high_known": upper_bound_known(reference_high),
                    **compare_threshold(value, t, censored=censored)}
        # This field is explicitly arithmetic, not a clinical conclusion. The
        # gate can withhold the latter without hiding how a rule was evaluated.
        compared['catalogue_comparison'] = {k: compared.get(k) for k in ('crossed', 'distance_pct', 'why')}
        out.append(guard_threshold(rule, compared))
    # order: the crossed ones first, then the unresolved (they may be crossed);
    # among those not crossed — the ones tied to an active drug class (for
    # haematocrit on testosterone therapy the relevant threshold is 54, not the
    # general therapy-start threshold of 50), then the nearest by value
    out.sort(key=lambda x: (x["crossed"] is not True, x["crossed"] is not None,
                            not x.get("applies_when_class"), x.get("value") or 0))
    return out


#: "At the edge" = the last 10 % before the corridor bound — ONE constant for
#: every analyte, and that is a known limit rather than a considered choice.
#: The correct measure is the Reference Change Value, which rests on within-person
#: biological variation and differs by an ORDER OF MAGNITUDE between analytes:
#: sodium moves a fraction of a per cent between draws, creatinine a few, ALT and
#: triglycerides around twenty, CRP far more. A flat ten per cent is therefore
#: simultaneously too lax for sodium and too strict for CRP.
#:
#: The numbers that would fix it are per-analyte biological variation
#: coefficients, and they come from a database (EFLM), not from anybody's memory
#: — which is why this constant is still here and is now SAID rather than
#: implied. `scholion sources` lists EFLM as what would close it.
NEAR_LIMIT_FRACTION = 0.10

AUTHOR_SETTINGS = {
    "MOVE_MIN_SD": {"module": "scholion.engine.labs", "value": MOVE_MIN_SD,
                     "unit": "personal standard deviations",
                     "basis": "author's setting; a personal SD over three points is very noisy "
                              "and mixes biological variation with trend",
                     "closes": "a reference change value per analyte (EFLM), or the laboratory's own",
                     "does_not_license": "calling a move «significant» to the reader"},
    "MOVE_MIN_PCT": {"module": "scholion.engine.labs", "value": MOVE_MIN_PCT,
                      "unit": "% from the personal baseline",
                      "basis": "author's setting",
                      "closes": "the same RCV",
                      "does_not_license": "calling a move «significant» to the reader"},
    "CHANGE_MIN_PAIRS": {"module": "scholion.engine.labs", "value": CHANGE_MIN_PAIRS,
                          "unit": "consecutive intervals of one marker",
                          "basis": "author's setting — below this the scatter estimated from a "
                                   "person's own history is itself mostly scatter, and the "
                                   "layer says nothing rather than something unstable",
                          "closes": "the same RCV: with published within-person variation the "
                                    "history would not have to estimate its own",
                          "does_not_license": "calling a change distinguishable. The estimate "
                                              "contains real biological movement as well as "
                                              "scatter, so it can only make the reader quieter"},
    "NEAR_LIMIT_FRACTION": {"module": "scholion.engine.labs", "value": NEAR_LIMIT_FRACTION,
                             "unit": "fraction of the corridor",
                             "basis": "author's setting — one constant for every analyte",
                             "closes": "per-analyte biological variation from EFLM",
                             "does_not_license": "a notification presented as a clinical finding"},
}



def _near_limit(m: Dict[str, Any], value: float, flag: str,
                censored: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """A marker formally within range, but pressed against the edge of the corridor.

    The threshold is 10 % of the bound value (21.8 against a ceiling of 22.0 → 99 % of the corridor
    and "at the edge"; 98.3 against a ceiling of 106 → 93 % and also "at the edge"). For NARROW
    corridors, where 10 % of the bound would cover half the reference range or more (sodium 130–140,
    say), the zone narrows to half the corridor width — otherwise the whole range would be "at the edge".

    The second condition, when the corridor is two-sided: the value has to lie in the outer quarter of
    the corridor. Without it, "at the edge" would be given to, for instance, HbA1c 5.4 with a reference
    of 4.0–6.0 — that is 10 % off the ceiling, but only 70 % of the corridor width, the middle of the
    range and not its edge.

    Returns None if the marker is already out of range (the ordinary flag works there), if the bound is
    absent or non-positive, and for CENSORED results ("< 1:10", "less than 10^4"): there the value is
    stored at the bound itself, and "0 % to the bound" means a negative result, not an approach to it.

    A value that EXACTLY coincides with the bound does not count as "at the edge" either: almost always it
    is the limit of detection of the method (a hormone at 0.09 with a lower bound of 0.09; lithium at 0.001
    with a bound of 0.001) or a step of a coarse scale (log10 CFU with a corridor of 7.0–8.0, stool-analysis
    scores), and not a marker pressed against the ceiling by the measurement."""
    if flag not in ("ok", "norange") or value is None or censored:
        return None
    lo, hi = m.get("ref_low"), m.get("ref_high")
    width = (hi - lo) if (lo is not None and hi is not None and hi > lo) else None
    outer = 0.25   # what share of the corridor at the edge counts as "the edge"
    try:
        if hi is not None and hi > 0:
            thr = hi * (1 - NEAR_LIMIT_FRACTION)
            if width is not None:
                thr = max(thr, hi - width / 2, hi - width * outer)
            if value >= thr and value < hi:
                return {"side": "high", "bound": hi,
                        "margin_pct": round((hi - value) / hi * 100, 1),
                        "corridor_pct": round((value - lo) / width * 100, 1) if width else None}
        if lo is not None and lo > 0:
            thr = lo * (1 + NEAR_LIMIT_FRACTION)
            if width is not None:
                thr = min(thr, lo + width / 2, lo + width * outer)
            if value <= thr and value > lo:
                return {"side": "low", "bound": lo,
                        "margin_pct": round((value - lo) / lo * 100, 1),
                        "corridor_pct": round((value - lo) / width * 100, 1) if width else None}
    except Exception:  # quiet: only the «at the edge» hint is lost; the flag is computed apart
        return None
    return None



#: The next two are NOT author settings and are not registered as such: 1.4826 is
#: the definition of the MAD→SD conversion for a normal distribution and 1.96 is
#: the definition of a two-sided 95%. A registry of unpublished numbers that also
#: held published constants would teach a reader to skim it.
#:
#: Median absolute deviation → standard deviation, for a normal distribution. The
#: median is used rather than the mean because a marker that really moved over the
#: years would otherwise inflate its own noise floor with that movement.
_MAD_TO_SD = 1.4826

#: Two-sided 95%. The same constant the wearable layer uses, for the same reason:
#: «distinguishable» has to mean one thing across the project.
_Z95 = 1.96


def change_floor(series: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The smallest relative change this marker's own history can tell from its scatter.

    A laboratory series moves for three reasons: the analyser, the person's own
    day-to-day biology, and an actual change in the person. Only the third is
    worth an arrow, and the first two are what the printed «↑ 44 % since the
    previous measurement» silently attributes to the person.

    The textbook route is the reference change value from published coefficients
    of analytical and within-subject variation. Those coefficients are not in this
    build and are NOT invented here — typing clinical numbers from memory is the
    one thing this project never does. What it does instead is measure: the same
    marker measured repeatedly in the same person already carries its own scatter,
    and the median of consecutive relative differences estimates it without any
    outside table.

    **The estimate is deliberately conservative and says so.** It contains real
    biological change as well as noise, so it is an UPPER bound: a change it calls
    indistinguishable really is indistinguishable, while a change it calls
    distinguishable is not thereby proved. The error therefore falls on the side of
    claiming less, which is the side this project errs on everywhere else.

    ``None`` when the history cannot support the statement — too few pairs, a
    value at or below zero (a relative change is undefined), or a series that
    never moved at all. Nothing is assumed in its place.
    """
    if any(p.get("censored") for p in series or []):
        return None  # A reporting limit is not an observation of the scatter.
    s = sorted(series or [], key=lambda p: p["date"])
    diffs = []
    for a, b in zip(s, s[1:]):
        # The same exclusion `_trend` makes, for the same reason: two draws on one
        # day differ because of what happened between them, not because of scatter.
        if str(a.get("date", ""))[:10] == str(b.get("date", ""))[:10]:
            continue
        va, vb = a.get("value"), b.get("value")
        if not isinstance(va, (int, float)) or not isinstance(vb, (int, float)):
            continue
        if va <= 0 or vb <= 0:
            return None
        diffs.append(abs(vb - va) / ((va + vb) / 2.0))
    if len(diffs) < CHANGE_MIN_PAIRS:
        return None
    diffs.sort()
    n = len(diffs)
    med = diffs[n // 2] if n % 2 else (diffs[n // 2 - 1] + diffs[n // 2]) / 2.0
    if med <= 0:
        return None
    # `med` estimates the median absolute DIFFERENCE of two measurements, so the
    # scale it converts to is already the scale of a difference — no second √2.
    rcv = _Z95 * _MAD_TO_SD * med
    return {"rcv_pct": round(100 * rcv, 1), "pairs": n, "from": "own_history"}


def _trend(series: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The move from the previous measurement to the last one.

    Two draws taken on the SAME DAY are not a trend and are not compared here.
    Blood taken before a procedure or a dose and again a few hours later differs
    because of the thing that happened in between; printing that as «↑ 44 % since
    the previous measurement» describes the person's course when it describes an
    intervention, and it is the arrow a reader believes. The pair is reported
    separately, as a pair, by `same_day_repeats`.
    """
    if len(series) < 2 or any(p.get("comparison_issue") or p.get("trend_withheld") for p in series):
        return None
    s = sorted(series, key=lambda p: p["date"])
    last = s[-1]
    day = str(last.get("date", ""))[:10]
    earlier = [p for p in s[:-1] if str(p.get("date", ""))[:10] != day]
    if not earlier:
        return None
    prev = earlier[-1]
    if prev.get("censored") or last.get("censored"):
        return None  # The boundary does not identify an exact difference.
    delta = round(last["value"] - prev["value"], 3)
    direction = "up" if delta > 0 else ("down" if delta < 0 else "flat")
    pct = round(100.0 * delta / prev["value"], 1) if prev["value"] else None
    out = {"from_date": prev["date"], "to_date": last["date"], "delta": delta,
           "direction": direction, "pct": pct}
    floor = change_floor(s)
    if floor and pct is not None:
        out["change_floor"] = floor
        # The arrow and the percentage stay: they are arithmetic on two numbers
        # and they are true. What is added is whether this series has ever shown
        # itself capable of telling a change that size from its own scatter.
        out["distinguishable"] = abs(pct) >= floor["rcv_pct"]
    return out


def _method_notes(key: str, spec: Dict[str, Any]) -> List[str]:
    """Curated sentences about HOW this analyte is measured and coded.

    Two files hold them and neither was read: the method note beside the marker
    and the code note beside the test. They are returned as one list because a
    reader does not care which file a caveat lives in — only that a number they
    are about to act on carries one.
    """
    out: List[str] = []
    for raw in (spec.get("units_note"),
                ((core.lab_test_meta().get("tests") or {}).get(key) or {}).get("loinc_note")):
        if isinstance(raw, dict):        # unresolved catalogue, both languages
            raw = core._localized(raw, lang())
        if raw and str(raw).strip():
            out.append(str(raw).strip())
    return out


def _marker_systems_all() -> Dict[str, List[str]]:
    from .system_panels import marker_systems_all
    return marker_systems_all()


def _positions_by_marker() -> Dict[str, List[Dict[str, Any]]]:
    from .system_panels import positions_by_marker
    return positions_by_marker()


def _marker_systems() -> Dict[str, str]:
    """marker → system, asked of the system entry (lazily: it imports this module)."""
    from .system_panels import marker_systems
    return marker_systems()


@core.memo_in_reading
def analyze_labs(markers: Optional[List[str]] = None) -> Dict[str, Any]:
    data = core.labs().get("markers", {})
    keys = markers or list(data.keys())
    try:
        active_classes = set(_active_names_by_class().keys())
    except Exception:
        active_classes = set()
    results = []
    positions = _positions_by_marker()
    systems = _marker_systems_all()
    for k in keys:
        m = data.get(k)
        if not m or not m.get("series"):
            continue
        from .. import lab_review
        m = lab_review.project(k, m)
        latest = _latest(m["series"])
        assert latest is not None  # the nonempty-series precondition above holds
        # Which corridor this point is judged by, and why — the form that carried
        # it, the marker's recorded range, or the reference base — is one
        # question with its own module (`corridor`); this only places the answer.
        c = point_corridor(k, m, latest)
        m = {**m, "ref_low": c["ref_low"], "ref_high": c["ref_high"], "ref_relation": c.get("ref_relation")}
        rulers = flags_comparable(m["series"])
        _reps = same_day_repeats(m["series"])
        # A marker read by a locally PROPOSED rule keeps its value and loses its
        # verdict. The row is in the series and on the chart — losing it was the
        # defect this whole mechanism exists to repair — but «above normal» is a
        # claim, and a rule nobody has reviewed is not a basis for one.
        _spec = core.lab_markers().get("markers", {}).get(k) or {}
        proposed_rule = _spec.get("status") == "proposed"
        flag = _flag_value(m, latest["value"], latest.get("censored"))
        if flag == "norange" and latest.get("censored") and (c["ref_low"] is not None or c["ref_high"] is not None):
            m["review_notes"].append(_t("labs.review_bound"))
        if proposed_rule:
            flag = "unconfirmed_rule"
        # for "higher_better" (HDL, testosterone, vitamin D, omega-3) the low flag = worse
        direction_pref = m.get("direction")
        # «norange» is not an abnormality — it is the absence of anything to
        # compare against. Counting it as one turns a first screen with two
        # hand-entered numbers into «2 values out of range», which is alarming and
        # false, and the person has no way to tell which of the two it means.
        abnormal = flag not in ("ok", "norange", "unconfirmed_rule")
        results.append({
            "key": k, "name": core.marker_name({"key": k, "name": m["name"]}), "unit": m.get("unit", ""),
            "unit_display": core.unit_label(m.get("unit", "")),
            "display_recency": _lab_display_recency(latest.get("date", "")),
            # What the number is a measurement OF — the method behind the
            # interval and the code behind the analyte. Both were written and
            # verified in the knowledge files and read by nothing: `units_note`
            # says, for four of these markers, that the published limit is a
            # male one, and `loinc_note` says whether the code is the calculated
            # LDL or the direct one. A qualification nobody renders qualifies
            # nothing.
            "method_notes": _method_notes(k, _spec),
            "review_notes": m["review_notes"],
            "comparison_issue": latest.get("comparison_issue"),
            "value": latest["value"], "date": latest["date"], "censored": latest.get("censored"),
            # Task 100. Where this point's DATE came from. Carried beside the
            # date rather than left in the file, because a field the report never
            # reads is a field that does not exist — `ref_sex_unknown` was
            # computed for months and read by nobody.
            "date_source": latest.get("date_source") or "unrecorded",
            **{field: latest.get(field) for field in ("specimen", "biomaterial", "specimen_source",
                "sample_id", "draw_id", "form_id", "method", "fasting", "source")},
            **{field: latest[field] for field in ("source_record", "ingest_method") if field in latest},
            "ref_low": m.get("ref_low"), "ref_high": m.get("ref_high"),
            "flag": flag, "abnormal": abnormal, "direction_pref": direction_pref,
            "repeats": _reps,
            "proposed_rule": proposed_rule,
            # A threshold like «impaired FASTING glucose» presumes a condition the
            # number alone cannot carry. The base already records which tests are
            # taken fasting; when the reading is the SECOND draw of a day, that
            # presumption does not hold — and knowing what happened in between
            # does not restore it, it explains why it fails. So the qualifier
            # stays either way and only its wording changes. Two facts the system
            # held and never compared.
            "fasting_not_established": bool(
                _reps and _fasting_test(k)
                and str(latest.get("date", "")) == _reps[-1]["points"][-1]["_stamp"]),
            # Whose corridor the flag stands on and, when the reference base's
            # was withheld, the one nearer reason — every refusal flag the
            # renderers read, computed in `corridor.point_corridor`.
            "ref_reference_base": c["ref_reference_base"],
            "ref_origin": c["ref_origin"], "ref_relation": c.get("ref_relation"),
            "reference_table": (latest or {}).get("reference_table"),
            "reference_grade": (latest or {}).get("reference_grade"),
            "reference_withheld": (latest or {}).get("reference_withheld", False),
            "flags_comparable": rulers["flags_comparable"] and not any(
                p.get("comparison_issue") or p.get("trend_withheld") for p in m["series"]),
            "corridor_note": rulers["corridor_note"],
            "ref_sex": c["ref_sex"],
            "ref_sex_unknown": c["ref_sex_unknown"],
            "ref_sex_other": c["ref_sex_other"],
            "ref_sex_unreviewed": c["ref_sex_unreviewed"],
            "sex_not_applicable": c["sex_not_applicable"],
            "ref_age_other": c["ref_age_other"],
            "ref_age_unknown": c["ref_age_unknown"],
            "ref_age_unbanded": c["ref_age_unbanded"],
            "near_limit": None,   # set below, after the personal shift has been assessed
            "personal_move": None,
            "decisions": [] if latest.get("comparison_issue") else _decision_limits(k, latest["value"], active_classes,
                                          reference_high=c["ref_high"], censored=latest.get("censored")),
            "trend": _trend(m["series"]),
            "series": sorted(m["series"], key=lambda p: p["date"]),
            "genome_link": m.get("genome_link"), "note": m.get("note"),
            # A `genome_link` in the person's own labs.json is free text with no
            # source: it is the owner's note about a marker, not a curated
            # sentence that passed the gate, and until task 168 it printed on
            # the second look in the same voice as one that had. The kind
            # travels with it so that every renderer can style it as a note —
            # the field is marked, never dropped, and the profile is not touched.
            "genome_link_kind": "owner_note" if m.get("genome_link") else None,
            # The system whose panel holds the marker (task 168): the card of
            # a system is reached from the marker, so the key travels with it,
            # read from the one domain file rather than resolved by each face.
            "system": _marker_systems().get(k),
            # The genetics of this marker (task 199 G): the curated positions
            # whose expectation names it, static; the state is the card's.
            "positions": positions.get(k) or [],
            "systems": systems.get(k) or [],
        })
    # Task 170. The clinician's target stands BESIDE the corridor and touches
    # neither `flag` nor `abnormal`: it is the frame of a treatment, not a
    # diagnosis, and standing outside it is a question for the appointment.
    _targets = core.clinician_targets_by_marker()
    for r in results:
        _tg = None if r.get("comparison_issue") else _targets.get(r["key"])
        r["target"] = target_view(_tg, target_reading(r)) if _tg else None
        r["outside_target"] = outside_target(_tg, target_reading(r)) if _tg else None

    # "At the edge" is set only if the marker is MOVING towards that bound relative to its
    # own history. Otherwise the flag catches markers that have stood there all their life:
    # without this condition it fired on markers that were flat or even moving away from the
    # bound — attention without information.
    for r in results:
        raw = data.get(r["key"], {})
        latest_v, cens = r["value"], None
        for p in raw.get("series", []):
            if p.get("date") == r["date"]:
                cens = p.get("censored")
        nl = _near_limit(r, latest_v, r["flag"], cens)
        if not nl:
            continue
        if any(p.get("comparison_issue") or p.get("trend_withheld") for p in r["series"]):
            continue
        mv = _personal_move(raw.get("series", []))
        r["personal_move"] = mv
        if mv is None:                       # no history — nothing to judge by, it is kept
            nl["movement"] = _t("near.no_history")
        elif mv["significant"] and ((nl["side"] == "high" and mv["direction"] == "up") or
                                    (nl["side"] == "low" and mv["direction"] == "down")):
            if mv.get("approximate_dates"):
                nl["date_caveat"] = _t("near.moved_approximate_date",
                                       dates=", ".join(mv["approximate_dates"][:3]))
            nl["movement"] = _t("near.moved_from_baseline", delta=f"{mv['delta_pct']:+g}",
                                baseline=f"{mv['baseline']:g}")
        else:
            continue                         # stands at the edge but goes nowhere — not flagged
        r["near_limit"] = nl

    # sorting: the abnormal first, then by name
    results.sort(key=lambda r: (not r["abnormal"], r["name"]))
    abnormal = [r for r in results if r["abnormal"]]
    near = [r for r in results if r.get("near_limit")]
    crossed = [r for r in results if any(d["crossed"] for d in r.get("decisions", []))]
    unresolved = [r for r in results if any(d["crossed"] is None for d in r.get("decisions", []))]
    outside = [r for r in results if r.get("outside_target")]
    current = [r for r in results if r["display_recency"] is not False]
    current_stats = {"count": len(current),
                     "abnormal_count": sum(r["abnormal"] for r in current),
                     "decision_unresolved_count": sum(any(d["crossed"] is None for d in r["decisions"]) for r in current),
                     "near_limit_count": sum(bool(r.get("near_limit")) for r in current),
                     "decision_crossed_count": sum(any(d["crossed"] for d in r["decisions"]) for r in current)}
    from .system_panels import domains
    system_groups = []
    for system in [d["key"] for d in domains()] + ["other"]:
        members = [r for r in current if system in (r.get("systems") or ["other"])]
        if members:
            system_groups.append({"key": system,
                "label": _t("web.labs.other_system") if system == "other" else _t("radar.domain." + system),
                "markers": [r["key"] for r in members], "measured": len(members),
                "abnormal": sum(r["abnormal"] for r in members)})
    from .. import lab_observations, lab_transcripts
    return {**({"source_tables": lab_transcripts.view()} if not markers and core.labs().get("source_tables") else {}),
            "observations": lab_observations.view(markers), "status": "ok", "count": len(results), "abnormal_count": len(abnormal),
            "display_window_months": 12, "current_stats": current_stats, "system_groups": system_groups,
            "historical_count": len(results) - len(current),
            "near_limit_count": len(near), "decision_crossed_count": len(crossed),
            "decision_unresolved_count": len(unresolved),
            "outside_target_count": len(outside),
            "markers": results, "disclaimer": DISCLAIMER()}


# ==========================================================================
# 3. Suggestion of additional lab tests (rules)
# ==========================================================================
def _latest_value(marker_key: str) -> Optional[float]:
    m = core.labs().get("markers", {}).get(marker_key)
    if not m or not m.get("series"):
        return None
    return _latest(m["series"])["value"]


def _eval_condition(cond: Dict[str, Any]) -> bool:
    if "all" in cond:
        return all(_eval_condition(c) for c in cond["all"])
    if "any" in cond:
        return any(_eval_condition(c) for c in cond["any"])
    if "not" in cond:
        return not _eval_condition(cond["not"])
    if "marker" in cond and "op" in cond:
        val = _latest_value(cond["marker"])
        if val is None:
            return False
        return _OPS[cond["op"]](val, cond["value"])
    if "trend" in cond:
        m = core.labs().get("markers", {}).get(cond["trend"]["marker"])
        t = _trend(m["series"]) if m and m.get("series") else None
        # A rule that fires on a direction must not fire on a movement the series
        # cannot distinguish from its own scatter: this condition suggests tests
        # to take, and a test suggested because of noise costs a real draw.
        if t and t.get("distinguishable") is False:
            return False
        return bool(t and t["direction"] == cond["trend"]["direction"])
    if "med_contains" in cond:
        q = cond["med_contains"].lower()
        return any(q in mn for mn in core.medication_names())
    if "med_class" in cond:
        return cond["med_class"] in core.active_med_classes()
    if "genome_gap" in cond:
        return cond["genome_gap"] in core.genome_gaps()
    # Task 200: a test nobody has ever taken. The amino acid panel is read as a
    # picture, and half of that picture is in urine, in ammonia and in the
    # cofactors — things a plasma panel cannot say anything about. Such an item
    # is owed while it is missing and gone the day it is taken, which is what
    # these two conditions are: `measured` gates the suggestion on the panel
    # existing at all, `never_measured` keeps it only until the draw.
    if "never_measured" in cond:
        return all(_latest_value(k) is None for k in cond["never_measured"])
    # Task 205 G: a test offered «only when» — the author's condition, read off
    # the corridor of each marker exactly as the lab card reads it.
    if "flag" in cond:
        want = str(cond["flag"].get("is") or "")
        flags = _flags_now()
        return any(flags.get(k) in (want, "critical_" + want) for k in cond["flag"].get("markers") or [])
    if "measured" in cond:
        return any(_latest_value(k) is not None for k in cond["measured"])
    return False


_PRIORITY_ORDER = {"high": 0, "moderate": 1, "low": 2}


def _marker_last_date(keys) -> Optional[str]:
    """The oldest latest draw, only when every covered marker has a date."""
    mk = core.labs().get("markers", {})
    ds = []
    for k in keys or []:
        m = mk.get(k)
        if m and m.get("series"):
            try:
                ds.append(max(p["date"] for p in m["series"] if p.get("date")))
            except Exception:  # quiet: no date keeps the test pending (not done_recently); no date is printed
                pass
    unreadable = next((d for d in ds if _recent_or_unknown(d) is None), None)
    return unreadable or (min(ds) if ds and len(ds) == len(keys) else None)


@core.memo_in_reading
def _flags_now() -> Dict[str, Any]:
    """Each request owns its marker flags; concurrent readers cannot clear them."""
    return {m.get("key"): m.get("flag") for m in analyze_labs().get("markers") or []}


@core.in_reading
def suggest_tests() -> Dict[str, Any]:
    """Supported proposals and explicitly withheld candidates, not automatic orders."""
    triggered = []
    for rule in core.test_rules().get("rules", []):
        # A rule the panel author asked to hold (task 205 G): «not for everyone»
        # is a condition nobody has written yet. Until it is, the rule does not
        # fire at all — offering the test to everyone is the thing that was refused.
        if rule.get("held"):
            continue
        try:
            if _eval_condition(rule["when"]):
                item = guard_test_proposal(rule)
                covers = rule.get("covers")
                if covers:
                    ld = _marker_last_date(covers)
                    months = item.get("recheck_months")
                    recent = _recent_or_unknown(ld, months) if ld and months else False
                    if ld and _recent_or_unknown(ld) is None:
                        item["last_measured_unreadable"] = str(ld)
                    elif ld:
                        item["last_measured"] = ld
                    if recent is True:
                        item["done_recently"] = True
                triggered.append(item)
        except Exception as e:  # a rule must not take the whole tool down
            triggered.append({"id": rule.get("id", "?"), "error": str(e),
                              "suggest": rule.get("suggest")})
    # recently done monitoring goes to the end; inside the groups — by priority
    triggered.sort(key=lambda r: (bool(r.get("done_recently")),
                                  _PRIORITY_ORDER.get(r.get("priority"), 3)))
    pending = [r for r in triggered if not r.get("done_recently")]
    return {"status": "ok", "count": len(pending), "total": len(triggered),
            "unresolved_count": sum(bool(r.get("proposal_gaps") or r.get("error")) for r in triggered),
            "suggestions": triggered, "disclaimer": DISCLAIMER()}
