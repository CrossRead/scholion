"""Column-aware reader for Russian blood panels with an explicit draw and order.

Keep the original page text intact for other PDF consumers. Only exact
(label, printed unit, assay where needed) pairs can enter a numeric series.
"""
from __future__ import annotations

import re
from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from typing import Any

from . import core, lab_cells
from .lab_cells import Row
from .reference_tables import printed_context

# A PDF font may omit the number sign. Require a delimiter in that case.
# The identifier must be readable after the colon, never taken from a CID.
_ORDER = re.compile(r"Заявка[ \t]*(?:№[ \t]*:?|(?:\(cid:\d+\)[ \t]*)?:)[ \t]*([\w-]+)", re.I)
_PATIENT = re.compile(r"Ф\.И\.О\.:\s*([а-яё-]+) +([а-яё-]+)\.? +([а-яё-]+)", re.I)
_MATERIAL = re.compile(r"Биоматериал:\s*(Кровь цельная|Кровь|Сыворотка|Плазма)", re.I)
_DRAW = re.compile(r"Дата взятия биоматериала:\s*(\d{2}\.\d{2}\.\d{4})(?: +(\d\d?:\d\d))?", re.I)
_NUMBER = r"(?:\d{1,3}(?: \d{3})+|\d+)(?:[.,]\d+)?"
_RESULT = re.compile(r"([<>]=?|[≤≥])?\s*(" + _NUMBER + r")")
_RANGE = re.compile(rf"({_NUMBER})\s*[-–—]\s*({_NUMBER})")
_BOUND = re.compile(rf"([<>]=?|[≤≥]|до\b|менее\b|не более\b)\s*({_NUMBER})", re.I)
_DEFAULT = re.compile(r"^[ \t]*по умолчанию\s*[:–-]?\s*([^\n;]+)", re.I | re.M)
_ELEMENT = re.compile(r"([а-яёА-ЯЁ-]+ \([A-Z][a-z]?\)) ")
_RHEO = re.compile(rf"(.+?) ([<>]?\s*{_NUMBER}) (?:повышено |понижено )?"
                   rf"((?:[<>] *{_NUMBER}|{_NUMBER} *[-–] *{_NUMBER}))(?: (\S+))?")
_ASSAYS = {"cortisol", "estradiol", "progesterone", "testosterone"}


class BloodReport(str):
    """Text with transient PDF cells. Never serialize the raw page into a point."""
    rows: list[Row]
    stamp: str
    problem: str
    unknown: list[dict]
    conflicting_markers: set[str]


def _clean(s):
    return " ".join((s or "").split())


def _norm(s):
    compact = re.sub(r"\s+", "", s.casefold().replace("ё", "е").replace("igм", "igm"))
    return compact.replace("т3", "t3").replace("/рt3", "/rt3")


def _cells(tables, page, assay):
    for table in tables:
        header = None
        for cells in table:
            row = [_clean(x) for x in cells]
            if not row:
                continue
            if row[0].casefold() == "показатель":
                columns = [c.casefold() for c in row]
                values = [i for i, c in enumerate(columns) if c.startswith("результат")]
                units = [i for i, c in enumerate(columns) if c.startswith("ед")]
                refs = [i for i, c in enumerate(columns) if c.startswith(("норм", "референ"))]
                if len(values) != 1 or len(refs) != 1 or len(units) > 1:
                    header = None
                    yield Row(row[0], "", "", "", page)
                    continue
                header = (values[0], units[0] if units else None, refs[0], len(row),
                          row[values[0]][len("результат"):].strip())
                continue
            if not header or not any(row[1:]):
                continue
            v, u, r, width, default = header
            if len(row) != width:
                yield Row(row[0], "", "", "", page)
                continue
            label = re.sub(r"^\d+\.\s+", "", row[0])
            comment = next((row[j] for j, c in enumerate(columns) if c.startswith("коммент")), "")
            yield Row(label, row[v], row[u] if u is not None else default,
                      (cells[r] or "").strip(), page, assay, comment=comment)


