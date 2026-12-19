"""Recognise bounded result columns. Keep unreadable rows as audit candidates."""
from __future__ import annotations

import re
from dataclasses import replace

from .lab_cells import Row, clean

_AMINO = {
    "1-Метилгистидин (1-MH)": "aa_methylhistidine_1",
    "3-Метилгистидин (3-MH)": "aa_methylhistidine_3",
    "Аденозилгомоцистеин (Agc)": "aa_adenosylhomocysteine",
    "Аланин (Ala)": "aa_alanine",
    "Алло-изолейцин (Ail)": "aa_alloisoleucine",
    "Альфа-аминоадипиновая кислота (Aad)": "aa_aaa",
    "Альфа-аминомасляная кислота (aAba)": "aa_aaba",
    "Ансерин (Ans)": "aa_anserine",
    "Аргинин-янтарная кислота, аргининосукцинат (Ars)": "aa_argininosuccinate",
    "Аспарагин (Asn)": "aa_asparagine",
    "Аспарагиновая кислота (Asp)": "aa_aspartate",
    "Ацетилтирозин (Aty)": "aa_acetyltyrosine",
    "Бета-аланин (Bal)": "aa_beta_alanine",
    "Бета-аминоизомасляная кислота (bAib)": "aa_baiba",
    "Валин (Val)": "valine",
    "Гамма-аминомасляная кислота (gABA)": "aa_gaba",
    "Гидроксилизин (Hly)": "aa_hydroxylysine",
    "Гидроксипролин (Hyp)": "aa_hydroxyproline",
    "Гистидин (His)": "aa_histidine",
    "Глицин (Gly)": "aa_glycine",
    "Глутамин (Gln)": "aa_glutamine",
    "Глутаминовая кислота (Glu)": "aa_glutamate",
    "Гомоцистин (Hcy)": "aa_homocystine",
    "Гомоцитруллин (Hci)": "aa_homocitrulline",
    "Изолейцин (Ile)": "aa_isoleucine",
    "Карнозин (Car)": "aa_carnosine",
    "Лейцин (Leu)": "aa_leucine",
    "Лизин (Lys)": "aa_lysine",
    "Метионин (Met)": "aa_methionine",
    "Орнитин (Orn)": "aa_ornithine",
    "Пипеколиновая кислота (PA)": "aa_pipecolic",
    "Пролин (Pro)": "aa_proline",
    "Саркозин (Sar)": "aa_sarcosine",
    "Сахаропин (Sac)": "aa_saccharopine",
    "Серин (Ser)": "aa_serine",
    "Таурин (Tau)": "aa_taurine",
    "Тирозин (Tyr)": "aa_tyrosine",
    "Треонин (Thr)": "aa_threonine",
    "Фенилаланин (Phe)": "aa_phenylalanine",
    "Фосфосерин (Pse)": "aa_phosphoserine",
    "Фосфоэтаноламин (Pet)": "aa_phosphoethanolamine",
    "Цистатионин (Cyst)": "aa_cystathionine",
    "Цистеинсульфат(SSC)": "aa_cysteine_sulfate",
    "Цистин (Cys)": "aa_cystine",
    "Цитруллин (Cit)": "citrulline",
    "Этаноламин (Eta)": "aa_ethanolamine",
    "Аргинин (Arg)": "aa_arginine",
    "Триптофан (Trp)": "aa_tryptophan",
}
_PANEL = "Аминокислоты в плазме крови"
_CELL = {
    ("Эритроциты(RBC)", "10*12/L"): "rbc",
    ("Тромбоциты(PLT)", "10*9/L"): "platelets",
    ("Липопротеин (а)", "мг/дл"): "lpa_mass",
    ("Эстрадиол", "пг/мл"): "estradiol_saliva_pg",
    ("Антитела к цитомегаловирусу lgG, CMV IgG авидность", "%"): "cmv_igg_avidity",
}


