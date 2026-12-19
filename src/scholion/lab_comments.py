"""Verify named scales printed on a companion sheet of the same sample.

Only previously cited PDFs can supply a scale. Never copy clinical advice
from the comment or transform a category into a numerical normal interval.
"""
from __future__ import annotations

import re

from . import core


_TITLES = {
    "tetanus_igg": r"Антитела к возбудителю столбняка \(Clostridium tetani\)",
    "diphtheriae_ab_iu_ml": r"Антитела к дифтерийной палочке, Corynebacterium diphtheriae(?: ME/мл)?",
}


def sources(stamp):
    results = set()
    for marker in core.labs().get("markers", {}).values():
        for point in marker.get("series", ()):
            if point.get("date") != stamp:
                continue
            ref = point.get("source_record") or {}
            path, digest = ref.get("path"), ref.get("source_sha256")
            if isinstance(path, str) and isinstance(digest, str) and re.fullmatch("[a-f0-9]{64}", digest):
                results.add((path, digest))
    return sorted(results)


def _identity(text, stamp):
    from . import ingest_labs, lab_pdf_tables as pdf
    if (len(stamp) != 16 or getattr(text, "problem", "") or "\f" in text
            or ingest_labs._form_stamps(text) != [stamp]):
        return None
    names = pdf._PATIENT.findall(text.casefold())
    orders = pdf._ORDER.findall(text)
    if (len(names) != 1 or min(map(len, names[0])) < 2 or len(orders) != 1
            or text.count("Биоматериал:") != 1
            or not re.search(r"(?m)^Биоматериал: Кровь \(сыворотка\)(?:;|$)", text)):
        return None
    return names[0], orders[0]


_N = r"\d+(?:[.,]\d+)?"
_BAND = re.compile(rf"([<>]?)({_N})(?: *[-–] *({_N}))? +МЕ/мл *-? *([^.,]+)")
_LABELS = {
    "tetanus_igg": ("Иммунитет отсутствует", "Иммунитет под сомнением",
                    "Имеется кратковременный иммунитет", "Имеется иммунитет",
                    "Имеется долговременный иммунитет", "Имеется долговременный иммунитет"),
    "diphtheriae_ab_iu_ml": ("нет протективного уровня антител",
                            "недостаточный уровень протективных антител",
                            "протективный уровень антител", "высокий уровень протективных антител"),
}


def _block(lines, key):
    rows = []
    labels = _LABELS[key]
    for i, label in enumerate(labels):
        if i >= len(lines):
            return None
        match = _BAND.match(lines[i])
        if not match or match[4].strip() != label:
            return None
        op, first, last = match.group(1, 2, 3)
        if i == 0:
            if op != "<" or last:
                return None
        elif i == len(labels) - 1:
            if op != ">" or last:
                return None
        elif not last or (op and not (key == "tetanus_igg" and i == 1 and op == ">")):
            return None
        low = None if op == "<" else float(first.replace(",", "."))
        high = None if op == ">" and not last else float((last or first).replace(",", "."))
        if low is not None and high is not None and low >= high:
            return None
        if rows and (low < rows[-1]["ref_high"] or
                     (low == rows[-1]["ref_high"] and i > 1 and last)):
            return None
        rows.append({"raw": match[0], "label": label, "ref_low": low, "ref_high": high,
                     "relation": op or "range", "matches": None})
    if len(lines) > len(rows) and _BAND.match(lines[len(rows)]):
        return None
    return rows


def companion(key, stamp, original, reading, files):
    """Keep ambiguous inequalities as such, including overlapping possible bands."""
    identity = _identity(original, stamp)
    if not identity:
        return {}
    table = None
    used = []
    for digest, text in files:
        if _identity(text, stamp) != identity:
            continue
        body = text.partition("Комментарии к пробе:\n")[2]
        lines = body.splitlines()
        for i, line in enumerate(lines):
            if not re.fullmatch(_TITLES[key] + r" *:", line):
                continue
            candidate = _block(lines[i+1:], key)
            if not candidate or (table and any(
                    left[field] != right[field] for left, right in zip(candidate, table)
                    for field in ("relation", "ref_low", "ref_high", "label"))):
                return {}
            table = candidate
            if digest not in used:
                used.append(digest)
    if not table:
        return {}
    value, sign = reading["value"], reading.get("censored")
    possible = []
    for row in table:
        lo, hi, op = row["ref_low"], row["ref_high"], row["relation"]
        below = lo is not None and (value < lo or (value == lo and op == ">"))
        above = hi is not None and (value > hi or (value == hi and op == "<"))
        if not sign:
            if op == ">" and hi is not None and not (above or below):
                # A sign attached to a two-sided range is not a clear interval.
                return {}
            row["matches"] = not (above or below)
            if row["matches"]:
                possible.append(row)
        elif sign in (">", "≥", ">=") and not above and not (sign == ">" and value == hi):
            possible.append(row)
    if not possible:
        return {}
    context = {"comment_sources": [{"source_sha256": d, "pages": [1]} for d in used],
               "reference_table": table, "reference_kind": "scale", "reference_withheld": True}
    if not sign and len(possible) == 1:
        context["reference_grade"] = possible[0]["label"]
    elif sign:
        context["possible_categories"] = list(dict.fromkeys(r["label"] for r in possible))
    return context