def _unruled(text, page):
    lines = [_clean(line) for line in text.splitlines()]
    if "микро- и макроэлементы" in text.lower():
        for line in lines:
            starts = list(_ELEMENT.finditer(line))
            for j, match in enumerate(starts):
                end = starts[j + 1].start() if j + 1 < len(starts) else len(line)
                tail = line[match.end():end].strip()
                # A space may separate thousands in the reference, not columns.
                m = re.fullmatch(r"([<>]?\s*\d+(?:[.,]\d+)?) (.+) (мк?г/л)", tail)
                if m and (_RANGE.fullmatch(m[2]) or _BOUND.fullmatch(m[2])):
                    yield Row(match[1], m[1], m[3], m[2], page)
                else:
                    yield Row(match[1], "", "", "", page)
    if "Вязкость цельной крови" in text:
        active = False
        for line in lines:
            if line.startswith("Вязкость цельной крови"):
                active = True
            if active and line.startswith(("Результат", "Стр.", "Дата ")):
                break
            if active and line:
                m = _RHEO.fullmatch(line)
                if m:
                    yield Row(m[1], m[2], m[4] or "", m[3], page)
                else:
                    yield Row("Вязкость", "", "", "", page)
    if "Индексы жирных кислот" in text:
        for i, line in enumerate(lines):
            if not line.startswith("Индекс "):
                continue
            if line.startswith("Индекс омега-3 (ЭПК+ДГК :") and i + 2 < len(lines) and lines[i + 2].startswith("ЖК)"):
                m = re.fullmatch(r"([<>]?\s*\d+(?:[.,]\d+)?) %", lines[i + 1])
                yield Row("Индекс омега-3 (ЭПК+ДГК : ЖК)", m[1] if m else "", "%", "", page)
                continue
            m = re.fullmatch(r"(Индекс .+?) \* ([<>]?\s*\d+(?:[.,]\d+)?)(?: (.*))?", line)
            if not m:
                yield Row("Индекс", "", "", "", page)
                continue
            rest = m[3] or ""
            unit = "%" if rest.endswith(" %") else "индекс значения"
            ref = re.search(rf"({_NUMBER} *- *{_NUMBER})$", rest.removesuffix(" %"))
            reference = ref[1] if ref else ""
            if m[1] == "Индекс ПНЖК : НЖК":
                bands = []
                split_unit = (0 < i < len(lines) - 1 and lines[i - 1] == "индекс"
                              and lines[i + 1] == "значения" and "::" in rest)
                offset = 2 if split_unit else 1
                if "::" in rest:
                    # The first category can sit above the measured value, the
                    # middle one on its row. Never reach across another index.
                    if i >= offset and lines[i - offset].startswith("::"):
                        bands.append(lines[i - offset])
                    bands.append("::" + rest.split("::", 1)[1])
                for item in lines[i + offset:i + 10]:
                    if "::" not in item or item.startswith(("Индекс ", "Показатель", "Дата ")):
                        break
                    bands.append(item)
                if bands:
                    reference = "\n".join(bands)
            yield Row(m[1], m[2], unit, reference, page)


_HOMA = re.compile(
    r"^Индекс инсулинорезистентности[ \t]+([<>]?\s*\d+(?:[.,]\d+)?)[ \t]+Ед\.?[ \t]+([^\n]+)\n"
    r"[ \t]*[НH][ОO][МM][АA][-–][IИ][RР][ \t]*\r?\n[ \t]*Метод выполнения:[ \t]*Расч[её]тный[ \t]*$",
    re.I | re.M)


def _printed_indices(text, page):
    for match in _HOMA.finditer(text):
        ref = _clean(match[2])
        if _RANGE.fullmatch(ref) or _BOUND.fullmatch(ref):
            yield Row("HOMA-IR", _clean(match[1]), "Ед", ref, page)


def _column_agrees(pg, rows):
    """Without ruling, require an independent match under the result headings."""
    words = pg.extract_words()
    headers = [w for w in words if w["text"].casefold() == "результат"]
    if not headers:
        return False
    top = min(w["top"] for w in headers)
    columns = [w for w in headers if abs(w["top"] - top) < 3]
    bottom = min((w["top"] for w in words if w["top"] > top + 3 and
                  w["text"] in {"Результат", "Стр.", "Дата"}), default=float("inf"))
    numbers = [w for w in words if top < w["top"] < bottom and _RESULT.fullmatch(w["text"])
               and any(h["x0"] <= (w["x0"] + w["x1"]) / 2 <= h["x1"] for h in columns)]
    numbers.sort(key=lambda w: (w["top"], w["x0"]))
    return [w["text"] for w in numbers] == [r.result for r in rows]


