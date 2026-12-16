"""Lossless row adapters. Do not infer identity or units from adjacent results."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from . import core


@dataclass(frozen=True)
class Row:
    label: str
    result: str
    unit: str
    reference: str
    page: int
    assay: str = ""
    specimen: str = ""
    section: str = ""
    comment: str = ""


class CellText(str):
    """Keep the original text for non-lab readers and all unrecognised assays."""
    cells: list[Row]


def join_vitamin_d(text):
    """Only the complete sandwich of label, measured unit and qualifier."""
    return re.sub(r"(?im)^Витамин 25-ОН D\n((?:[<>]=?|[≤≥])? *\d+(?:[.,]\d+)? +нг/мл)\n"
                  r"\(25-гидроксикальциферол\), ВЭЖХ-МС/МС *$", r"Витамин 25-ОН D \1", text)


def rounded(value):
    """The precision used when the text importer changes the printed scale."""
    return round(value, 2 if abs(value) >= 1 else 4) if value is not None else None


def clean(text):
    return " ".join((text or "").split())


# These table labels contain their own units. Match the complete bilingual
# label, including the translated unit. A conflicting translation is not a match.
_EMBEDDED = {
    "Лейкоциты (WBC) 10е9/l": ("wbc", "10*9/L"),
    "Эритроциты (RBC) 10е12/l": ("rbc", "10*12/L"),
    "Тромбоциты (PLT) 10е9/l": ("platelets", "10*9/L"),
    "Ширина распространения тромбоцитов по объему (PDW) %": ("pdw_percent", "%"),
    "Палочкоядерные/sticks %": ("band_neut", "%"),
    "Сегментоядерные/segmented %": ("seg_neut", "%"),
    "Базофилы/basophils %": ("baso_pct", "%"),
    "Эозинофилы/eosinophils %": ("eos_pct", "%"),
    "Лимфoциты/lymphocytes %": ("lymph_pct", "%"),
    "Лимфоциты/lymphocytes %": ("lymph_pct", "%"),
    "Моноциты/monocytes %": ("mono_pct", "%"),
    "Аланинаминотрансфераза (АЛТ)/SGPT, Alanine aminotransferase, Ед/л": ("alt", "U/L"),
    "Аспартатаминотрансфераза (АСТ)/AST, SGOT, Aspartate aminotransferase, Ед/л": ("ast", "U/L"),
    "СРБ (CRP ), мг/л": ("crp", "mg/L"),
    "Креатинин/Creatinine, мкмоль/л": ("creatinine", "umol/L"),
    "Глюкоза/Glucose, ммоль/л": ("glucose", "mmol/L"),
    "Гликозилированный гемоглобин/Glycated hemoglobin, %": ("hba1c", "%"),
    "Холестерин/Сholesterol, ммоль/л (mmol / l)": ("cholesterol_total", "mmol/L"),
    "Триглицериды/Triglyceride, ммоль/л (mmol / l)": ("triglycerides", "mmol/L"),
    "Холестерин ЛПВП, ммоль/л / HDL cholesterol, mmol / l": ("hdl", "mmol/L"),
    "Холестерин ЛПНП, ммоль/л / LDL cholesterol, mmol / l": ("ldl", "mmol/L"),
    "Холестерин ЛПОНП, ммоль/л / VLDL cholesterol, mmol / l": ("vldl", "mmol/L"),
    "СКФ (CKD-EPI), мл/мин/1,73 м^2": ("egfr_ckdepi", "mL/min/{1.73_m2}"),
}


def embedded(row):
    return _EMBEDDED.get(row.label) if row.section and not row.unit else None


def grids(tables, page):
    for table in tables:
        if not table:
            continue
        header = [clean(c) for c in table[0]]
        expanded = False
        for line in table:
            cells = list(map(clean, line))
            if len(cells) != 7:
                continue
            if cells[3] == "Результат":
                expanded = cells == ["Биохимический анализ крови", "", "", "Результат", "Нормы", "Представление", ""]
            elif expanded and cells[0] in _EMBEDDED and not any((cells[1], cells[2], cells[6])):
                yield Row(cells[0], cells[3], "", cells[4], page, section="Биохимический анализ крови", comment=cells[5])
        if (len(header) == 4 and header[1:] in (["Результат", "Норма", "Представление"],
                                                ["Результат", "Нормы", "Представление"])):
            for cells in table[1:]:
                if len(cells) == 4 and clean(cells[0]) in _EMBEDDED:
                    yield Row(clean(cells[0]), clean(cells[1]), "", clean(cells[2]), page,
                              section=header[0], comment=clean(cells[3]))
        if len(header) == 8 and header[:4] == header[4:] == ["Ед. Показатель Результат Норма изм.", "", "", ""]:
            for cells in table[1:]:
                if len(cells) == 8:
                    for offset in (0, 4):
                        label, unit, value, ref = map(clean, cells[offset:offset + 4])
                        if label and unit and value:
                            yield Row(label, value, unit, ref, page)


def group_interval(reference, date):
    """An explicit adult sex/age group in a single reference cell, never a nearby line."""
    from .lab_pdf_tables import _RANGE, _BOUND
    profile = core.metrics_json().get("profile") or {}
    sex = core.profile_sex_of(profile.get("sex"))
    age = core.age_from(profile, on=date)
    if sex not in ("male", "female") or age is None or age < 18:
        return None
    options = []
    active = False
    for line in reference.splitlines():
        raw = clean(line).casefold()
        prefix = re.match(r"^(мужчин[аы]?|женщин[аы]?)\b\s*:?\s*", raw)
        if prefix:
            active = prefix[1].startswith("муж") == (sex == "male")
            raw = raw[prefix.end():]
        elif not re.match(r"^(?:\d|старше|от )", raw):
            active = False
        if not active or not raw:
            continue
        raw = re.sub(r"^\((\d+[-–—]\d+\s*(?:лет|года?))\)\s*:", r"\1:", raw)
        band = re.match(r"^(\d+)\s*[-–—]\s*(\d+)\s*(?:лет|год[а]?)\s*:\s*", raw)
        over = re.match(r"^\(?(старше|от)\s+(\d+)(?:\s*лет)?\)?\s*:\s*", raw)
        if band:
            if not int(band[1]) <= age <= int(band[2]):
                continue
            raw = raw[band.end():]
        elif over:
            if age < int(over[2]) or (over[1] == "старше" and age == int(over[2])):
                continue
            raw = raw[over.end():]
        elif not prefix:
            active = False
            continue
        if _RANGE.fullmatch(raw) or _BOUND.fullmatch(raw):
            options.append(raw)
        else:
            return None
    return options[0] if len(options) == 1 else None


def scale_lines(reference):
    """Rejoin only within a known cell. Keep a split decimal comma intact."""
    text = clean(reference)
    return [s.strip(" ,") for s in re.split(r";|(?<=[^\d]),\s*(?=[<>≤≥\d])", text) if s.strip(" ,")]


def cell_context(row: Row, date: str) -> dict[str, Any]:
    return {"label": row.label, "result": row.result, "reference": row.reference,
            "pages": [row.page], "unit": row.unit, "draw_date": date, "material": row.specimen,
            **({"comment": row.comment} if row.comment else {}),
            **({"table": row.section} if row.section else {})}


def reference_lines(reference, date):
    lines = reference.strip().splitlines()
    if lines and re.search(r"(?im)^(?:дети|возраст) до \d+ года", reference):
        age = core.age_from(core.metrics_json().get("profile") or {}, on=date)
        if age is None:
            return []
        if "Взрослые:" in lines and age >= 18:
            start = lines.index("Взрослые:") + 1
            end = next((i for i in range(start, len(lines))
                        if re.match(r"(?:дети|возраст) до ", lines[i].strip(), re.I)), None)
            if end is None:
                return []
            lines = lines[start:end]
        else:
            starts = [i for i, line in enumerate(lines) if re.fullmatch(r"от \d+ года?:?", line.strip(), re.I)]
            if len(starts) != 1 or age < int(lines[starts[0]].split()[1]):
                return []
            lines = lines[starts[0]+1:]
        text = re.sub(r":\n(?=\d)", ": ", "\n".join(lines))
        text = text.replace("Возможны токсические\nэффекты", "Возможны токсические эффекты")
        lines = re.sub(r": до ", ": < ", text, flags=re.I).replace(": более ", ": > ").splitlines()
    if lines and re.fullmatch(r"от \d+ год[а]?", lines[0].strip(), re.I):
        age = core.age_from(core.metrics_json().get("profile") or {}, on=date)
        if age is None or age < int(lines[0].split()[1]):
            return []
        lines = lines[1:]
    if re.search(r"полудня|::|л[её]жа|стоя\b", reference, re.I):
        return lines
    parts = scale_lines("\n".join(lines))
    if len(parts) == 1 and len(lines) > 1:
        return [s.strip(" ,") for s in lines]
    return parts


URINE = {"oa_methylsuccinic", "urine_creatinine", "urine_microalbumin", "microalbumin_creatinine_ratio", "est_2ohe_sum"}
_PAIRS = {
    ("Метилянтарная кислота", "mmol/mol{creat}"): "oa_methylsuccinic",
    ("ТТГ", "uIU/ml"): "tsh",
    ("ПСА свободный*", "нг/мл"): "psa_free",
    ("Креатинин в моче разовой", "мкмоль/л"): "urine_creatinine",
    ("Микроальбумин в моче разовой", "мг/л"): "urine_microalbumin",
    ("Микроальбумин/креатинин", "мг/г креатинина"): "microalbumin_creatinine_ratio",
    ("2-OHE1+2-OHE2", "нмоль/ммоль креатинина"): "est_2ohe_sum",
    ("2-OHE1+2-OHE2", "нмоль/ммо ль креатинина"): "est_2ohe_sum",
    ("Антитела к ретикулину IgG", "титр"): "anti_reticulin_igg",
    ("Антитела к ретикулину IgA", "титр"): "anti_reticulin_iga",
    ("Ширина распределения RBC по объему", "%"): "rdw",
    ("Лейкоциты(WBC)", "109/л"): "wbc",
    ("Клубочковая фильтрация, расчет по формуле CKD-EPI – цистатин C, креатинин", "мл/мин/1.73 кв.м."): "egfr_ckdepi",
    ("Клубочковая фильтрация, расчет по формуле CKD-EPI – креатинин", "мл/мин/1.73 кв.м."): "egfr_ckdepi",
    ("Клубочковая фильтрация, расчет по формуле CKD-EPI – цистатин C", "мл/мин/1.73 кв.м."): "egfr_ckdepi",
    ("Фолиевая кислота", "нг/мл"): "folate",
    ("Дегидроэпиандростерона сульфат, ДГЭА-S", "мкг/дл"): "dheas",
    ("Дигидротестостерон", "пг/мл"): "dht",
    ("Паратгормон", "пмоль/л"): "pth",
    ("Пролактин", "mlU/L"): "prolactin",
    ("Инсулин", "ulU/ml"): "insulin",
    ("ТТГ", "ulU/ml"): "tsh",
    ("Ингибин В", "нг/л"): "inhibin_b",
    ("Глобулин, связывающий половые гормоны, SHBG", "нмоль/л"): "shbg",
    ("Антитела к хеликобактер пилори IgG, Helicobacter pylori lgG", "Ед/мл"): "h_pylori_igg",
    ("Холестерин-ЛПНП", "ммоль/л"): "ldl",
    ("Ферритин", "нг/мл"): "ferritin",
    ("17-OH-прегненолон", "нмоль/л"): "pregnenolone_17oh",
    ("17-ОН-прогестерон", "нмоль/л"): "oh17_progesterone",
    ("Дегидроэпиандростерон-сульфат (ДГЭА-С)", "мкмоль/л"): "dheas",
    ("Гомоцистеин", "мкмоль/л"): "homocysteine",
}


def spelling(key, unit):
    return {
        ("prolactin", "mlU/L"): "m[IU]/L",
        ("insulin", "ulU/ml"): "u[IU]/mL",
        ("tsh", "ulU/ml"): "u[IU]/mL",
        ("tsh", "uIU/ml"): "u[IU]/mL",
        ("inhibin_b", "нг/л"): "pg/mL",
        ("wbc", "109/л"): "10*9/L",
        ("egfr_ckdepi", "мл/мин/1.73 кв.м."): "mL/min/{1.73_m2}",
        ("microalbumin_creatinine_ratio", "мг/г креатинина"): "mg/g",
        ("est_2ohe_sum", "нмоль/ммоль креатинина"): "nmol/mmol{creat}",
        ("est_2ohe_sum", "нмоль/ммо ль креатинина"): "nmol/mmol{creat}",
    }.get((key, unit), unit)


def section_text(text, section):
    """Attach a row only when its result line belongs to this dated section and page."""
    if not isinstance(text, CellText):
        return section
    part = CellText(section)
    lines = set(section.splitlines())
    pages = text.split("\f")
    part.cells = []
    for row in text.cells:
        if not embedded(row):
            continue
        label = row.label.split(",")[0].split(" hemoglobin")[0]
        if any(line in lines and line.startswith(label) and row.result in line for line in pages[row.page - 1].splitlines()):
            part.cells.append(row)
    return part


def supplement(text, date, markers, found, duplicates, specimen, audit):
    """Use physical cells for supported layouts. Never override a conflicting text reading."""
    from . import lab_pdf_tables as pdf
    if not date:
        return
    rows = list(getattr(text, "cells", ()))
    if specimen == "urine" and "Метилянтарная кислота" in text:
        rows.extend(repeated_metabolite(text))
    if not rows:
        return
    report = pdf.BloodReport(text)
    report.problem, report.stamp, report.unknown = "", date, []
    report.rows = [pdf.replace(row, specimen=specimen or "") for row in rows
                   if embedded(row) or (row.label, row.unit) in _PAIRS]
    structured = pdf.measurements(report, markers)
    duplicates.update(report.conflicting_markers)
    for key, point in structured.items():
        old = found.get(key)
        if old and any(old.get(k) != point.get(k) for k in ("value", "censored", "method")):
            duplicates.add(key)
        else:
            found[key] = point


def wrapped(pg, page, assay):
    """Recover split fields only on the correct column axes of one header."""
    from .lab_pdf_tables import _RESULT
    lines: list[list[dict]] = []
    for word in sorted(pg.extract_words(), key=lambda w: (w["top"], w["x0"])):
        if not lines or word["top"] - lines[-1][0]["top"] > 2.8:
            lines.append([])
        lines[-1].append(word)
    for line in lines:
        line.sort(key=lambda w: w["x0"])
    headers = [i for i, line in enumerate(lines) if any(w["text"] == "Результат" for w in line)]
    if len(headers) != 1:
        return
    head = lines[headers[0]]
    title = " ".join(w["text"] for w in head)
    steroids = title == "Показатель Результат Комментарий Норма Единицы"
    if not steroids and title != "Показатель Результат Ед. изм. Нормы":
        return
    result, unit = head[1], head[4 if steroids else 2]
    for i in range(headers[0] + 1, len(lines)):
        line = lines[i]
        if line[0]["text"] in ("Дата", "Стр.", "Заявка", "Биоматериал:"):
            break
        values = [j for j, w in enumerate(line) if result["x0"] <= (w["x0"] + w["x1"]) / 2 <= result["x1"]]
        if len(values) != 1 or not values[0]:
            continue
        j = values[0]
        if not _RESULT.fullmatch(line[j]["text"]):
            continue
        name = " ".join(w["text"] for w in line[:j])
        value = line[j]["text"]
        refs = []
        comment = ""
        if steroids:
            if name not in ("17-OH-прегненолон", "17-ОН-прогестерон", "25-гидрокси-витамин D3"):
                continue
            printed = line[-1]["text"]
            if printed not in ("нмоль/л", "нг/мл") or line[-1]["x0"] < unit["x0"]:
                continue
            comment = " ".join(w["text"] for w in line[j+1:-1] if w["x0"] < head[2]["x1"])
            refs.append(" ".join(w["text"] for w in line[j+1:-1] if w["x0"] >= head[2]["x1"]))
            start = i + 1
            boundary = head[2]["x1"]
        else:
            if name not in ("Гомоцистеин", "Дегидроэпиандростерон-сульфат") or i+1 >= len(lines):
                continue
            if (j+1 >= len(line) or line[j+1]["text"] != "мкмоль/" or
                    abs(line[j+1]["x0"] - unit["x0"]) > 3):
                continue
            following = lines[i+1]
            suffix = [n for n, w in enumerate(following) if w["text"] == "л" and abs(w["x0"] - unit["x0"]) <= 3]
            if len(suffix) != 1 or following[0]["top"] - line[0]["top"] > 16:
                continue
            name = clean(name + " " + " ".join(w["text"] for w in following[:suffix[0]]))
            printed = "мкмоль/л"
            refs.extend([" ".join(w["text"] for w in line[j+2:]),
                         " ".join(w["text"] for w in following[suffix[0]+1:])])
            start = i + 2
            boundary = unit["x1"]
        for more in lines[start:]:
            if steroids and comment == "оптимальная" and more[0]["text"] == "концентрация":
                comment += " концентрация"
                more = more[1:]
            if not more or more[0]["x0"] < boundary or more[-1]["x0"] >= unit["x0"] and steroids:
                break
            refs.append(" ".join(w["text"] for w in more))
        yield Row(name, value, printed, "\n".join(filter(None, refs)), page, assay, comment=comment)


def repeated_metabolite(text):
    """The same numbered assay can appear in two sections with different row numbers."""
    from .lab_pdf_tables import _NUMBER
    pattern = re.compile(r"^\d+\.\s+Метилянтарная кислота\s+(" + _NUMBER +
                         r")\s+(?:(?:повышено|понижено)\s+)?(" + _NUMBER + r"\s*[-–]\s*" + _NUMBER + r")$")
    for page, body in enumerate(text.split("\f"), 1):
        if ("Органические кислоты в моче" not in body or
                "ммоль/моль креатинина ммоль/моль креатинина" not in body):
            continue
        for line in body.splitlines():
            match = pattern.fullmatch(clean(line))
            if match:
                yield Row("Метилянтарная кислота", match[1], "mmol/mol{creat}", match[2], page, specimen="urine")


def legacy_cell(text, key, page, stamp, record):
    """Verify a local series on its own scale, never create a second canonical series."""
    from . import ingest_labs as labs
    from .lab_pdf_tables import _NUMBER
    identities = {
        "rheumatoid_factor_u_ml": ("rheumatoid_factor", "Ед/мл", r"Ревматоидный фактор \(РФ\)"),
        "cortisol_saliva_nmol_l": ("cortisol_saliva", "нмоль/л", r"Кортизол"),
        "hbs_ab_miu_ml": ("hbs_ab", "мМЕ/мл", "anti-HBsAg"),
        "pdw_percent": ("pdw", "%", "PDW"),
        "stool_leukocytes_unscaled": ("stool_leukocytes", "", "Лейкоциты"),
    }
    if key not in identities:
        return None
    original, unit, label = identities[key]
    if record.get("previous_key") != original or record.get("unit") != unit:
        return None
    body = text.split("\f")[page - 1]
    matches = []
    reference = ""
    if key == "pdw_percent":
        for doc in labs.lab_documents(text):
            if doc.get("date_hint") == stamp and not doc.get("problem"):
                for row in getattr(doc["text"], "cells", []):
                    if row.page == page and embedded(row) == (key, unit):
                        matches.append(row.result)
                        reference = row.reference
    elif labs._form_stamps(text) == [stamp]:
        if key == "hbs_ab_miu_ml":
            for row in getattr(text, "cells", []):
                if (row.page == page and row.label ==
                        "Антитела к поверхностному антигену вируса гепатита В, anti-HBsAg" and row.unit == unit):
                    matches.append(row.result)
                    reference = row.reference
        elif key == "stool_leukocytes_unscaled":
            from .reconcile import _stool_continuation
            if labs._STOOL_FORM.search(text) and (labs._form_stamps(body) == [stamp] or
                                                  _stool_continuation(text.split("\f"), page)):
                matches = re.findall(r"(?m)^Лейкоциты +(\d+) +отсутствуют *$", body)
        elif labs._form_stamps(body) == [stamp]:
            prefix = r"Кортизол в слюне\n" if key == "cortisol_saliva_nmol_l" else ""
            matches = re.findall(r"(?m)^" + prefix + label + r" +(" + _NUMBER + ") +" + unit +
                                 r"(?: +(?:смотри график|< *" + _NUMBER + r"))? *$", body)
    if len(matches) != 1 or not re.fullmatch(_NUMBER, matches[0]):
        return None
    if key == "rheumatoid_factor_u_ml":
        reference = next((line.split(unit)[-1].strip() for line in body.splitlines() if
                          line.startswith("Ревматоидный фактор (РФ) ") and unit in line), "")
    if key == "hbs_ab_miu_ml":
        reference = re.sub(r"\s*\(не обнаружены\)$", "", reference)
    row = Row(label, matches[0], unit, reference, page)
    from .lab_pdf_tables import _point
    point = _point(row, {}, stamp, {})
    if point:
        point.update(unit=unit, reference_withheld=True, legacy_scale=True)
    return point


def refusal(text, key, page):
    if (getattr(text, "problem", "") or key in getattr(text, "conflicting_markers", ())):
        return "conflict"
    body = text.split("\f")[page - 1]
    if key == "ldl" and re.search(r"ммоль/л / LDL cholesterol,.*?\nmmol / dL", body):
        return "contradictory_unit"
    if key in {"baso_abs", "lymph_abs", "mono_abs", "eos_abs", "neut_abs", "atherogenic_index"}:
        if re.search(r"(?i)абс/|Atherogenicity", body):
            return "missing_unit"
    return "row"


def _grade(value):
    return clean(value).strip(" ,").casefold()


def review(key, point, checked):
    """Report each stage separately. A verified scale does not license a numeric flag."""
    measured = "value" in checked
    failure = checked.get("failure") if checked else "unverified"
    cells = checked.get("cells") or {}
    details = {"file": bool(checked), "row": measured or failure in {"unit", "result", "method"},
               "measurement": measured, "reference": "unverified", "assessment": False,
               "reason": failure, "pages": checked.get("pages", [])}
    result = {"method": checked.get("method"), "verification": details, "reason": None}
    if not measured:
        result["reason"] = "file_only" if checked else "unverified"
        return result
    stored = point.get("source_record") or {}
    printed = checked.get("printed_comment")
    grade = checked.get("reference_grade")
    sides = ("ref_low", "ref_high")
    old = tuple(point.get(k) for k in sides)
    new = tuple(checked.get(k) for k in sides)
    relation = cells.get("relation")
    if printed:
        details["printed_comment"] = printed
    if cells.get("reference"):
        details["printed_reference"] = cells["reference"]
    if cells.get("reference_basis"):
        details["basis"] = cells["reference_basis"]
    if relation:
        details["relation"] = relation
    if grade:
        details["category"] = grade
    mismatch = any(a is not None and a != b for a, b in zip(old, new))
    if point.get("reference_table") and checked.get("reference_table"):
        def signature(table):
            return [(row.get("relation"), row.get("ref_low"), row.get("ref_high"), _grade(row.get("label")))
                    for row in table if isinstance(row, dict)]
        if signature(point["reference_table"]) != signature(checked["reference_table"]):
            mismatch = True
    if stored.get("relation") and stored["relation"] != relation:
        mismatch = True
    if point.get("reference_grade") and _grade(point["reference_grade"]) != _grade(grade):
        mismatch = True
    if checked.get("legacy_scale") and not mismatch:
        details.update(reference="separate_scale", reason="separate_scale")
    elif key == "cea" and re.search(r"некурящ", cells.get("reference", ""), re.I):
        details["reason"] = "group"
    elif mismatch and printed and _grade(printed) == _grade(point.get("reference_grade")) and old == (None, None):
        details.update(reference="comment", reason="comment_only")
    elif mismatch:
        details["reason"] = "different_reference"
    elif checked.get("reference_withheld") or point.get("reference_withheld"):
        if grade:
            details.update(reference="category", reason="category")
            result["grade"] = grade
            result["table"] = checked.get("reference_table")
            return result
        details["reason"] = {
            "aldosterone": "posture", "cortisone": "time", "cortisol": "time",
            "cortisol_immuno": "time", "corticosterone": "time", "cea": "group",
        }.get(key, "no_interval")
    else:
        details["reference"] = "interval" if new != (None, None) else "absent"
        details["assessment"] = new != (None, None)
        if details["assessment"] and point.get("censored"):
            from .engine.labs import _flag_value
            if _flag_value({"ref_relation": relation, **dict(zip(sides, new))}, checked["value"], point["censored"]) == "norange":
                details.update(assessment=False, reason="bound")
        if old != new:
            result["bounds"] = list(new)
        return result
    result["reason"] = "reference"
    return result


def explain(proof):
    from .i18n import t
    text = t("labs.proof_" + proof["reason"])
    if proof.get("category"):
        text += " · " + proof["category"]
    if proof.get("printed_comment") and _grade(proof["printed_comment"]) != _grade(proof.get("category")):
        text += " · " + t("labs.proof_comment") + " «" + proof["printed_comment"] + "»"
    return text
