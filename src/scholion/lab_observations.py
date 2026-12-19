"""Printed non-scalar lab observations, kept outside numeric marker series.

An absent analyte is not zero, a microscopy interval is not its midpoint, and
negative PCR targets must not become blood measurements. Recognition is proposed;
references are transcribed, never invented or clinically graded here.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from . import core, i18n


def _catalogue() -> dict:
    return json.loads(core.knowledge_path("lab_observations.json").read_text(encoding="utf-8"))


def _names(spec: dict) -> list:
    return [n for label in spec.get("labels", {}).values() for n in label.get("names", [])]


def _label_hit(line: str, spec: dict):
    for name in sorted(_names(spec), key=len, reverse=True):
        if line.casefold().startswith(name.casefold()):
            end = len(name)
            if end == len(line) or not line[end].isalnum():
                return name
    return None


def _result(tail: str, vocabulary: list, allow_interval: bool, unit_names: list):
    candidates = []
    for entry in vocabulary:
        for name in _names(entry):
            m = re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", tail, re.I)
            if m:
                candidates.append((m.start(), -len(name), m, entry["code"]))
    if allow_interval:
        scalar = re.match(r"^(\d+(?:[.,]\d+)?)(?=\s|$)", tail)
        if scalar:
            candidates.append((0, -len(scalar.group()), scalar, "count"))
        m = re.search(r"(?<![\w.,])\d+(?:[.,]\d+)?\s*[-–—]\s*\d+(?:[.,]\d+)?(?![\w.,])", tail)
        if m:
            candidates.append((m.start(), -len(m.group()), m, "interval"))
    if not candidates:
        return None
    _, _, match, code = min(candidates, key=lambda x: x[:2])
    if allow_interval and match.start() != 0:
        return None  # Never take a reference after an unrecognised result.
    out: Dict[str, Any] = {"kind": code if code in ("interval", "count") else "qualitative",
                           "result_text": match.group(), "code": code}
    if code == "count":
        out["value"] = float(match.group().replace(",", "."))
    if code == "interval":
        low, high = re.split(r"\s*[-–—]\s*", match.group())
        out["low"], out["high"] = float(low.replace(",", ".")), float(high.replace(",", "."))
        if out["low"] > out["high"]:
            return None
    rest = tail[match.end():].strip()
    # Unit spellings are input data, not assumed canonical units.
    for unit in sorted(unit_names, key=len, reverse=True):
        if rest.casefold().startswith(unit.casefold()):
            out["unit"] = rest[:len(unit)]
            rest = rest[len(unit):].strip()
            break
        if rest.casefold().endswith(" " + unit.casefold()):
            out["unit"] = rest[-len(unit):]
            rest = rest[:-len(unit)].strip()
            break
    # A row can have no reference. The unparsed prefix is the wrapped assay
    # name, not a reference; only text AFTER the observed result is retained.
    out["reference_text"] = rest
    return out


def parse_observations(text: str) -> List[dict]:
    """Read bounded result rows; repeated bilingual printouts are one observation."""
    cat = _catalogue()
    specs = cat["markers"]
    pages = text.split("\f")
    native = getattr(text, "page_count", None) == len(pages)
    numbered = [(page, " ".join(s.split())) for page, body in enumerate(pages, 1)
                for s in body.splitlines() if s.strip()]
    lines = [line for _, line in numbered]

    def cite_pcr(item, first, last):
        # A translated copy has its own citation. Never borrow coordinates
        # from a previous file or from a separately sliced text section.
        if native and item["key"].startswith("pcr_") and numbered[first][0] == numbered[last][0]:
            item["source_record"] = {"pages": [numbered[first][0]], "label": item["label"],
                                     "result": item["result_text"], "unit": item.get("unit", ""),
                                     "reference": item["reference_text"], "material": item["specimen"]}
    lower = text.casefold()
    specs = {key: spec for key, spec in specs.items()
             if any(token.casefold() in lower for label in spec["labels"].values()
                    for token in label.get("form_require", []))}
    out: List[dict] = []
    # Some English PCR forms also print a reagent identifier on a row
    # beginning with the target name. Require a complete result row.
    if "pcr_sars_cov_2" in specs and any(re.fullmatch(
            r"Test RNA of SARS- ?CoV-2 \(COVID-19\) Real-Time PCR", line, re.I) for line in lines):
        for i, line in enumerate(lines):
            hit = re.fullmatch(r"(RNA SARS-CoV-2(?: \(COVID-19\))?) (Negative|Positive|Not detected|Detected)",
                               line, re.I)
            if hit:
                result = _result(hit[2], cat["results"], False, [])
                if result:
                    item = dict(result, key="pcr_sars_cov_2", label=hit[1], specimen="unknown",
                                method="PCR", source_row=line, proposed_rule=True)
                    cite_pcr(item, i, i)
                    if not any(equivalent(item, other) for other in out):
                        out.append(item)
    for i, line in enumerate(lines):
        for key, spec in specs.items():
            label = _label_hit(line, spec)
            if not label:
                continue
            segment = line[len(label):].strip()
            # PCR names can wrap on both sides of the result. Stop at another
            # assay; never borrow its result for an empty row.
            last = i
            for following in lines[i + 1:i + 4]:
                if numbered[last + 1][0] != numbered[i][0]:
                    break
                if any(_label_hit(following, s) for s in specs.values()):
                    break
                if _result(segment, cat["results"], spec.get("allow_interval", False), cat.get("synonyms", [])):
                    break
                continuation_result = _result(following, cat["results"], False, cat.get("synonyms", []))
                if not following.startswith("(") and not (continuation_result and
                        following.startswith(continuation_result["result_text"])):
                    break
                segment += " " + following
                last += 1
            result = _result(segment, cat["results"], spec.get("allow_interval", False), cat.get("synonyms", []))
            if not result:
                continue
            if (result["reference_text"].endswith(",") and last + 1 < len(lines)
                    and numbered[last + 1][0] == numbered[i][0]):
                continuation = lines[last + 1]
                if _result(continuation, cat["results"], False, cat.get("synonyms", [])) and not any(
                        _label_hit(continuation, s) for s in specs.values()):
                    result["reference_text"] += " " + continuation
            if key == "urinalysis_color" and not result["reference_text"]:
                fragments = []
                for offset in (-1, 1):
                    if not 0 <= i + offset < len(lines):
                        continue
                    fragment = lines[i + offset]
                    colour = _result(fragment, cat["results"], False, cat.get("synonyms", []))
                    if colour and colour["code"] in ("dark_yellow", "straw_yellow", "light_yellow", "yellow") and (
                            fragment.rstrip(",") == colour["result_text"]):
                        fragments.append(fragment)
                result["reference_text"] = " ".join(fragments)
            specimen = spec["specimen"]
            if spec.get("specimen_from_form"):
                specimen = next((kind for kind, rule in cat.get("specimen_rules", {}).items()
                                 if any(ln.casefold().startswith(prefix.casefold())
                                        for prefix in _names(rule) for ln in lines)), "unknown")
            item = dict(result, key=key, label=line[:len(label)], specimen=specimen,
                        method=spec["method"], proposed_rule=True)
            # No result text, reference or number is sourced from the dictionary.
            # The raw row is bounded, so patient headers/comments are not copied.
            if key.startswith("pcr_"):
                item["source_row"] = " ".join(lines[i:last+1])
                cite_pcr(item, i, last)
            else:
                item["source_row"] = line + (" " + segment if segment != line[len(label):].strip() else "")
            if not any(x["key"] == key and equivalent(x, item) for x in out):
                out.append(item)
    for item in _cell_observations(text, cat["markers"]):
        if not any(x["key"] == item["key"] and equivalent(x, item) for x in out):
            out.append(item)
    return out


def equivalent(a: dict, b: dict) -> bool:
    """Semantic equality ignores translated wording, not intervals or units."""
    if a.get("code") in ("printed_bound", "as_printed") and a.get("result_text") != b.get("result_text"):
        return False
    return all(a.get(k) == b.get(k) for k in ("kind", "code", "low", "high", "value", "unit", "specimen", "method"))


def view(markers=None) -> List[dict]:
    """One latest record per observation key plus complete provenance/history."""
    specs = _catalogue()["markers"]
    out: List[dict] = []
    for key, observation in core.labs().get("observations", {}).items():
        if markers and key not in markers:
            continue
        series = sorted(observation.get("series", []), key=lambda p: p["date"])
        if not series:
            continue
        spec = specs.get(key, {})
        label = spec.get("labels", {}).get(i18n.lang(), {})
        name = label.get("display") or (label.get("names") or [observation.get("name", key)])[0]
        out.append({"key": key, "name": name, **series[-1], "series": series,
                    "proposed_rule": True})
    return out


_BLOT = {
    "АТ к двуспиральной ДНК (дсДНК)": "dsdna", "АТ к нуклеосомам IgG (АНСА)": "nucleosomes",
    "АТ к гистонам (AH)": "histones", "АТ к АГ Смита (Sm)": "sm",
    "АТ к центромере В (CENP-B)": "cenpb", "АТ к топоизомеразе I (Scl-70)": "scl70",
    "АТ к рибосомальному белку Р (анти-RPP)": "rpp",
    "АТ к АГ мембраны митохондрий (АМА-М2)": "ama_m2",
    "АТ к ядерному АГ пролиферирующих клеток (PCNA)": "pcna",
    "АТ к АГ PM-Scl100 (PM1)": "pm_scl100", "АТ к ядерному nRNP/Sm комплексу": "nrnp_sm",
    "АТ к цитоплазматическому АГ SS-A (Ro-52)": "ro52",
    "АТ к цитоплазматическому АГ SS-A (SS-A нативный)": "ssa_native",
    "АТ к цитоплазматическому АГ SS-B (La)": "ssb",
    "АТ к АГ Jo-1 (гистидил-т РНК-синтетаза)": "jo1",
}
_SCREEN = {
    "Сифилис, RPR": "rpr",
    "Антитела к ВИЧ-1 /2, антиген р24 ВИЧ-1": "hiv_ag_ab",
    "Определение поверхностного антигена к вирусу гепатита В (HBsAg)": "hbsag",
    "Определение антигена (HBsAg) вируса гепатита B (Hepatitis B virus) в крови": "hbsag",
    "Антитела к вирусу гепатита C (anti-HCV) суммарные(кач.)": "anti_hcv_total",
}
_URINE = {
    "Цвет": ("color", ""), "Мутность": ("clarity", ""), "Белок": ("protein", "г/л"),
    "Глюкоза": ("glucose", "ммоль/л"), "Кетоновые тела": ("ketone", "ммоль/л"),
    "Билирубин": ("bilirubin", "мкмоль/л"), "Уробилиноген": ("urobilinogen", "мкмоль/л"),
    "Реакция на лейкоциты": ("leukocyte_reaction", "кл/мкл"), "Нитриты": ("nitrite", ""),
    "Реакция на кровь (мг/дл)": ("blood", "мг/дл"),
    "Эпителий плоский": ("squamous_epithelium", "кл/мкл"),
    "Эпителий переходный": ("transitional_epithelium", "кл/мкл"),
    "Эпителий почечный": ("renal_epithelium", "кл/мкл"),
    "Эритроциты": ("rbc", "кл/мкл"), "Лейкоциты": ("wbc", "кл/мкл"),
    "Цилиндры (гиалиновые)": ("hyaline_casts", "ед/мкл"),
    "Цилиндры (патологические)": ("pathological_casts", "ед/мкл"),
    "Бактерии": ("bacteria", "*10^4 кл/мл"), "Грибы": ("fungi", "кл/мкл"),
    "Соли": ("salts", "Ед/мл"), "Сперматозоиды": ("sperm", "кл/мкл"),
    "Трипель фосфаты": ("triple_phosphate_crystals", "в п/зр."),
}
_WORDS = {"не обнаружено": "not_detected", "не обнаружены": "not_detected",
          "обнаружены": "detected", "обнаружено": "detected", "отрицательно": "negative",
          "положительно": "positive", "отсутствуют": "absent"}


def _cell_observations(text, specs):
    """Match the whole result cell. The reference column is never a fallback."""
    from . import lab_cells, lab_columns
    for row in [*getattr(text, "cells", ()), *getattr(text, "rows", ())]:
        name = row.label
        if (row.section == "macroscopic" and row.specimen == "stool" and name in lab_columns._APPEARANCE
                and re.fullmatch(r"[а-яёА-ЯЁ-]+(?: [а-яёА-ЯЁ-]+){0,4}", row.result)):
            key = "stool_appearance_" + lab_columns._APPEARANCE[name]
        elif (row.section == "urinalysis" and name == "Слизь" and row.unit == "-"
              and row.reference.casefold() == "не нормировано" and re.fullmatch(r"\d+(?:[.,]\d+)?", row.result)):
            key = "urinalysis_mucus_unscaled"
        elif row.section == "immunoblot" and name in _BLOT and not row.unit:
            key = "blot_" + _BLOT[name]
        elif row.specimen == "сыворотка" and name in _SCREEN and not row.unit:
            key = "screen_" + _SCREEN[name]
        elif row.section == "PCR" and name == "РНК SARS-CoV-2 (COVID-19)":
            key = "pcr_sars_cov_2"
        elif row.section == "urinalysis" and name in _URINE and row.unit == _URINE[name][1]:
            key = "urinalysis_" + _URINE[name][0]
        else:
            continue
        spec = specs[key]
        item: dict[str, Any] = dict(key=key, label=name, specimen=spec["specimen"], method=spec["method"],
                                   proposed_rule=True, result_text=row.result, reference_text=row.reference,
                                   source_row=lab_cells.clean(" ".join((name, row.result, row.unit, row.reference))),
                                   source_record=lab_cells.cell_context(row, ""))
        if row.unit:
            item["unit"] = row.unit
        token = row.result.casefold()
        code = _WORDS.get(token)
        if key == "urinalysis_color":
            code = {"соломенно-желтый": "straw_yellow", "желтый": "yellow"}.get(token)
        if key == "urinalysis_clarity":
            code = {"прозрачная": "clear", "мутная": "cloudy"}.get(token)
        if key.startswith("stool_appearance_") or key == "urinalysis_mucus_unscaled":
            item.update(kind="qualitative", code="as_printed")
        elif code:
            item.update(kind="qualitative", code=code)
        elif key == "urinalysis_urobilinogen" and re.fullmatch(r"[<>≤≥]\s*\d+(?:[.,]\d+)?", token):
            item.update(kind="qualitative", code="printed_bound")
        elif row.section == "urinalysis" and row.unit in ("кл/мкл", "ед/мкл", "*10^4 кл/мл", "Ед/мл") and re.fullmatch(
                r"\d+(?:[.,]\d+)?", token):
            item.update(kind="count", code="count", value=float(token.replace(",", ".")))
        else:
            continue
        yield item
