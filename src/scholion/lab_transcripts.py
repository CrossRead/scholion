"""Printed laboratory cells kept outside the clinical time series.

A report can be legible without establishing a draw, a comparable scale or
a clinical interval. Retain the original strings and reconstruct them during
selfcheck. Never use a report date, filename or another row to fill a gap.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import core
from .i18n import t

_NUMBER = r"\d+(?:[.,]\d+)?"
_INT = r"(?:\d{1,3}(?: \d{3})+|\d+)"
_GATE = "Лимфоцит. гейт, % событий"
_RATIO = "Соотношение CD4/CD8"
_MICRO = "№ Микроорганизм Проба Норма"
_BALANCE = "№ Микроорганизм Баланс"
_GROUP = re.compile(r"^(.+?) 10(?:5|⁵) (?:клеток/грамм|кл/г)(?: |$)")
_MCHC = re.compile(r"(?mi)^(?P<label>[^\n\f]*?\(MCH[CС]\)) +(?P<unit>g/l|г/л) *"
                   r"(?P<value>\d+(?:[,.]\d+)?) +(?P<ref>\d+(?:[,.]\d+)? *[-–] *\d+(?:[,.]\d+)?) *$")


def _row(label, value, unit, pages, *, group="", reference="", balance=""):
    return {"label": label, "result_text": value, "unit": unit, "pages": pages,
            "group": group, "reference_text": reference, "balance": balance}


def _flow(page, text):
    grids = [grid for grid in page.extract_tables() if grid and grid[0] and grid[0][0] == _GATE]
    if len(grids) != 1 or len(grids[0]) < 2:
        return []
    rows = []
    seen = set()
    for block in grids[0]:
        if len(block) != 2 or not all(block):
            return []
        names, values = (cell.splitlines() for cell in block)
        if len(names) != len(values):
            return []
        gate = names[0] == _GATE
        if gate:
            if rows or len(names) != 1:
                return []
            group = ""
        else:
            group = names.pop(0)
            if not names or values.pop(0) != "% в гейте" or not group.endswith("антигены"):
                return []
        for label, value in zip(names, values):
            if (not re.fullmatch(_NUMBER, value) or not label or (group, label) in seen
                    or text.splitlines().count(f"{label} {value}") != 1):
                return []
            if label != _RATIO and float(value.replace(",", ".")) > 100:
                return []
            seen.add((group, label))
            rows.append(_row(label, value, "" if label == _RATIO else "%", [1], group=group))
    # Additional gated fractions can be stated only in the conclusion.
    for label, value in re.findall(r"(?<![\w+])((?:CD\d+[A-Za-z]*[+-]+){2,}) +\((" + _NUMBER + r")%\)", text):
        if float(value.replace(",", ".")) > 100 or ("phenotype", label) in seen:
            return []
        seen.add(("phenotype", label))
        rows.append(_row(label, value, "%", [1], group="phenotype"))
    return rows


def _microbes(page, first, last):
    """Use header positions, not whitespace: organism names can end with numbers."""
    words = page.extract_words()
    headers = [w for w in words if w["text"] == "Микроорганизм"]
    if len(headers) != 1:
        return []
    headings = sorted((w for w in words if abs(w["top"] - headers[0]["top"]) < 3), key=lambda w: w["x0"])
    if [w["text"] for w in headings[:5]] != ["№", "Микроорганизм", "Проба", "Норма", "№"]:
        return []
    sample, reference, plot = (w["x0"] for w in headings[2:5])
    lines = first.split(_MICRO, 1)[1].splitlines()[1:]
    balances = last.split(_BALANCE, 1)[1].splitlines()[1:]
    rows = []
    group = ""
    if len(lines) != len(balances) or not lines:
        return []
    for line, other in zip(lines, balances):
        head = _GROUP.match(line)
        if head:
            mirror = _GROUP.match(other)
            if not mirror or mirror[1] != head[1]:
                return []
            group = head[1]
            continue
        index = str(len(rows) + 1)
        if not group or not line.startswith(index+" ") or not line.endswith(" "+index):
            return []
        anchors = [w for w in words if w["x1"] < headings[1]["x0"] and w["text"] == index]
        if len(anchors) != 1:
            return []
        cells = sorted((w for w in words if abs(w["top"] - anchors[0]["top"]) < 3
                        and w["x0"] < plot - 1), key=lambda w: w["x0"])
        def column(left, right):
            return " ".join(w["text"] for w in cells if left <= w["x1"] < right)
        label = column(anchors[0]["x1"]+1, sample)
        value, ref = column(sample, reference), column(reference, plot)
        if (not label or line != f"{index} {label} {value} {ref} {index}"
                or not all(re.fullmatch(_INT, v) for v in (value, ref))):
            return []
        delta = re.fullmatch(re.escape(f"{index} {label} ") + r"(-?" + _INT + ") " + index, other)
        if not delta:
            return []
        rows.append(_row(label, value, "10⁵ клеток/г", [1, 4], group=group, reference=ref, balance=delta[1]))
    return rows


def _micro(pages, texts):
    if (len(texts) != 4 or texts[0].count(_MICRO) != 1 or texts[3].count(_BALANCE) != 1
            or any(f"Страница {i} из 4" not in p for i, p in enumerate(texts, 1))):
        return []
    names = [re.findall(r"(?m)^Ф\.И\.О\. пациента (.+)$", p) for p in texts]
    if len(names[0]) != 1 or names[3] != names[0] or any(n and n != names[0] for n in names):
        return []
    first, last = texts[0].split("Сумма:"), texts[3].split("Сумма:")
    if len(first) != 2 or len(last) != 2:
        return []
    rows = _microbes(pages[0], first[0], last[0])
    if not rows:
        return []
    grids = [grid for grid in pages[0].extract_tables()
             if any("Сумма:" in row for row in grid)]
    if len(grids) != 1:
        return []
    tail = [[v for v in row if v] for row in grids[0][-3:]]
    delta = last[1].partition("\n")[0].strip()
    if (len(tail) != 3 or len(tail[0]) != 3 or tail[0][0] != "Сумма:"
            or not all(re.fullmatch(_INT, x) for x in tail[0][1:]) or not re.fullmatch("-?"+_INT, delta)):
        return []
    def integer(value):
        return int(value.replace(" ", ""))
    for row in rows:
        if integer(row["result_text"]) - integer(row["reference_text"]) != integer(row["balance"]):
            return []
    if (not first[1].splitlines() or first[1].splitlines()[0].strip() != " ".join(tail[0][1:])
            or integer(tail[0][1]) - integer(tail[0][2]) != integer(delta)):
        return []
    rows.append(_row(tail[0][0], tail[0][1], "10⁵ клеток/г", [1, 4], reference=tail[0][2], balance=delta))
    for line, name, unit in zip(tail[1:], ("Плазмологен (по 16а)", "Эндотоксин (сумма)"), ("мкг/мл", "наномоль/мл")):
        if (len(line) < 4 or line[0] != name or line[3] != unit or
                texts[0].count(name) != 1 or
                f"{name} {line[1]} {line[2]}{unit}" not in texts[0] or
                not all(re.fullmatch(_NUMBER, x) for x in line[1:3])):
            return []
        rows.append(_row(name, line[1], unit, [1], reference=line[2]))
    return rows


def read(pages, texts):
    """An incomplete layout must stay in the review queue, never a partial success."""
    if not texts or len(pages) != len(texts):
        return "", []
    if any(re.search(r"(?im)^(?:Дата (?:взятия|забора)|Date of collection|Биоматериал:)", p) for p in texts):
        return "", []
    if (_GATE in texts[0] and sum(p.count(_GATE) for p in texts) == 1 and
            (len(texts) == 1 or (len(texts) == 2 and "Заключение:" in texts[1] and "%" not in texts[1]))):
        return "flow", _flow(pages[0], texts[0])
    if texts and _MICRO in texts[0]:
        return "micro", _micro(pages, texts)
    return "", []


def unitless_lactate(text):
    rows = [r for r in getattr(text, "rows", ()) if r.label == "Лактат"]
    if len(rows) == 1 and not rows[0].unit and re.fullmatch(r"[<>≤≥]? *\d+(?:[,.]\d+)?", rows[0].result or ""):
        return rows[0]
    return None


def discrepant_scale(text, full):
    matches = list(_MCHC.finditer(text))
    if len(matches) != 1 or full.count(matches[0][0]) != 1:
        return []
    match = matches[0]
    page = full[:full.index(match[0])].count("\f")+1
    return [_row(match["label"], match["value"], match["unit"], [page], reference=match["ref"])]


def create(kind, rows, path, date=None):
    table = {"kind": kind, "rows": rows, "path": str(Path(path).resolve()), "date": date,
             "limitation": {"mchc": "scale", "lactate": "unit"}.get(kind, "draw")}
    if kind == "micro":
        sums = {}
        for key in ("result_text", "reference_text", "balance"):
            actual = sum(int(row[key].replace(" ", "")) for row in rows[:-3])
            printed = int(rows[-3][key].replace(" ", ""))
            if actual != printed:
                sums[key] = {"printed": printed, "sum": actual}
        if sums:
            table["differences"] = sums
    return table


def matches(saved, table):
    return {k: v for k, v in saved.items() if k != "path"} == {k: v for k, v in table.items() if k != "path"}


def describe(table):
    note = t("labs.table."+table["limitation"])
    for column, numbers in table.get("differences", {}).items():
        note += " " + t("labs.table.discrepancy", column=t("labs.table."+column), **numbers)
    return note


def view():
    result = []
    for digest, table in core.labs().get("source_tables", {}).items():
        result.append({"kind": table["kind"], "title": t("labs.table."+table["kind"]),
                       "note": describe(table), "date": table.get("date"),
                       "file": Path(table["path"]).name, "source_sha256": digest, "rows": table["rows"]})
    return result