def _borderless_panel(pg, page, assay):
    """Only accept complete single-line rows under one verified set of headings."""
    words = sorted(pg.extract_words(), key=lambda w: (w["top"], w["x0"]))
    lines: list[list[dict]] = []
    for word in words:
        if not lines or word["top"] - lines[-1][0]["top"] > 2:
            lines.append([])
        lines[-1].append(word)
    for line in lines:
        line.sort(key=lambda w: w["x0"])
    headings = [i for i, line in enumerate(lines) if any(w["text"] == "Результат" for w in line)]
    if len(headings) != 1:
        return
    header = lines[headings[0]]
    if [w["text"] for w in header] != ["Показатель", "Результат", "Ед.", "изм.", "Нормы"]:
        return
    result, unit = header[1], header[2]
    for line in lines[headings[0] + 1:]:
        if " ".join(w["text"] for w in line).startswith("Индекс инсулинорезистентности "):
            # Validated separately with its printed acronym and method.
            continue
        if line[0]["text"] in ("Дата", "Стр.", "Заявка", "Биоматериал:"):
            break
        # A reference, a flag or an extra number cannot fill an empty result.
        cells = [i for i, w in enumerate(line)
                 if result["x0"] <= (w["x0"] + w["x1"]) / 2 <= result["x1"]]
        if not cells and not any(_RESULT.fullmatch(w["text"]) for w in line):
            continue
        if len(cells) == 1 and cells[0] > 0:
            i = cells[0]
            label = " ".join(w["text"] for w in line[:i])
            ref = " ".join(w["text"] for w in line[i + 2:])
            if (i + 2 < len(line) and line[i - 1]["x1"] <= result["x0"]
                    and _RESULT.fullmatch(line[i]["text"]) and line[i]["x1"] < unit["x0"]
                    and abs(line[i + 1]["x0"] - unit["x0"]) <= 3
                    and line[i + 1]["x1"] <= line[i + 2]["x0"]
                    and (_RANGE.fullmatch(ref) or _BOUND.fullmatch(ref))):
                yield Row(label, line[i]["text"], line[i + 1]["text"], ref, page, assay)
                continue
        yield Row("Показатель", "", "", "", page)


def read(pages, texts) -> str:
    raw = "\f".join(texts)
    if not (_ORDER.search(raw) and _DRAW.search(raw) and _MATERIAL.search(raw)
            and re.search(r"(?:Показатель|Элемент)\s+(?:Результат|Ед\. изм\.)", raw)):
        if not re.search(r"Показатель\s+Результат|Результат\s+Норм[аы]\s+Представление", raw):
            return raw
        extended = lab_cells.CellText(raw)
        extended.cells = []
        for n, pg in enumerate(pages, 1):
            tables = pg.extract_tables()
            extended.cells.extend(_cells(tables, n, ""))
            extended.cells.extend(lab_cells.grids(tables, n))
        return extended
    report = BloodReport(raw)
    report.conflicting_markers = set()
    report.rows, report.unknown, report.problem, report.stamp = [], [], "", ""
    order = None
    specimen = ""
    identities = set()
    previous_header = None
    previous_assay = ""
    for page, (pg, text) in enumerate(zip(pages, texts), 1):
        orders = set(_ORDER.findall(text))
        draws = _DRAW.findall(text)
        patients = _PATIENT.findall(text.casefold())
        if not text.strip():
            report.problem = "unreadable_or_derived_page"
            break
        if draws:
            material = _MATERIAL.search(text)
            if (len(draws) != 1 or len(orders) != 1 or not material
                    or text.casefold().count("биоматериал:") != 1):
                report.problem = "ambiguous_form_header"
                break
            specimen = material[1].casefold()
            day, clock = draws[0]
            try:
                stamp = datetime.strptime(day, "%d.%m.%Y").date().isoformat()
                if clock:
                    stamp += datetime.strptime(clock, "%H:%M").strftime("T%H:%M")
            except ValueError:
                report.problem = "invalid_section_date"
                break
            if report.stamp and stamp != report.stamp:
                report.problem = "several_draw_dates"
                break
            if order and order not in orders and not (patients and identities):
                report.problem = "ambiguous_form_boundary"
                break
            report.stamp, order = stamp, next(iter(orders))
            identities.update(patients)
            if len(identities) > 1:
                report.problem = "ambiguous_form_boundary"
                break
        elif not order or orders != {order} or "Биоматериал:" in text:
            if order and not orders and text.strip().startswith("Дата выполнения анализа") and not re.search(
                    r"Показатель|\d+,\d+|Биоматериал", text):
                continue
            report.problem = "conflicting_continuation"
            break
        elif patients and identities and not any(
                n == a and f.startswith(b) and p.startswith(c)
                for n, f, p in identities for a, b, c in patients):
            report.problem = "conflicting_continuation"
            break
        assay = ""
        if re.search("иммуноанализ|иммунотест", text, re.I):
            assay = "immuno"
        if re.search("Стероидный профиль|тандемная масс-спектрометрия", text, re.I):
            assay = "ms" if not assay else ""
        tables = pg.extract_tables()
        if (not draws and previous_header and tables and tables[0]
                and len(tables[0][0]) == len(previous_header)
                and _clean(tables[0][0][0]).lower() != "показатель"
                and not (assay and assay != previous_assay)):
            tables = [[previous_header, *tables[0]], *tables[1:]]
            assay = previous_assay
        previous_header = next((t[0] for t in reversed(tables) if t and t[0]
                                and _clean(t[0][0]).lower() == "показатель"), None)
        previous_assay = assay
        rows = list(_cells(tables, page, assay))
        rows.extend(lab_cells.grids(tables, page))
        if not rows:
            rows = list(_unruled(text, page))
            if rows and not _column_agrees(pg, rows):
                report.unknown.append({"label": "Показатель", "unit": "", "page": page})
                continue
        # A complete labelled result plus the index acronym and method
        # can survive extraction even where the grid ends before this row.
        if not rows and "Показатель Результат Ед. изм. Нормы" in _clean(text):
            rows = list(_borderless_panel(pg, page, assay))
        if "Показатель Результат" in text and re.search(
                r"17-OH-прегненолон|17-ОН-прогестерон|25-гидрокси-витамин D3|мкмоль/\s", text):
            additions = list(lab_cells.wrapped(pg, page, assay))
            rows = [r for r in rows if not any(r.label == a.label and r.result == a.result and
                                                r.unit == "мкмоль/" for a in additions)]
            rows.extend(a for a in additions if not any(r.label == a.label and r.result == a.result and
                                                          r.unit == a.unit for r in rows))
        rows.extend(_printed_indices(text, page))
        if not rows and "Показатель" in text and re.search(r"\d+,\d+", text):
            report.unknown.append({"label": "Показатель", "unit": "", "page": page})
        report.rows.extend(replace(row, specimen=specimen) for row in rows)
    return report