_SERUM = {
    ("Антитела к тиреоидной пероксидазе", "МЕ/мл"): "anti_tpo",
    ("Индекс прогрессирующей периферической конверсии (ИППК)", "индекс"): "thyroid_ippk",
    ("Интегральный тиреоидный индекс", "индекс"): "thyroid_iti",
    ("Фруктозамин", "мкмоль/л"): "fructosamine",
    ("Креатинкиназа", "Ед/л"): "ck",
    ("Иммуноглобулин А", "г/л"): "iga",
    ("Простатспецифический антиген (ПСА общий)", "нг/мл"): "psa_total",
    ("Простатспецифический антиген (ПСА свободный)", "нг/мл"): "psa_free",
    ("Глобулин связывающий половые гормоны", "нмоль/л"): "shbg",
    ("Инсулиноподобный фактор роста I", "нг/мл"): "igf1",
    ("Фолликулостимулирующий гормон", "мМЕ/мл"): "fsh",
    ("Тестостерон свободный", "пг/мл"): "free_testosterone",
    ("Ингибин Б", "пг/мл"): "inhibin_b",
    ("Антитела к глиадину, IgA", "U/ml"): "anti_gliadin_iga",
    ("Антитела к глиадину IgG", "U/ml"): "anti_gliadin_igg",
    ("ОЖСС", "мкмоль/л"): "tibc",
    ("Индекс ПСА", "%"): "psa_free_pct",
    ("Скорость клубочковой фильтрации (формула Кокрофта-Голта)", "мл/мин/1.73 кв.м."): "creatinine_clearance_cg",
    ("Скорость клубочковой фильтрации (MDRD)", "мл/мин/1.73 кв.м."): "egfr_mdrd",
    ("Т3 общий", "нмоль/л"): "t3_total",
    ("Медь", "мкмоль/л"): "copper_total",
}
_DIFF = {"Незрелые гранулоциты": "ig", "Нейтрофилы": "neut", "Эозинофилы": "eos",
         "Базофилы": "baso", "Лимфоциты": "lymph", "Моноциты": "mono"}


def complete_label(row, text):
    """Match a unique line by the exact cell, including the measured quantity."""
    tails = {"Простатспецифический антиген": r"\(ПСА (?:общий|свободный)\)",
             "Глобулин связывающий половые": "гормоны",
             "Индекс прогрессирующей": r"периферической конверсии \(ИППК\)"}
    if row.label not in tails:
        return row
    line = re.escape(" ".join((row.label, row.result, row.unit)))
    starts = list(re.finditer(r"(?m)^" + line + r"(?: |$)", text))
    if len(starts) == 1:
        tail = re.match(r"[^\n]*\n(" + tails[row.label] + r")(?: значени[яе]?)?(?:\n|$)", text[starts[0].end():])
        if tail:
            return replace(row, label=row.label + " " + tail[1])
    return row


def marker(row):
    if row.specimen == "сыворотка" and (row.label, row.unit) in _SERUM:
        return _SERUM[row.label, row.unit]
    if row.specimen == "кровь цельная" and row.label in _DIFF and row.unit in ("%", "10*9/L"):
        return _DIFF[row.label] + ("_pct" if row.unit == "%" else "_abs")
    if row.label == "Литий" and row.unit == "мг/л" and row.section == "serum_plasma" and row.specimen == "serum":
        return "lithium"
    if row.section == "translated_rbd" and row.unit == "BAU/ml":
        return "sars_cov_2_s_total_antibodies"
    if (row.section == "Индексы аминокислот (расчётные показатели)" and not row.unit
            and row.label in _RATIOS and row.specimen in ("кровь цельная", "плазма")):
        return "aa_ratio_" + _RATIOS[row.label]
    if row.section == "urinalysis" and row.label == "Относительная плотность" and not row.unit:
        if re.fullmatch(r"1[.,]0[0-4]\d", row.result) and re.fullmatch(r"1[.,]0\d\d - 1[.,]0\d\d", row.reference):
            return "urine_density"
    if row.section == "urinalysis" and row.label == "РН реакция" and not row.unit:
        return "urine_ph"
    if row.section == _PANEL and row.unit == "мкмоль/л" and row.specimen in ("кровь цельная", "плазма"):
        return _AMINO.get(row.label)
    if (row.label, row.unit) in _ASSAY_CELLS and row.specimen in ("", "сыворотка", "serum"):
        return _ASSAY_CELLS[row.label, row.unit]
    key = _CELL.get((row.label, row.unit))
    if key == "estradiol_saliva_pg" and row.specimen != "saliva":
        return None
    if key in ("platelets", "rbc") and row.specimen != "кровь цельная":
        return None
    return key


