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
    unscaled: list[Row]
    graphics: list[tuple]


def join_vitamin_d(text):
    """Only the complete sandwich of label, measured unit and qualifier."""
    return re.sub(r"(?im)^Витамин 25-ОН D\n((?:[<>]=?|[≤≥])? *\d+(?:[.,]\d+)? +нг/мл)\n"
                  r"\(25-гидроксикальциферол\), ВЭЖХ-МС/МС *$", r"Витамин 25-ОН D \1", text)


def rounded(value):
    """The precision used when the text importer changes the printed scale."""
    return round(value, 2 if abs(value) >= 1 else 4) if value is not None else None


def clean(text):
    return " ".join((text or "").split())


# This index has no physical unit. U is the catalogue's index scale.
LIPID_INDEX = "Коэффициент атерогенности/Atherogenicity index"

# Other table labels contain their own units. Match the complete bilingual
# label, including the translated unit. A conflicting translation is not a match.
_EMBEDDED = {
    LIPID_INDEX: ("atherogenic_index", "U"),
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
    if row.label == LIPID_INDEX and row.section != "Липидограмма":
        return None
    return _EMBEDDED.get(row.label) if row.section and not row.unit else None


_UNSCALED = {
    "Эозинофилы абс/eosinophils abs.": "eos_abs",
    "Базофилы абс/basophils abs.": "baso_abs",
    "Лимфоциты абс/lymphocytes abs.": "lymph_abs",
    "Моноциты абс/monocytes abs.": "mono_abs",
    "Нейтрофилы абс/neutrophils abs.": "neut_abs",
    "Холестерин ЛПНП, ммоль/л /LDL cholesterol, mmol /dL": "ldl",
}


def unscaled_rows(tables, page):
    """Audit-only evidence. Never feed unscaled rows to measurements()."""
    for table in tables:
        if not table:
            continue
        header = list(map(clean, table[0]))
        if header[1:] not in (["Результат", "Норма", "Представление"], ["Результат", "Нормы", "Представление"]):
            continue
        for line in table[1:]:
            if len(line) != 4:
                continue
            label, value, ref, comment = map(clean, line)
            key = _UNSCALED.get(label.replace("/ ", "/"))
            if key and header[0] == ("Липидограмма" if key == "ldl" else "Лейкоцитная формула"):
                yield Row(label, value, "", ref, page, section=header[0], comment=comment)


def unscaled_witness(text, key, page, point):
    from . import ingest_labs
    rows = [r for r in getattr(text, "unscaled", ()) if r.page == page
            and _UNSCALED.get(r.label.replace("/ ", "/")) == key]
    if len(rows) != 1 or point.get("censored"):
        return False
    row = rows[0]
    if not re.fullmatch(_DECIMAL, row.result) or _number(row.result) != point["value"]:
        return False
    # Whitespace at the boundary between the two languages may be lost.
    prefix = row.label.removesuffix(" mmol / dL")
    rendered = clean(" ".join((row.result, row.reference, row.comment)))
    pattern = ("(?m)^" + re.escape(prefix) + (" *" if key == "ldl" else " +")
               + re.escape(rendered) + (r"\nmmol / dL" if key == "ldl" else "") + "$")
    if len(re.findall(pattern, text)) != 1 or not re.search(pattern, text.split("\f")[page - 1]):
        return False
    return any(not doc.get("problem") and doc.get("date_hint") == point["date"]
               and re.search(pattern, doc["text"]) for doc in ingest_labs.lab_documents(text))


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


URINE = {"urine_density", "urine_ph", "oa_methylsuccinic", "urine_creatinine", "urine_microalbumin", "microalbumin_creatinine_ratio", "est_2ohe_sum"}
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
    part.graphics = [g for g in getattr(text, "graphics", ()) if g[-1] in section and text.count(g[-1]) == 1]
    for row in text.cells:
        if not embedded(row):
            continue
        if row.label == LIPID_INDEX:
            # Only attach a wrapped cell to a single dated section. Require
            # both the complete label and the original result on this page.
            prefix = re.escape(LIPID_INDEX.removesuffix(" index"))
            printed = re.escape(clean(" ".join((row.result, row.reference, row.comment))))
            pattern = rf"(?m)^{prefix}( index)? +{printed}(?(1)$|\nindex$)"
            if (len(re.findall(pattern, text)) == 1 and re.search(pattern, section)
                    and re.search(pattern, pages[row.page - 1])):
                part.cells.append(row)
            continue
        label = row.label.split(",")[0].split(" hemoglobin")[0]
        if any(line in lines and line.startswith(label) and row.result in line for line in pages[row.page - 1].splitlines()):
            part.cells.append(row)
    return part


def supplement(text, date, markers, found, duplicates, specimen, audit, *, extra=()):
    """Use physical cells for supported layouts. Never override a conflicting text reading."""
    from . import lab_pdf_tables as pdf
    if not date:
        return
    from . import lab_columns
    graphics = getattr(text, "graphics", ())
    for key, value, ticks, page, raw in graphics:
        point = found.get(key)
        if (not point or point.get("value") != value or point.get("censored")
                or (point.get("source_record") or {}).get("ordered_results")
                or any(point.get(k) is not None for k in ("ref_low", "ref_high", "reference_grade", "reference_table"))
                or sum(other[0] == key for other in graphics) != 1):
            continue
        point.update(ref_low=ticks[0], ref_high=ticks[1], reference_withheld=False)
        point.setdefault("source_record", {}).update(reference=raw.splitlines()[-1], pages=[page],
                                                    unit="нг/мл", reference_basis="graphic")
    rows = list(getattr(text, "cells", ()))
    rows.extend(lab_columns.extra_lines(text, specimen))
    if specimen == "urine" and "Метилянтарная кислота" in text:
        rows.extend(repeated_metabolite(text))
    if not rows and not extra:
        return
    report = pdf.BloodReport(text)
    report.problem, report.stamp, report.unknown = "", date, []
    report.rows = [pdf.replace(row, specimen="urine" if row.section == "urinalysis" else row.specimen or specimen or "") for row in rows
                   if lab_columns.marker(row) or embedded(row) or (row.label, row.unit) in _PAIRS]
    report.rows.extend(extra)
    structured = pdf.measurements(report, markers)
    duplicates.update(report.conflicting_markers)
    for key, point in structured.items():
        old = found.get(key)
        if old and any(old.get(k) != point.get(k) for k in ("value", "censored", "method")):
            duplicates.add(key)
        elif not old or not (old.get("source_record") or {}).get("ordered_results"):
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
                reference = "отсутствуют"
        elif labs._form_stamps(body) == [stamp]:
            prefix = r"Кортизол в слюне\n" if key == "cortisol_saliva_nmol_l" else ""
            matches = re.findall(r"(?m)^" + prefix + label + r" +(" + _NUMBER + ") +" + unit +
                                 r"(?: +(?:смотри график|< *" + _NUMBER + r"))? *$", body)
            if prefix and re.search(r"(?m)^" + prefix + label + r" +" + _NUMBER + " +" + unit +
                                    r" +смотри график *$", body):
                reference = "смотри график"
    if len(matches) != 1 or not re.fullmatch(_NUMBER, matches[0]):
        return None
    if key == "rheumatoid_factor_u_ml":
        reference = next((line.split(unit)[-1].strip() for line in body.splitlines() if
                          line.startswith("Ревматоидный фактор (РФ) ") and unit in line), "")
    original_reference = reference
    if key == "hbs_ab_miu_ml":
        reference = re.sub(r"\s*\(не обнаружены\)$", "", reference)
    row = Row(label, matches[0], unit, reference, page)
    from .lab_pdf_tables import _point
    point = _point(row, {}, stamp, {})
    if point:
        point["unit"] = unit
        if key == "pdw_percent" and re.fullmatch(r"\d+(?:[.,]\d+)? *- *\d+(?:[.,]\d+)?", reference):
            return point
        if key == "rheumatoid_factor_u_ml" and re.fullmatch(r"< *" + _NUMBER, reference):
            return point
        point.update(reference_withheld=True, legacy_scale=True)
        if (key == "hbs_ab_miu_ml" and re.fullmatch(r"< *" + _NUMBER + r" *\(не обнаружены\)", original_reference)
                and point.get("ref_high") is not None and point["value"] < point["ref_high"]):
            point["source_record"]["reference"] = original_reference
            point.update(legacy_scale=False, reference_grade="не обнаружены", reference_kind="scale")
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


def _cea_range(reference, draw, smoking):
    """Only a dated lifelong non-smoking history covers an earlier collection."""
    from datetime import date, datetime
    if isinstance(smoking, dict) and smoking.get("status") == "never":
        confirmed = smoking.get("as_of")
    elif isinstance(smoking, str):
        match = re.fullmatch(r"никогда не курил(?:а)? \(подтверждено владельцем (\d\d\.\d\d\.\d{4})\)",
                             smoking.strip(), re.I)
        if not match:
            return None
        try:
            confirmed = datetime.strptime(match[1], "%d.%m.%Y").date().isoformat()
        except ValueError:
            return None
    else:
        return None
    try:
        if date.fromisoformat(draw[:10]) > date.fromisoformat(confirmed):
            return None
    except (TypeError, ValueError):
        return None
    number = r"(\d+(?:[.,]\d+)?)"
    pair = rf"{number}\s*[-–]\s*{number}"
    groups = re.fullmatch(rf"Курящие +{pair}; *Некурящие +{pair}", clean(reference), re.I)
    if not groups:
        return None
    a, b, low, high = (float(x.replace(",", ".")) for x in groups.groups())
    return (low, high) if a < b and low < high else None


_DECIMAL = r"\d+(?:[.,]\d+)?"

_MICROSCOPY = {"Эозинофилы": "eos_mic", "Базофилы": "baso_mic",
               "Моноциты": "mono_mic", "Лимфоциты": "lymph_mic"}


def microscopy_lines(text, date):
    """Keep the microscope differential separate from the analyser on this draw.

    The grid can span two pages. Require a single order, matching identity,
    a section heading and the uninterrupted sequence of differential rows.
    """
    from . import ingest_labs, lab_pdf_tables as pdf
    title = "Микроскопическое исследование"
    if not date or text.count(title) != 1 or "ОБЩИЙ АНАЛИЗ КРОВИ" not in text:
        return {}
    pages = text.split("\f")
    first = pages[0]
    orders = pdf._ORDER.findall(first)
    identities = pdf._PATIENT.findall(first.lower())
    if (len(pages) > 2 or len(orders) != 1 or len(identities) != 1
            or ingest_labs._form_stamps(first) != [date] or ingest_labs._form_stamps(text) != [date]
            or "Биоматериал: Кровь с ЭДТА" not in first or text.count("Биоматериал:") != 1
            or title not in first):
        return {}
    body = first.split(title + "\n")
    if len(body) != 2:
        return {}
    lines = [(1, ln) for ln in body[1].strip().splitlines()]
    if len(pages) == 2:
        if lines and lines[-1][1] == "Стр. 1":
            lines.pop()
        surname, given, family = identities[0]
        continued = pages[1].strip().splitlines()
        if (len(continued) < 3 or pdf._ORDER.findall(pages[1]) != orders or not pdf._ORDER.search(continued[0])
                or continued[1].casefold() != f"фамилия и.о.: {surname} {given[0]}. {family[0]}."):
            return {}
        lines += [(2, ln) for ln in continued[2:]]
    allowed = {"Миелоциты", "Метамиелоциты", "Палочкоядерные нейтрофилы", "Сегментоядерные нейтрофилы"}
    rows = {}
    for page, ln in lines:
        match = re.fullmatch(rf"(.+?) +({_DECIMAL}) +% +({_DECIMAL} *[-–] *{_DECIMAL})", ln)
        if not match:
            break
        label, number, ref = match.groups()
        if label in allowed:
            continue
        if label not in _MICROSCOPY or text.splitlines().count(ln) != 1 or _number(number) > 100:
            return {}
        rows[ln] = Row(label, number, "%", ref, page, "microscopy", "blood", "blood_microscopy")
    if len(rows) != len(_MICROSCOPY) or {r.label for r in rows.values()} != set(_MICROSCOPY):
        return {}
    return rows


def _number(text):
    return float(text.replace(",", "."))


def source_context(text, page, stamp, key, reading, primary):
    """Attach explanatory evidence to an already verified draw, never import from it."""
    from . import ingest_labs
    body = text.split("\f")[page - 1]
    if ingest_labs._form_stamps(text) != [stamp] or ingest_labs._form_stamps(body) != [stamp]:
        return {}
    if key == "psa_free":
        related = primary.get((stamp, "psa_free_pct"))
        if (not related or related[2] != [page] or "psa_free_pct" in getattr(text, "conflicting_markers", ())
                or related[0].get("censored")):
            return {}
        ratios = re.findall(rf"(?m)^Индекс свободного ПСА +({_DECIMAL}) +%(?: +> *{_DECIMAL})? *$", body)
        if len(ratios) == 1 and _number(ratios[0]) == related[0].get("value"):
            return {"ratio_pct": related[0]["value"]}
    if key == "tetanus_igg":
        values = re.findall(r"(?m)^Антитела к возбудителю столбняка \(Clostridium tetani\) +"
                            rf"({_DECIMAL}) +МЕ/мл +см\. комментарий *$", body)
        if len(values) == 1 and not reading.get("censored") and _number(values[0]) == reading["value"]:
            return {"reference": "см. комментарий"}
    if key == "aldosterone":
        rows = re.findall(rf"(?m)^Альдостерон +([<>≤≥]?) *({_DECIMAL}) +Взрослые +нмоль/л *\n"
                          rf"(при ходьбе: {_DECIMAL} *- *{_DECIMAL}\nв покое: {_DECIMAL} *- *{_DECIMAL}) *$", body)
        if (len(rows) == 1 and (rows[0][0] or None) == reading.get("censored")
                and _number(rows[0][1]) == reading["value"]):
            return {"reference": rows[0][2], "unit": "нмоль/л"}
    return {}


def _conditions(key, point, value, cells):
    """Compare the printed alternatives independently. No condition is selected."""
    from .engine.labs import _flag_value
    stamp = point.get("date", "")
    profile = core.metrics_json().get("profile") or {}
    age = core.age_from(profile, on=stamp)
    if (age is None or age < 18 or (age == 18 and not profile.get("birth_date"))
            or cells.get("unit") != "нмоль/л" or cells.get("other_references")):
        return []
    ref = cells.get("reference") or ""
    pair = rf"({_DECIMAL}) *[-–] *({_DECIMAL})"
    # Allow only paediatric rows following the adult block, never another
    # time window, patient group or unlabeled alternative.
    adult, *children = re.split(r"\n(?=Реб[её]нок )", ref)
    child_age = r"Реб[её]нок (?:до |от )?\d+ *(?:г|мес|нед)?(?: *(?:до|[-–]) *\d+)? *(?:дн\.|дней|мес|г|л),?[ \n]"
    if any(not re.fullmatch(child_age + pair, line) for line in children):
        return []
    if key == "aldosterone":
        names = ("walking", "rest")
        match = re.fullmatch(rf"при ходьбе: {pair}\nв покое: {pair}", adult)
        if not match:
            match = re.fullmatch(rf"Взрослые - ходьба,\n{pair}\nВзрослые - покой, до ({_DECIMAL})"
                                 rf"(?:\nВзрослые, до ({_DECIMAL}))?", adult)
    else:
        names = ("morning", "evening")
        match = re.fullmatch(rf"Утро {pair}\nВечер {pair}", adult)
    if not match:
        return []
    nums = [_number(x) for x in match.groups() if x is not None]
    options = []
    pairs: list[tuple[str, float | None, float]] = [(names[0], nums[0], nums[1])]
    if "до " in adult:
        pairs.append((names[1], None, nums[2]))
        if len(nums) == 4:
            pairs.append(("adult", None, nums[3]))
    else:
        pairs.append((names[1], nums[2], nums[3]))
    for name, low, high in pairs:
        if low is not None and low >= high:
            return []
        status = _flag_value({"ref_low": low, "ref_high": high}, value, point.get("censored"))
        if low is None and value == high and point.get("censored") not in ("<", ">"):
            status = "norange"
        options.append({"condition": name, "low": low, "high": high, "status": status})
    return options


def _describe(key, point, checked, proof):
    """Keep instructions, recommendations and predicates out of normal ranges."""
    cells = checked.get("cells") or {}
    ref = clean(cells.get("reference"))
    if cells.get("other_references"):
        return
    if proof["reason"] in ("time", "posture"):
        conditions = _conditions(key, point, checked["value"], cells)
        if conditions:
            proof.update(reference="conditional", alternatives=conditions)
    elif key == "psa_free" and re.fullmatch(
            r"референсные значения не предоставляю(?:тся,)? клинической интерпретации подлежит "
            r"отно(?:шение)? ПСА свободный/ПСА общий", ref):
        proof.update(reference="ratio", reason="ratio")
        if "ratio_pct" in checked:
            proof["ratio_pct"] = checked["ratio_pct"]
    elif ref == "см. комментарий" and checked.get("possible_categories"):
        proof.update(reference="conditional", reason="possible_categories",
                     possible_categories=checked["possible_categories"])
    elif ref == "см. комментарий":
        proof.update(reference="note", reason="note")
    elif ref == "смотри график":
        proof.update(reference="chart", reason="chart")
    elif key == "stool_leukocytes_unscaled" and ref == "отсутствуют":
        proof.update(reference="qualitative", reason="qualitative")
    elif key == "igf1" and cells.get("unit") == "нг/мл" and re.fullmatch(
            rf"Рекомендуемый диапазон: {_DECIMAL} *[-–] *{_DECIMAL} нг/мл", ref):
        proof.update(reference="recommended", reason="recommended")
    elif key == "ldl" and re.fullmatch(rf"{_DECIMAL} пограничный уровень", ref):
        proof.update(reference="unsigned", reason="unsigned")
    elif key == "psa_free_pct" and cells.get("unit") == "%" and re.fullmatch(
            rf"< *{_DECIMAL}% неблагоприятный прогноз\.", ref):
        proof.update(reference="threshold", reason="threshold")
    elif key == "crp_hs" and cells.get("unit") == "мг/л" and re.fullmatch(
            rf"< *{_DECIMAL} Низкий риск", ref):
        proof.update(reference="threshold", reason="threshold")


def selection_notice(choices):
    """Give each printed result its own unit and limits in every presentation."""
    from .i18n import t
    def describe(choice):
        ref = choice.get("reference")
        return f'{choice["result"]} {choice["unit"]}' + (f" ({ref})" if ref else "")
    return t("labs.first_result", first=describe(choices[0]),
             others=" / ".join(describe(c) for c in choices[1:]))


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
        if checked and checked.get("unscaled_match"):
            details.update(row=True, number_matches=True)
        if checked and checked.get("candidates") and failure == "conflict":
            details.update(reason="multiple_results", candidates=checked["candidates"])
            if checked.get("ordered_results"):
                details.update(row=True, ordered_results=checked["ordered_results"])
        result["reason"] = "file_only" if checked else "unverified"
        return result
    stored = point.get("source_record") or {}
    printed = checked.get("printed_comment")
    if checked.get("comment_sources"):
        details["comment_sources"] = checked["comment_sources"]
    grade = checked.get("reference_grade")
    sides = ("ref_low", "ref_high")
    old = tuple(point.get(k) for k in sides)
    new = tuple(checked.get(k) for k in sides)
    cohort = None
    if key == "cea" and cells.get("reference") and not grade and new == (None, None):
        profile = core.metrics_json().get("profile") or {}
        cohort = _cea_range(cells["reference"], point.get("date"), profile.get("smoking"))
        if cohort:
            new = cohort
            details["basis"] = "dated_never_smoker"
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
    def category(label):
        # Earlier flattened rows could append the unit and the assay qualifier.
        if (key == "crp_hs" and grade and cells.get("unit") == "мг/л"
                and cells.get("reference") == stored.get("reference")
                and label == grade + " мг/л ультрачувствительный"):
            return _grade(grade)
        return _grade(label)

    if point.get("reference_table") and checked.get("reference_table"):
        def signature(table):
            return [(row.get("relation"), row.get("ref_low"), row.get("ref_high"), category(row.get("label")))
                    for row in table if isinstance(row, dict)]
        # A partial legacy parse carries no category decision. Rebuild only
        # from identical source text after the citation itself was verified.
        restored = (grade and not point.get("reference_grade") and old == (None, None)
                    and cells.get("reference") and stored.get("reference") == cells["reference"]
                    and cells.get("label") == stored.get("label") and cells.get("unit") == stored.get("unit"))
        if not restored and signature(point["reference_table"]) != signature(checked["reference_table"]):
            mismatch = True
    if stored.get("relation") and stored["relation"] != relation:
        mismatch = True
    if (point.get("reference_grade") and category(point["reference_grade"]) != _grade(grade)
            and not (grade and printed and printed == point["reference_grade"] and not point.get("reference_table")
                     and old == (None, None) and checked.get("reference_table"))):
        mismatch = True
    if checked.get("legacy_scale") and not mismatch:
        details.update(reference="separate_scale", reason="separate_scale")
    elif key == "cea" and not cohort and re.search(r"некурящ", cells.get("reference", ""), re.I):
        details["reason"] = "group"
    elif mismatch and printed and _grade(printed) == _grade(point.get("reference_grade")) and old == (None, None):
        details.update(reference="comment", reason="comment_only")
    elif mismatch:
        details["reason"] = "different_reference"
    elif not cohort and (checked.get("reference_withheld") or (point.get("reference_withheld") and not (
            new != (None, None) and (cells.get("reference_basis") == "graphic" or
                                     key in ("pdw_percent", "rheumatoid_factor_u_ml"))))):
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
        if old != new or (point.get("reference_withheld") and new != (None, None)):
            result["bounds"] = list(new)
        return result
    if details["reason"] in ("no_interval", "time", "posture", "separate_scale", "comment_only"):
        _describe(key, point, checked, details)
    result["reason"] = "reference"
    return result


def explain(proof):
    from .i18n import t
    text = t("labs.proof_" + proof["reason"])
    if proof["reason"] == "possible_categories":
        text += " " + " / ".join("«" + label + "»" for label in proof["possible_categories"])
    if proof.get("comment_sources") and proof["reason"] in ("possible_categories", "category"):
        text = t("labs.proof_companion") + " " + text
    if proof.get("number_matches"):
        text = t("labs.proof_number_matches") + " " + text
    if proof["reason"] == "competing_reports":
        for report in proof["reports"]:
            label = "latest_" + report["basis"] if report["preferred"] else "earlier"
            text += " · " + " ".join((t("labs.inventory." + label), report["created"] or report["issued"],
                                     report["printed"]))
    if proof["reason"] == "multiple_results" and proof.get("ordered_results"):
        return selection_notice(proof["ordered_results"])
    if proof["reason"] == "multiple_results":
        text += " " + " / ".join(proof["candidates"])
    if proof["reason"] in ("posture", "time"):
        def display(value):
            return str(value).removesuffix(".0")

        for item in proof.get("alternatives", ()):
            limits = (display(item["low"]) + "–" + display(item["high"]) if item["low"] is not None
                      else t("labs.proof_up_to", high=display(item["high"])))
            text += " · " + t("labs.proof_" + item["condition"]) + " " + limits + " — " + t(
                "labs.proof_compare_" + item["status"])
    if proof["reason"] == "ratio" and "ratio_pct" in proof:
        text += " " + t("labs.proof_ratio_value", value=str(proof["ratio_pct"]).removesuffix(".0"))
    if proof["reason"] in ("recommended", "unsigned", "threshold"):
        text += " «" + clean(proof["printed_reference"]) + "»"
    if proof.get("category"):
        text += " · " + proof["category"]
    if proof.get("printed_comment") and _grade(proof["printed_comment"]) != _grade(proof.get("category")):
        text += " · " + t("labs.proof_comment") + " «" + proof["printed_comment"] + "»"
    return text
