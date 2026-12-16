"""Keep a form's grading scale separate from a normal reference interval.

These are input labels, not medical claims authored by Scholion. Unknown
conditions do not license borrowing a different interval from the dictionary.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

_GRADE = re.compile(r"пограничный уровень|желательный уровень|высокий уровень|токсичность|риск|дефицит|недостаточн|адекватн|избыток|благоприят|отрицательн|"
                    r"положительн|сомнительн|оптимальн|\b(?:не\s+)?обнаружен\w*", re.I)
_CONDITION = re.compile(r"^(?:до\s+полудня|после\s+полудня|л[её]жа|стоя)", re.I)
_NUMBER = r"\d+(?:[.,]\d+)?"
_BOUND = re.compile(r"([<>]=?|[≤≥])\s*(" + _NUMBER + r")|(" + _NUMBER + r")\s*[-–—]\s*(" + _NUMBER + r")")
_COMMENT = re.compile(r"\bсм\.?\s*коммент", re.I)
_ANSWER = re.compile(r"\b(?:отрицательн\w*|положительн\w*|сомнительн\w*|(?:не\s+)?обнаружен\w*)\b", re.I)
_NUTRITION = re.compile(r"дефицит|недостаточн|адекватн|избыток", re.I)
_PERIOD = re.compile(r"\b(?:до|после)\s+полудня\b", re.I)
_TIMED = {"cortisol", "cortisol_immuno", "cortisone", "corticosterone"}


def _bands(text: str):
    # Split category labels without splitting the decimal commas in numbers.
    return re.split(r";|(?<=[^\d]),\s*(?=[<>≤≥\d])", text)


def printed_context(rest: str, following: List[str], date: str, value: float, *, censored: Any = None,
                    text_key: str | None = None) -> Dict[str, Any]:
    """Recognised scale/condition rows, with a unique printed grade when known."""
    rows = [s.strip() for s in _bands(rest) if _GRADE.search(s) and _BOUND.search(s)]
    # A table cell has a known owner. In flattened text the next lines may
    # precede the NEXT result, even if they look like a complete scale.
    answer = None
    continuation = None
    if text_key is not None:
        if _COMMENT.search(rest):
            return {"reference_withheld": True}
        periods = list(_PERIOD.finditer(rest))
        if periods:
            if text_key not in _TIMED:
                return {"reference_withheld": True}
            starts = [p.start() for p in periods] + [len(rest)]
            following = [rest[a:b] for a, b in zip(starts, starts[1:])] + following
            continuation = _PERIOD
        elif not rows and _BOUND.search(rest):
            return {}
        elif _ANSWER.search(rest):
            answer = None if rows else _ANSWER.search(rest)
            continuation = _ANSWER
        elif rows:
            continuation = _NUTRITION if _NUTRITION.search(rest) else re.compile("риск", re.I)
        else:
            # Only accept a detached block with a marker-specific signature.
            continuation = _PERIOD if text_key in _TIMED else {
                "vitamin_d": _NUTRITION,
                "aldosterone": re.compile(r"^(?:л[её]жа|стоя)\b", re.I),
            }.get(text_key)
            if not continuation:
                return {}
    conditions = []
    for line in following:
        raw = line.strip()
        if not raw:
            continue
        if continuation and not continuation.search(raw):
            break
        if "::" in raw:
            label, limits = raw.rsplit("::", 1)
            limits = re.sub(r"^менее\s+", "<", limits.strip(), flags=re.I)
            limits = re.sub(r"^более\s+", ">", limits, flags=re.I)
            if re.fullmatch(r"(?:" + _BOUND.pattern + r")" + r"(?:\s+[-–—]\s+[^0-9]+)?", limits.rstrip(" ,;")):
                rows.append((label.strip() + " " + limits).strip(" ,;"))
                continue
        if _GRADE.search(raw) and _BOUND.search(raw):
            rows.extend(s.strip() for s in _bands(raw) if _BOUND.search(s))
        elif _CONDITION.match(raw) and _BOUND.search(raw):
            conditions.append(raw)
        else:
            break
    if not rows and not conditions:
        return {}
    table: List[Dict[str, Any]] = []
    for raw in rows or conditions:
        # A one-sided sign glued to a range is an ambiguous printed scale,
        # not a one-sided bound followed by a meaningful grade label.
        if re.search(r"[<>≤≥]=?\s*" + _NUMBER + r"\s*[-–—]\s*" + _NUMBER, raw):
            continue
        match = _BOUND.search(raw)
        assert match is not None  # rows were selected by this same immutable regex
        sign, bound, low, high = match.groups()
        lo = float(low.replace(",", ".")) if low else None
        hi = float(high.replace(",", ".")) if high else None
        if bound:
            number = float(bound.replace(",", "."))
            if sign in (">", ">=", "≥"):
                lo = number
                fits = value > lo if sign == ">" else value >= lo
            else:
                hi = number
                fits = value < hi if sign == "<" else value <= hi
        else:
            fits = lo is not None and hi is not None and lo <= value <= hi
        label = (raw[:match.start()] + " " + raw[match.end():]).strip(" :-–—%;")
        table.append({"raw": raw, "label": label, "ref_low": lo, "ref_high": hi,
                      "relation": sign or "range", "matches": None if censored else fits})
    out: Dict[str, Any] = {"reference_table": table, "reference_kind": "scale" if rows else "conditional"}
    if rows:
        matched = [r for r in table if r["matches"]]
        if answer:
            printed = _ANSWER.fullmatch(matched[0]["label"]) if len(matched) == 1 else None
            if not printed or (printed[0].lower() != answer[0].lower() and
                               {printed[0].lower(), answer[0].lower()} != {"отрицательный", "не обнаружено"}):
                return {"reference_withheld": True}
        out["reference_grade"] = (matched[0]["label"] or None) if len(matched) == 1 else None
    elif len(date) >= 16:
        hour = int(date[11:13])
        fitting = [r for r in table if " ".join(r["raw"].lower().split()).startswith(
            "до полудня" if hour < 12 else "после полудня")]
        if len(fitting) == 1:
            out["selected_range"] = (fitting[0]["ref_low"], fitting[0]["ref_high"])
    return out