def count_units(pg, rows):
    """Recover a flattened exponent only from superscript glyphs in this exact grid."""
    wanted = {**dict.fromkeys(_DIFF, "9"), "Эритроциты(RBC)": "12", "Тромбоциты(PLT)": "9"}
    if not any(r.label in wanted for r in rows) or not hasattr(pg, "find_tables"):
        return rows
    proof: dict = {}
    for table in pg.find_tables():
        for cells, boxes in zip(table.extract(), table.rows):
            if len(cells) != 8:
                continue
            for j in (0, 4):
                label, unit, value, ref = map(clean, cells[j:j + 4])
                exp = wanted.get(label)
                if not exp or unit != "10" + exp + "/л" or not boxes.cells[j+1]:
                    continue
                chars = sorted(pg.within_bbox(boxes.cells[j+1]).chars, key=lambda x: x["x0"])
                if not chars:
                    continue
                raised = "".join(c["text"] for c in chars if c["size"] < chars[0]["size"]
                                 and c["bottom"] < chars[0]["bottom"])
                proof.setdefault((label, unit, value, ref), []).append(raised == exp)
    return [replace(r, unit="10*" + wanted[r.label] + "/L", section=r.unit)
            if proof.get((r.label, r.unit, r.result, r.reference)) == [True] else r for r in rows]


def amino_rows(pg, page, specimen, raw):
    """Numbered rows under a complete header. Neither a reference nor a row number is a result."""
    if specimen not in ("кровь цельная", "плазма") or _PANEL not in raw or "мкмоль/л" not in raw:
        return []
    lines: list[list[dict]] = []
    for w in sorted(pg.extract_words(), key=lambda x: (x["top"], x["x0"])):
        if not lines or w["top"] - lines[-1][0]["top"] > 3:
            lines.append([])
        lines[-1].append(w)
    for line in lines:
        line.sort(key=lambda w: w["x0"])

    def join(words):
        return " ".join(w["text"] for w in words)

    headers = [i for i, line in enumerate(lines)
               if join(line) == "Показатель Результат Комментарий Норма Единицы"]
    if len(headers) == 2 and any(join(line) == "Индексы аминокислот (расчётные показатели)"
                                  for line in lines[headers[1]+1:headers[1]+3]):
        lines = lines[:headers[1]]
        headers = headers[:1]
    if len(headers) != 1:
        return []
    start = headers[0]
    _, val, comment, norm, unit = lines[start]
    left = val["x0"] - 4
    right = (val["x1"] + comment["x0"]) / 2
    refs = (comment["x1"] + norm["x0"]) / 2
    units = (norm["x1"] + unit["x0"]) / 2
    rows = []
    for i in range(start+1, len(lines)):
        line = lines[i]
        if not re.fullmatch(r"\d+\.", line[0]["text"]):
            continue
        def cells(words, a, b):
            return join(w for w in words if a <= (w["x0"] + w["x1"]) / 2 < b)
        name = cells(line[1:], 0, left)
        result = cells(line, left, right)
        printed = cells(line, units, float("inf"))
        ref = cells(line, refs, units)
        for follow in lines[i+1:i+3]:
            if follow[0]["top"] - line[0]["top"] > 26 or re.match(r"\d+\.", follow[0]["text"]) and follow[0]["x0"] < left:
                break
            if follow[0]["x0"] >= refs and not ref:
                ref = cells(follow, refs, units)
            elif not name.endswith(")") and follow[-1]["x1"] < left:
                name += " " + join(follow)
            else:
                break
        if not re.fullmatch(r"(?:[<>]=?|[≤≥])?\s*\d+(?:[.,]\d+)?", result):
            result = ""
        rows.append(Row(name, result, printed, ref, page, section=_PANEL,
                        comment=cells(line, right, refs)))
    return rows


def _serum_lithium(body, page):
    if (len(re.findall(r"(?m)^Биоматериал:", body)) != 1
            or not re.search(r"(?m)^Биоматериал: Сыворотка крови(?: |;|$)", body)
            or len(re.findall(r"(?m)^Литий\b", body)) != 1):
        return
    number = r"\d+(?:[.,]\d+)?"
    match = re.search(
        rf"(?m)^Показатель Единицы Результат Комментарии Справочная информация\n"
        rf"В сыворотке/плазме:\n({number} - {number})\nТерапевтический интервал:\n"
        rf"Литий мг/л ((?:[<>]=?|[≤≥])? *{number})\n{number} - {number}\nТоксические эффекты:\nвыше {number}$", body)
    if match:
        yield Row("Литий", match[2], "мг/л", match[1], page, specimen="serum", section="serum_plasma")