def _point(row: Row, spec: dict, date: str, codes: dict[str, str], key="") -> dict[str, Any] | None:
    titer = key in ("anti_reticulin_iga", "anti_reticulin_igg")
    text = row.result
    if titer:
        if not re.fullmatch(r"(?:[<>]=?|[≤≥])?\s*1:[1-9]\d*", text):
            return None
        text = text.replace("1:", "")
    result = _RESULT.fullmatch(text)
    if not result:
        return None
    unit = _norm(row.unit)
    # Strict aliases are checked before this point. Only the shared converter
    # may transform quantities, including both ends of a printed interval.
    spelling = {"отн.ед.": "U", "сек.": "s", "индексзначения": "{index}"}.get(unit, row.unit)
    spelling = lab_cells.spelling(key, spelling)
    canonical = bool(spec.get("unit"))
    if canonical and not core.resolve_unit(spec, spelling).get("ok"):
        return None

    def number(s):
        raw = float(s.replace(" ", "").replace(",", "."))
        if not canonical:
            return raw
        converted = core.convert_to_canonical(spec, spelling, raw)["value"]
        return lab_cells.rounded(converted) if converted != raw and spec.get("units") else converted

    value = number(result[2])
    data: dict[str, Any] = {"value": value, "ref_low": None, "ref_high": None,
                            "source_record": lab_cells.cell_context(row, date)}
    if titer:
        data["source_record"]["titer"] = [1, int(result[2])]
    if key == "egfr_ckdepi":
        from .ingest_labs import _renal_method
        data["method"] = _renal_method(row.label)
    if spec.get("unit_from_form"):
        # Use the same unit codes as free text, retaining the original in provenance.
        data["unit"] = codes.get(_norm(spelling), spelling)
    data["source_record"]["material"] = row.specimen
    material = {"сыворотка": "serum", "плазма": "plasma", "кровь цельная": "whole_blood"}.get(row.specimen)
    if material:
        data.update(specimen=material, specimen_source="form_header")
    if key == "vitamin_d3_25oh":
        data["source_record"]["analyte"] = "25-OH D3"
    if row.assay:
        data["source_record"]["assay"] = row.assay
    if result[1]:
        data["censored"] = core.lab_comparator(result[1])
    ref = _clean(row.reference)
    if titer:
        ref = ref.replace("1:", "") if re.fullmatch(r"[<>]=?\s*1:[1-9]\d*", ref) else ""
    grouped = lab_cells.group_interval(row.reference, date)
    if grouped:
        ref = grouped
        data["source_record"]["reference_basis"] = "printed_group"
    defaults = _DEFAULT.findall(row.reference.strip())
    if len(defaults) == 1 and re.search(r"триместр", row.reference, re.I):
        ref = _clean(defaults[0])
        data["source_record"]["reference_basis"] = "printed_default"
    bounds, bound = _RANGE.fullmatch(ref), _BOUND.fullmatch(ref)
    if bound and bound[1][0] in "<>≤≥":
        data["source_record"]["relation"] = core.lab_comparator(bound[1])
    if bounds and number(bounds[1]) <= number(bounds[2]):
        data.update(ref_low=number(bounds[1]), ref_high=number(bounds[2]))
    elif bound:
        data["ref_low" if bound[1] in (">", ">=", "≥") else "ref_high"] = number(bound[2])
    elif ref:
        # Never choose the first age, phase or interpretation band as a normal range.
        raw_value = float(result[2].replace(" ", "").replace(",", "."))
        context = printed_context("", lab_cells.reference_lines(row.reference, date), date, raw_value,
                                  censored=result[1])
        data.update(context)
        selected = data.pop("selected_range", (None, None))
        data["ref_low"], data["ref_high"] = (number(str(v)) if v is not None else None for v in selected)
        if data["ref_low"] is None and data["ref_high"] is None:
            data["reference_withheld"] = True
    if (row.comment and not data.get("reference_grade") and
            re.fullmatch(r"повышено|понижено|очень высокий уровень|высокий уровень|пограничный уровень|"
                         r"оптимальная концентрация|недостаточность|дефицит", row.comment, re.I)):
        data["printed_comment"] = row.comment
    if ref and re.search(r"реб[её]н|новорожд|ходьб|поко[йея]", ref, re.I):
        data.update(ref_low=None, ref_high=None, reference_withheld=True)
    return data