def extra_lines(text, specimen):
    """Require the printed unit and supported context on the same page."""
    for page, data in enumerate(text.split("\f"), 1):
        if "Литий мг/л" in data and specimen in (None, "blood", "serum"):
            yield from _serum_lithium(data, page)
        for line in data.splitlines():
            match = re.fullmatch(r"(Липопротеин \(а\)|Эстрадиол) ((?:[<>]=?|[≤≥])?\s*\d+(?:[.,]\d+)?) "
                                 r"(мг/дл|пг/мл)(?: ([<>≤≥]\s*\d+(?:[.,]\d+)?))?", clean(line))
            if not match:
                continue
            label, value, unit, ref = match.groups()
            if label == "Эстрадиол":
                if len(re.findall(r"(?m)^Биоматериал:", text)) != 1 or not re.search(r"(?m)^Биоматериал: Слюна(?:;|$)", text):
                    continue
            elif specimen not in (None, "serum", "plasma") or re.search("слюна|моча", text, re.I):
                continue
            yield Row(label, value, unit, ref or "", page, specimen="saliva" if label == "Эстрадиол" else specimen or "")


_APPEARANCE = {"Цвет": "color", "Форма": "form", "Консистенция": "texture", "Запах": "odor"}


def physical_rows(tables, page, text):
    """Only take unheaded cells within a specifically identified panel."""
    for table in tables:
        urine = "Анализ мочи общий" in text and {"Цвет", "Мутность", "Относительная плотность"} <= {
            clean(r[0]) for r in table if len(r) == 4}
        blot = "Антинуклеарные антитела, иммуноблот" in text
        stool = ("Биоматериал: Кал" in text and any(
            clean(row[0]).startswith(("Макроскопическое исследование", "Физические свойства:"))
            for row in table if row) and {"Цвет", "Консистенция"} <= {
                clean(row[0]) for row in table if len(row) == 3})
        for row in table:
            cells = list(map(clean, row))
            if stool and len(cells) == 3 and cells[0] in _APPEARANCE:
                yield Row(cells[0], cells[1], "", cells[2], page, specimen="stool", section="macroscopic")
            if len(cells) == 2 and cells[0] == "РНК SARS-CoV-2 (COVID-19)" and "ПЦР" in text:
                yield Row(*cells, "", "", page, section="PCR")
            if len(cells) != 4:
                continue
            label, result, unit, ref = cells
            if urine or (blot and label.startswith("АТ к ")):
                yield Row(label, result, unit, ref, page, section="urinalysis" if urine else "immunoblot")
            if label == "Трипель фосфаты" and ref == "в п/зр." and "Моча разовая" in text:
                yield Row(label, result, ref, unit, page, section="urinalysis")


_ASSAY_CELLS = {
    ("АТ к циклическому цитруллин-содержащему пептиду (anti-ССP)", "МЕ/мл"): "anti_ccp_iu_ml",
    ("Антитела к капсидному антигену вируса Эпштейна-Барр lgG, EBV VCA lgG", "УЕ"): "ebv_vca_igg_au",
    ("Антитела к капсидному антигену вируса Эпштейна-Барр lgG, EBV VCA lgG, авидность", "%"): "ebv_vca_igg_avidity",
    ("Антитела к возбудителю коклюша IgG, Bordetella pertussis lgG", "Ед/мл"): "pertussis_igg_u_ml",
    ("Антитела к дифтерийной палочке, Corynebacterium diphtheriae", "МЕ/мл"): "diphtheriae_ab_iu_ml",
    ("Антитела к цитомегаловирусу lgM, CMV IgM", "УЕ"): "cmv_igm_au",
    ("Антитела к цитомегаловирусу lgG, CMV IgG", "РЕ/мл"): "cmv_igg_ru",
    ("Антитела к кандиде lgG, Candida alb. IgG", "УЕ"): "candida_igg_au",
    ("Антитела к аспергиллусу IgG, Aspergillus lgG", "УЕ"): "aspergillus_igg_au",
    ("Антитела к вирусу простого герпеса 1 и 2 типов lgG, HSV IgG", "УЕ"): "hsv12_igg_au",
    ("Антитела к вирусу простого герпеса 1 и 2 типов lgM, HSV IgM", "УЕ"): "hsv12_igm_au",
    ("Антитела к капсидному антигену вируса Эпштейна-Барр lgM, EBV VCA lgM", "УЕ"): "ebv_vca_igm_au",
    ("Chlamydia trachomatis, антитела IgG", "титр"): "chlamydia_trachomatis_igg_titer",
    ("Candida albicans, антитела IgG", "коэф. позитивности"): "candida_igg_coi",
    ("Aspergilius IgG", "коэф. позитивности"): "aspergillus_igg_coi",
    ("Chlamydia pneumoniae, антитела IgG", "ОП"): "chlamydia_pneumoniae_igg_od",
}