def measurements(report: BloodReport, markers: dict, origin="") -> dict[str, Any]:
    if report.problem:
        return {}
    rules = core._read_knowledge_raw("lab_blood_tables.json")["markers"]
    index: dict[tuple[str, str], list[str]] = {}
    for marker, pairs in rules.items():
        for label, unit in pairs["aliases"]:
            index.setdefault((_norm(label), _norm(unit)), []).append(marker)
    found: dict[str, Any] = {}
    codes = {_norm(label): code for code, entry in core._read_knowledge_raw("units.json")["units"].items()
             for label in [code, *entry.get("label", {}).values()] if label}
    conflicts: set[str] = set()
    report.conflicting_markers = conflicts
    for row in report.rows:
        if not row.assay and re.search(r"\(Ответ (?:ИХЛА|Иммунохимия)\)", str(origin), re.I):
            row = replace(row, assay="immuno")
        options = index.get((_norm(row.label), _norm(row.unit)), [])
        special = lab_cells._PAIRS.get((row.label, row.unit))
        if special:
            options = [special]
        embedded = lab_cells.embedded(row)
        if embedded:
            options = [embedded[0]]
            row = replace(row, unit=embedded[1])
        if row.specimen == "urine":
            options = [k for k in options if k in lab_cells.URINE]
        elif any(k in lab_cells.URINE for k in options):
            continue
        options = [k for k in options if k in markers
                   and (not k.endswith("_serum_mass") or row.specimen == "сыворотка") and (
            k.removesuffix("_immuno") not in _ASSAYS or
            row.assay == ("immuno" if k.endswith("_immuno") else "ms"))]
        key = options[0] if len(options) == 1 else None
        point = _point(row, markers[key], report.stamp, codes, key) if key else None
        if key and point:
            if key in conflicts:
                continue
            if key not in found:
                found[key] = point
                continue
            previous = found[key]
            if all(previous.get(k) == point.get(k) for k in ("value", "unit", "censored", "method", "specimen")):
                source = previous["source_record"]
                if row.page not in source["pages"]:
                    source["pages"].append(row.page)
                if row.reference != source["reference"]:
                    source.setdefault("other_references", []).append({"page": row.page, "reference": row.reference})
                    previous.update(ref_low=None, ref_high=None, reference_withheld=True)
                    previous.pop("reference_grade", None)
                continue
            conflicts.add(key)
            del found[key]
            continue
        issue = {"label": row.label[:120], "unit": row.unit[:32], "page": row.page}
        if issue not in report.unknown:
            report.unknown.append(issue)
    form_id = sha256(report.encode("utf-8")).hexdigest()
    for measurement in found.values():
        measurement["form_id"] = form_id
    return found