def assay_scale(reference, value, censored, titer=False):
    """Parse only complete labelled bands in a single assay's reference cell."""
    number = r"\d+(?:[.,]\d+)?"
    limit = re.compile(rf"([<>]=?)?\s*({number})\s*%?(?:\s*-\s*(<=|<|=<)?\s*({number})\s*%?)?\s*-?\s*(.+)")
    grade = re.compile(r"(?:(?:антитела|результат) )?(?:(?:не )?обнаружены|отрицательн(?:ый|о)|"
                       r"(?:высоко)?положительн(?:ый|о)|сомнительн(?:ый|о)|неопредел[её]нный(?: результат)?|"
                       r"присутствие (?:низко|высоко)авидных антител)\b", re.I)
    raw = re.sub(r"[—–]", "-", reference).replace("≤", "<=").replace("≥", ">=")
    raw = re.sub(r"(?i)\bменее\s+", "<", raw)
    raw = re.sub(r"(?i)\bболее\s+", ">", raw)
    if "высокоавидных антител" in clean(raw):
        raw = re.sub(r"\s*\(указывает\s+на давнюю инфекцию\)\.\s*отрицательно - антитела "
                     r"не\s+обнаружены, расч[её]т авидности\s+произвести невозможно\.$", "", raw)
        raw = re.sub(r"\s*\(нельзя\s+исключить первичное\s+инфицирование\)", "", raw)
    if titer:
        if not re.fullmatch(r"\s*[<>]=?\s*1:[1-9]\d* +отрицательно\s*", raw, re.I):
            return {}
        raw = raw.replace("1:", "")
    # Continuations may describe timing. Neither their numbers nor instructions
    # are part of the grade. A second unparsed band invalidates the selection.
    fragments = re.split(r"(?:;|\n)+\s*(?=[<>=\d])", re.sub(r"([<>])\s*\n\s*(?=\d)", r"\1", raw))
    table = []
    for part in fragments:
        band = clean(part).strip(" ;")
        m = limit.fullmatch(band)
        if not m:
            return {}
        sign, a, end, b, text = m.groups()
        sign = sign or ""
        label = grade.match(text)
        if not label or sign == "=" or (not b and not sign) or (b and sign not in ("", ">=")):
            return {}
        rest = text[label.end():].strip(" ;,.")
        if rest and (not text[label.end():].startswith((",", ".", ";")) or
                     re.search(r"[<>]|(?:^|\s)\d+(?:[.,]\d+)?\s*-\s*\d+[.,]\d+|отрицател|положител|сомнител", rest, re.I)):
            return {}
        lo, hi = None, None
        first = float(a.replace(",", "."))
        if b:
            lo, hi = first, float(b.replace(",", "."))
            if lo >= hi:
                return {}
            fits = lo <= value and (value < hi if end == "<" else value <= hi)
            relation = "range_open_high" if end == "<" else "range"
        elif sign.startswith("<"):
            hi = first
            fits = value < hi if sign == "<" else value <= hi
            relation = sign
        else:
            lo = first
            fits = value > lo if sign == ">" else value >= lo
            relation = sign
        table.append(dict(raw=part.strip(), label=label[0], ref_low=lo, ref_high=hi,
                          matches=None if censored else fits, relation=relation))
    if censored:
        # A strict upper/lower bound can select a tail only if every possible
        # reading belongs to it, and every other band is disjoint from it.
        op = {"<=": "≤", ">=": "≥"}.get(censored, censored)
        for row in table:
            lo, hi = row["ref_low"], row["ref_high"]
            if op in ("<", "≤") and lo is None and (value < hi or
                    (value == hi and (op == "<" or row["relation"] == "<="))):
                row["matches"] = all(other is row or (other["ref_low"] is not None and
                    (other["ref_low"] > value or (other["ref_low"] == value and op == "<"))) for other in table)
            if op in (">", "≥") and hi is None and (value > lo or
                    (value == lo and (op == ">" or row["relation"] == ">="))):
                row["matches"] = all(other is row or (other["ref_high"] is not None and
                    (other["ref_high"] < value or (other["ref_high"] == value and op == ">"))) for other in table)
    hits = [band["label"] for band in table if band["matches"]]
    return {"reference_table": table, "reference_kind": "scale",
            "reference_grade": hits[0] if len(hits) == 1 else None}


_RATIOS = {"Phe : Tyr": "phe_tyr", "Glu : Gln": "glu_gln", "Trp : LNAA": "trp_lnaa",
           "aABA : Leu": "aaba_leu", "Hyp : Pro": "hyp_pro"}


def ratios(text, page):
    heading = "Индексы аминокислот (расчётные показатели)"
    header = "Показатель Результат Комментарий Норма Единицы"
    if text.count(heading) != 1:
        return
    prefix, body = text.split(heading)
    if not prefix.strip().endswith(header):
        return
    for line in body.split(header)[0].splitlines():
        m = re.fullmatch(r"(.+?) \* (\d+(?:[.,]\d+)?) (?:(повышено|понижено) )?(\d+(?:[.,]\d+)? - \d+(?:[.,]\d+)?)", clean(line))
        if m and m[1] in _RATIOS:
            yield Row(m[1], m[2], "", m[4], page, section=heading, comment=m[3] or "")


def graphic_limits(page, key, value):
    """Two ticks of a uniquely aligned blue/green/red bitmap on a vitamin row."""
    import io
    if not getattr(page, "images", ()):
        return None
    try:
        from PIL import Image
    except ImportError:
        return None
    words = page.extract_words()
    names = {"vitamin_d": ("25-ОН", "(25-гидроксикальциферол),"),
             "vitamin_d3_25oh": ("25-OH-витамин", "(холекальциферол)")}
    tag, qualifier = names[key]
    hits = []
    for m in getattr(page, "images", ()):
        if not (100 <= m["width"] <= 300 and 3 <= m["height"] <= 15 and
                100 <= m["srcsize"][0] <= 2400 and 5 <= m["srcsize"][1] <= 160):
            continue
        band = [w for w in words if m["top"] - 14 < w["top"] < m["top"]+4 and w["x1"] < m["x0"]]
        text = [w["text"] for w in band]
        if tag not in text or qualifier not in text or text.count("нг/мл") != 1:
            continue
        numbers = [float(w.replace(",", ".")) for w in text if re.fullmatch(r"\d+(?:[.,]\d+)?", w)]
        ticks = [w for w in words if abs(w["top"]-m["bottom"]) <= 2 and
                 m["x0"] <= w["x0"] <= m["x1"]]
        if numbers != [value] or len(ticks) != 2 or not all(re.fullmatch(r"\d+(?:[.,]\d+)?", w["text"]) for w in ticks):
            continue
        raw = m["stream"].get_data()
        if not isinstance(raw, bytes) or len(raw) > 1024*1024 or not raw.startswith((b"\xff\xd8", b"\x89PNG")):
            continue
        try:
            with Image.open(io.BytesIO(raw)) as img:
                if img.size != m["srcsize"] or img.mode != "RGB":
                    continue
                def colour(x):
                    red, green, blue = img.getpixel((x, img.height//2))
                    if max(red, green, blue) - min(red, green, blue) < 20:
                        return -1
                    return max(range(3), key=(red, green, blue).__getitem__)
                edges = [int(((w["x0"]+w["x1"])/2 - m["x0"]) * img.width/m["width"]) for w in ticks]
                pad = max(2, int(img.width*.065))
                if not (pad < edges[0] < edges[1]-2*pad and edges[1]+pad < img.width):
                    continue
                if [colour(x + step) for x in edges for step in (-pad, pad)] != [2, 1, 1, 0]:
                    continue
                low, high = (float(w["text"].replace(",", ".")) for w in ticks)
                if low < high:
                    hits.append((low, high))
        except (OSError, ValueError, Image.DecompressionBombError):
            continue
    return hits[0] if len(hits) == 1 else None
