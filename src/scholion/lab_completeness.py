"""One local, pre-write inventory shared by import, archive preview and selfcheck.

A match describes the stored reading, never the validity of its reference limits.
A file, an unresolved page, a physical row and a dictionary hint are different
units of account. This module has no write or approval authority.
"""
from __future__ import annotations

from collections import Counter
import hashlib
from pathlib import Path
import re
from typing import Any

from . import core, lab_review, lab_transcripts
from .lab_observations import equivalent
from .i18n import t

STATES = ("matched", "value_only", "absent", "conflict", "review", "page", "context")


def _hint_reason(text, item, found, observations):
    """Classify a scanner hint only. Never remove an underlying physical row."""
    label = item["label"]
    unit = item.get("unit") or ""
    if item.get("page"):
        return "unresolved_layout" if label == "Показатель" and not unit else ""
    if not text or not label:
        return ""
    for point in found.values():
        record = point.get("source_record") or {}
        name = record.get("label") or ""
        if name == label and unit == record.get("unit"):
            return "identified_result"
        if name.startswith("Антитела к аспергиллусу IgG, Aspergillus ") and label.startswith(
                "Антитела к аспергиллусу IgG, Aspergillus <") and "антитела" in label:
            return "reference_note"
        if (unit == "и" and label.removeprefix("Исследования выполнены на оборудовании: ") + " 1 и 2 типов " in name):
            return "identified_result"
    for obs in observations:
        name = obs["label"]
        if (label == name or label == name + " " + obs["result_text"] or
                label == name + " " + obs["result_text"] + " в п/зр." or
                (obs["key"].startswith("blot_") and name.startswith(label + " ") and len(label) >= 16) or
                (obs["key"].startswith("pcr_") and label.startswith((name + " (", name + ",")))):
            return "identified_observation"
    if (re.match(r"^(?:время взятия биоматериала|исследования выполнены на оборудовании|"
                 r"заключение \(внеш\.док\.\).* №|исследование РНК SARS-CoV-2, за)$", label, re.I)
            or (label, unit) in {("СТОЛОМ НОМЕР", "ОВД"), ("Page", "of"), ("Страница", "из")}
            or (label.startswith("Антинуклеарные антитела, иммуноблот (") and unit.startswith("АГ"))):
        return "heading"
    if (re.fullmatch(r"(?:Женщины|Мужчины): \d+(?:[,.]\d+)? -", label)
            or (label in {"Мужчины (от", "Мальчики (до"} and unit.startswith("лет"))
            or label == "немного, умеренно,"
            or (label == "Коэффициент 2/16 больше" and unit == "связывают")):
        return "reference_note"
    if ((label in {"Андрогены", "Эстрогены", "Глюкокортикоиды", "Минералокортикоиды", "Прогестогены"}
         and unit in {"Пучковая", "Клубочковая", "Сетчатая", "Тека", "Гранулез"})
            or (label in {"I ФД =", "II ФД ="} and unit == "фаза")
            or (label in {"Кокки, бациллы", "Анаэробы", "Актинобактерии", "Энтеробактерии",
                          "Грам-отрицательные палочки", "Грибы, дрожжи", "Вирусы", "Хламидии"}
                and unit in {"клеток/грамм", "кл/г"} and "Кокки, бациллы" in text and "Актинобактерии" in text)):
        return "chart_legend"
    if label in {"КОЕ/г менее", "КОЕ/г"} and unit in {"менее", "отсутствует"} and text.count("КОЕ/г") > 1:
        return "unit_fragment"
    if (re.search(r"\brs\d{3,}|NC_\d+\.\d+:g\.", text) and
            re.match(r"^(?:NC_\d+|вариант(?:NC_|$)|(?:гормоны\), )?полиморфизм\b|rs\d+|Генотип [ACGT]/[ACGT])", label)):
        return "genetic_report"
    if re.match(r"^(?:FVC:|PEF:|VC MAX|MEF\d+|Проба с бронхолитиком|Клинически со стороны органов дыхания|"
                r"Компьютерная томография|Эффективная эквивалентная доза|Правая д\.КВР|Хвостатая доля|"
                r"Воротная вена|Печеночные вены|Внутрипеченочные желчные|Размеры[: ]|Холедох:|Желчный проток:|"
                r"Стенки: без особенностей|Селезеночная вена|КДО:|Перикард:|Левая доля ширина:|Перешеек толщина:|"
                r"Единичные\(\d+\) макрофолликулы|(?:Общая|Внутреняя|Наружная): диаметр:|Толщина комплекса интима|"
                r"Большая подкожная вена|Медикаментозная терапия:)", label):
        return "instrumental_report"
    if label == "Рост:" and unit.startswith("см"):
        return "anthropometry"
    if label.startswith("Холестерин/Сholesterol,") and "cholesterol_total" in found:
        return "identified_result"
    if (re.match(r"Коэффициент атерогенности/Atherogenicity \d", label)
            and re.search(r"(?m)^Коэффициент атерогенности/Atherogenicity [\d,.]+ .*\nindex$", text)):
        from .lab_cells import LIPID_INDEX
        src = (found.get("atherogenic_index") or {}).get("source_record") or {}
        if (src.get("label") == LIPID_INDEX and src.get("unit") == "U"
                and src.get("table") == "Липидограмма" and src.get("result")
                and label.split()[2] == src["result"]):
            return "identified_result"
        return "missing_unit"
    if re.match(r"Эндотоксин \(сумма\) \d", label) and "наномоль/мл" in label:
        return "unverified_draw"
    return ""


def _links(text, found, observations, date, path, markers):
    """Connect cells to independent text evidence. No fallback results enter the importer."""
    from . import ingest_labs, lab_cells
    if not getattr(text, "cells", ()) or not date:
        return {}
    evidence: dict = {}
    stamp, audited = ingest_labs.parse_report(text, markers, source=str(path), date_hint=date,
                                             audit_rows=True, evidence=evidence)
    result = {}
    for row in text.cells:
        if not row.label or not row.result:
            continue
        candidates = set()
        for obs in observations:
            name = obs["label"]
            if (obs["key"] == "pcr_sars_cov_2" and obs["result_text"] == row.result
                    and "коронавирус SARS" in row.label and row.label.endswith("COVID-19")
                    and text.count("Коронавирус SARS-CoV-2 ПЦР") == 1 and not row.unit
                    and text.count("не обнаружено не обнаружено") == 1):
                candidates.add(obs["key"])
            if (obs["result_text"] == row.result and (obs.get("unit") or "") == row.unit
                    and (name == row.label or (obs["key"].startswith("pcr_") and
                                               row.label.startswith((name + " ", name + ","))))):
                candidates.add(obs["key"])
        for key, reading in found.items():
            src = reading.get("source_record") or {}
            if (row.page in src.get("pages", ()) and src.get("label") == row.label and row.result == src.get("result")
                    and not row.unit and src.get("unit") and lab_cells.embedded(row) == (key, src["unit"])):
                candidates.add(key)
            line = evidence.get(key)
            if (stamp != date or key not in audited or not line or
                    any(audited[key].get(f) != reading.get(f) for f in ("value", "censored", "unit", "method"))):
                continue
            unit = row.unit
            if (key.startswith("est_") and unit.replace(" ", "") == "нмоль/ммолькреатинина"
                    and reading.get("value") == audited[key].get("value")):
                unit = ""
            prefix = " ".join(x for x in (row.label, row.result, unit) if x)
            if ((line + " ").startswith(prefix + " ") and row.page <= text.count("\f")+1
                    and line in text.split("\f")[row.page-1].splitlines()):
                candidates.add(key)
        if len(candidates) == 1:
            result[row] = next(iter(candidates))
    return result


def summary(report):
    counts = (report.get("completeness") or {}).get("counts")
    if not counts:
        return ""
    return t("labs.inventory", **{k: int(counts.get(k, 0)) for k in (*STATES, "unassessed", "unique_absent", "repeats")})


def review_lines(report):
    """Explain named refusals in the same source inventory as the local preview."""
    docs = (report.get("completeness") or {}).get("documents", [])
    for doc in sorted(docs, key=lambda d: not any(
            row.get("report_order", {}).get("preferred") for s in d["sections"] for row in s["rows"])):
        if doc.get("date_basis") == "registration":
            yield " · ".join((doc["file"], t("labs.inventory.registration")))
        for section in doc["sections"]:
            if "source_table" in section:
                table = section["source_table"]
                yield " · ".join((doc["file"], table["title"], str(table["count"]), table["note"]))
            for row in section["rows"]:
                if row.get("ordered_results"):
                    from .lab_cells import selection_notice
                    yield " · ".join(filter(None, (doc["file"], section.get("date"), row.get("label") or row["marker"],
                                                    selection_notice(row["ordered_results"]))))
                if row.get("report_order"):
                    order = row["report_order"]
                    label = "latest_" + order["basis"] if order["preferred"] else "earlier"
                    values = [" ".join(str(c.get(k) or "") for k in ("result", "unit", "reference")).strip()
                              for c in row.get("candidates", ())]
                    yield " · ".join(filter(None, (doc["file"], row["marker"], t("labs.inventory." + label),
                                                  order["created"] or order["issued"], row.get("printed_row"),
                                                  " / ".join(values))))
                if row.get("label") and row["reason"] in ("missing_unit", "unverified_draw"):
                    yield " · ".join((doc["file"], row["label"], t("labs.inventory." + row["reason"])))


def unresolved(report):
    counts = (report.get("completeness") or {}).get("counts", {})
    return any(counts.get(k) for k in ("absent", "unassessed", "conflict", "review", "page", "value_only"))


def outside_panel(text):
    """Classify a non-lab document only after checking for hybrid result layouts."""
    if getattr(text, "cells", ()) or getattr(text, "rows", ()):
        return ""
    genetic = text.count("Генотип") >= 3 and "Единицы" not in text
    if genetic:
        text = re.sub(r"(?im)^Биоматериал: Кровь цельная с ЭДТА *(?:Направивший врач:)? *$", "", text)
    if re.search(r"Биоматериал:|Результат +(?:Ед|Норм)|Показатель +Результат|Референсные значения|"
                 r"(?:моль|мг|мкг|нг|МЕ|Ед|г|мкЕд)/(?:л|мл)|10[\^*]?\d+/л|(?:^|\s)\d+[.,]\d+ *%"
                 r"|(?:гемоглобин|лейкоциты|ферритин|глюкоза|креатинин|ттг) +[<>≤≥]? *\d", text, re.I):
        return ""
    if genetic:
        return "genetic_report"
    if (re.search(r"заключение", text, re.I) and re.search(
            r"ультразвуков|УЗИ\b|исследование лучевой|велоэргометрия|\bЭКГ\b|магнитно-резонансная томография",
            text, re.I)):
        return "instrumental_report"
    without_dates = re.sub(r"\b\d\d\.\d\d\.(?:\d{4}|\d\d)\b", "", text)
    if ("ЗВОНОК ПАЦИЕНТУ ПО ТЕЛЕФОНУ" in text and not re.search(r"\d+[.,]\d+", without_dates)
            or re.search("диагноз", text, re.I) and re.search("протокол приема|анамнез", text, re.I)):
        return "consultation"
    return ""


def _report_identity(text, stamp):
    """Match a single draw and order, including abbreviated continuation headers."""
    from . import lab_pdf_tables as pdf
    orders = set(pdf._ORDER.findall(text))
    names = pdf._PATIENT.findall(text.casefold())
    births = set(re.findall(r"Дата рождения: *(\d\d\.\d\d\.\d{4})", text))
    if len(orders) != 1 or len(births) != 1 or not names or min(map(len, names[0])) < 2:
        return None
    name = names[0]
    short = (name[0], name[1][0], name[2][0])
    initials = re.findall(r"фамилия и\.о\.:\s*([а-яё-]+) +([а-яё])\. *([а-яё])\.", text.casefold())
    if any(n not in (name, short) for n in names) or any(n != short for n in initials):
        return None
    return (stamp, orders.pop(), name, births.pop())


def _issued(text, stamp):
    """A date printed on the report takes priority. PDF time is only a display tie-break."""
    from datetime import datetime
    printed = set(re.findall(r"Дата выдачи анализа:? +(\d\d\.\d\d\.\d{4})(?!\d)", text))
    if len(printed) != 1:
        return None
    try:
        issued = datetime.strptime(printed.pop(), "%d.%m.%Y").date()
        if issued < datetime.fromisoformat(stamp).date():
            return None
    except ValueError:
        return None
    raw = getattr(text, "created_at", "")
    created = ""
    if isinstance(raw, str) and re.fullmatch(r"D:\d{14}[+-]\d\d'\d\d'", raw):
        try:
            ts = datetime.strptime(raw.replace("'", ""), "D:%Y%m%d%H%M%S%z")
            if ts.date() == issued and ts.replace(tzinfo=None) >= datetime.fromisoformat(stamp):
                created = ts.isoformat()
        except ValueError:
            pass
    return issued.isoformat(), created


def _rank_reports(docs, headers):
    """Prefer a newer document for inspection, never resolve a conflicting measurement by age."""
    groups: dict = {}
    for doc in docs:
        for section in doc["sections"]:
            for row in section["rows"]:
                if row["state"] == "conflict" and row["marker"] and section["date"]:
                    group = groups.setdefault((row["marker"], section["date"]), {})
                    group.setdefault(doc.get("sha256"), []).append(row)
    for (_, stamp), group in groups.items():
        if len(group) < 2 or not all(headers.get(h) for h in group):
            continue
        identities = {headers[h][0] for h in group}
        if len(identities) != 1 or next(iter(identities))[0] != stamp:
            continue
        latest_day = max(headers[h][1][0] for h in group)
        top = [h for h in group if headers[h][1][0] == latest_day]
        basis = "issued"
        if len(top) > 1:
            basis = "created"
            times = [headers[h][1][1] for h in top]
            if not all(times) or len({t[-6:] for t in times}) != 1:
                continue
            top = [h for h in top if headers[h][1][1] == max(times)]
        if len(top) != 1:
            continue
        for h, rows in group.items():
            issued, created = headers[h][1]
            for row in rows:
                row["report_order"] = {"preferred": h == top[0], "basis": basis,
                                       "issued": issued, "created": created}


def ranked_conflicts(inventory):
    """Expose the printed alternatives for a draw, independent of file scan order."""
    groups: dict = {}
    for doc in inventory.get("documents", []):
        for section in doc["sections"]:
            for row in section["rows"]:
                order = row.get("report_order")
                if not order or not row.get("printed_row") or row["reason"] != "competing_sources":
                    continue
                group = groups.setdefault((row["marker"], section["date"]), {})
                group[doc["sha256"]] = {**order, "source_sha256": doc["sha256"], "printed": row["printed_row"],
                                        "pages": row.get("pages", [])}
    return {key: sorted(options.values(), key=lambda o: (not o["preferred"], o["source_sha256"]))
            for key, options in groups.items() if any(o["preferred"] for o in options.values())
            and len({o["printed"] for o in options.values()}) > 1}


class Inventory:
    def __init__(self, files, markers):
        self.markers = markers
        self.profile = core.labs()
        self.tables: dict = {}
        self.scale_lines: dict = {}
        self.results: dict = {}
        self.pending_specimens: list = []
        self.samples: dict = {}
        self.page_materials: dict = {}
        self.headers: dict = {}
        self.evidence: dict = {}
        self.cited = {rec.get("source_sha256") for series in self.profile.get("markers", {}).values()
                      for p in series.get("series", ()) if not p.get("specimen")
                      for rec in [p.get("source_record") or {}] if not rec.get("material")
                      and isinstance(rec.get("source_sha256"), str)}
        self.blood_citations = {r["source_sha256"] for series in self.profile.get("markers", {}).values()
                                for p in series.get("series", ()) if p.get("specimen") == "blood"
                                for r in [p.get("source_record") or {}] if isinstance(r.get("source_sha256"), str)}
        self.docs: dict[str, dict[str, Any]] = {}
        self.groups: dict[tuple, list] = {}
        for path in files:
            self.docs[str(path)] = {"file": Path(path).name, "sections": [], "status": "unassessed",
                                    "path_id": hashlib.sha256(str(path).encode()).hexdigest()}

    def source(self, path, digest):
        self.docs[str(path)]["sha256"] = digest

    def _transcribe(self, path, kind, rows, section):
        doc = self.docs[str(path)]
        digest = doc.get("sha256")
        if not rows or not digest:
            return False
        table = lab_transcripts.create(kind, rows, path, section["date"])
        if digest in self.tables and not lab_transcripts.matches(self.tables[digest], table):
            return False
        saved = self.profile.get("source_tables", {}).get(digest)
        state = "absent" if saved is None else "matched" if lab_transcripts.matches(saved, table) else "conflict"
        self.tables.setdefault(digest, table)
        section["source_table"] = {"kind": kind, "count": len(rows), "note": lab_transcripts.describe(table),
                                   "title": t("labs.table."+kind), "state": state}
        for index, row in enumerate(rows):
            ident = (doc["path_id"], digest, kind, index, section["date"])
            entry = {"id": hashlib.sha256(repr(ident).encode()).hexdigest(), "kind": "transcript",
                     "marker": None, "pages": row["pages"], "state": state, "label": row["label"],
                     "reason": table["limitation"], "cell": index+1}
            section["rows"].append(entry)
            self.groups.setdefault(("transcript", digest, index), []).append((entry, row))
        return True

    def inspect(self, path, text):
        """Keep identity private. Replay missing specimen evidence only on cited bytes."""
        from . import ingest_labs as reader, lab_pdf_tables as pdf, reconcile
        doc = self.docs[str(path)]
        digest = doc.get("sha256")
        if not digest or Path(path).suffix.lower() != ".pdf" or getattr(text, "problem", ""):
            return
        kind, rows = getattr(text, "printed_table", ("", []))
        if kind and rows and reader._content_hash(Path(path)) == digest:
            section = {"index": 0, "rows": [], "reason": "", "date": None}
            if self._transcribe(path, kind, rows, section):
                doc["sections"].append(section)
                return True
        if lab_transcripts._MCHC.search(text):
            self.scale_lines[str(path)] = text
        stamps = reader._form_stamps(text)
        registration = reader._DATE_FALLBACK.findall(text) if not stamps else []
        if len(registration) == 1 and reader._DATE_FALLBACK.search(text.split("\f", 1)[0]):
            day, month, year = registration[0]
            stamps = [f"{year}-{month}-{day}"]
        if len(stamps) != 1:
            if not stamps and digest in self.blood_citations:
                try:
                    if reader._content_hash(Path(path)) == digest:
                        for (date, key), proof in reconcile._native_readings(text, path, self.markers).items():
                            self.evidence[digest, key, date] = (proof[0], proof[2])
                except OSError:
                    return
            return
        stamp = stamps[0]
        identity = _report_identity(text, stamp)
        issued = _issued(text, stamp)
        material = reader._result_specimen(text)
        if not identity and not (material and digest in self.cited):
            return
        try:
            if reader._content_hash(Path(path)) != digest:
                return
        except OSError:
            return
        if registration and not identity:
            return
        if registration:
            doc["date_basis"] = "registration"
        if identity and len(stamp) == 16:
            if issued:
                self.headers[digest] = (identity, issued)
            self.samples[digest] = identity
        pages = text.split("\f")
        if digest in self.samples:
            for number, page in enumerate(pages, 1):
                if reader._form_stamps(page) != stamps:
                    continue
                if ((pdf._ORDER.search(page) and pdf._PATIENT.search(page)) or
                        (number > 1 and isinstance(text, pdf.BloodReport)
                         and any(r.page == number and r.section == "translated_rbd" for r in text.rows)
                         and pdf._translated_identity(pages[number - 2], page))):
                    self.page_materials[digest, number] = reader._result_specimen(page)
        if not material:
            return
        linked = identity and all(pdf._ORDER.search(page) and (
            pdf._PATIENT.search(page) or re.search(r"Фамилия И\.О\.: *[А-ЯЁа-яё-]+ +[А-ЯЁ]\. *[А-ЯЁ]\.", page))
            for page in pages)
        eligible = set()
        for number, page in enumerate(pages, 1):
            if (reader._result_specimen(page) == material and reader._form_stamps(page) == stamps
                    or linked and reader._result_specimen(pages[0]) == material
                    and (registration or reader._form_stamps(pages[0]) == stamps)):
                eligible.add(number)
                if digest in self.samples:
                    self.page_materials[digest, number] = material
        if not eligible or digest not in self.cited:
            return
        for (date, key), (reading, _, positions) in reconcile._native_readings(text, path, self.markers).items():
            if (date == stamp and reading.get("specimen") == material and positions
                    and set(positions) <= eligible and key not in getattr(text, "conflicting_markers", ())):
                self.evidence[digest, key, date] = (reading, positions)

    def _specimen_match(self, digest, key, date, incoming, section):
        """Complete an otherwise exact comparison without rewriting historical rows."""
        series = self.profile["markers"][key]
        saved, = [v for v in series["series"] if v["date"] == date]
        ref = saved.get("source_record") or {}
        cited = ref.get("source_sha256")
        if not (digest and isinstance(cited, str) and ref.get("path")):
            return False
        if not incoming.get("specimen"):
            # A dated blood section establishes blood only, never serum or plasma.
            title = (section or {}).get("title", "")
            proof = self.evidence.get((digest, key, date))
            return (proof is not None and proof[1] == ref.get("pages")
                    and all(proof[0].get(k) == incoming.get(k)
                            for k in ("value", "censored", "unit", "specimen", "sample_id", "method"))
                    and saved.get("specimen") == "blood" and not ref.get("material")
                    and digest == cited and (section or {}).get("date") == date
                    and title in ("Анализ крови клинический", "Биохимический анализ крови"))
        if digest != cited and (digest not in self.samples or self.samples[digest] != self.samples.get(cited)):
            return False
        proof = self.evidence.get((cited, key, date))
        if not proof or saved.get("specimen") or ref.get("material"):
            return False
        reading, pages = proof
        observed = reading.get("source_record") or {}
        if (ref.get("pages") != pages or (ref.get("assay") and ref["assay"] not in
                                         (observed.get("assay"), observed.get("analyte")))):
            return False
        if digest != cited:
            other = incoming.get("source_record") or {}
            positions = other.get("pages")
            if not positions or any(self.page_materials.get((digest, n)) != incoming["specimen"] for n in positions):
                return False
            if any(observed.get(k) != other.get(k) for k in ("assay", "analyte", "material")):
                return False
        return all(reading.get(k) == incoming.get(k)
                   for k in ("value", "unit", "censored", "method", "sample_id", "specimen"))

    def secondary(self, path, reason="secondary_summary"):
        doc = self.docs[str(path)]
        doc["sections"].append({"index": len(doc["sections"]), "reason": "", "date": None, "rows": [{
            "kind": "document", "state": "context", "reason": reason, "pages": [],
            "marker": None, "id": doc["path_id"] + "-summary-" + str(len(doc["sections"]))}]})

    def table(self, path, table):
        """Delimited exports have independent dates and no page coordinates."""
        unknown = table.get("unknown_positions", table["unrecognised"])
        excluded = {item.get("row") for item in [*unknown, *table.get("refused", ())]}
        positions = (n for n in range(2, table["rows"]+2) if n not in excluded)
        for point in table["points"]:
            self.section(path, {"text": "", "section": {"index": next(positions)}},
                         point["date"], {point["key"]: point})
        for row in unknown:
            self.section(path, {"text": "", "section": {"index": row.get("row")}},
                         row.get("date"), unknown=[row], reason="unknown_table_label")
        for refusal in table.get("refused", ()):
            self.section(path, {"text": "", "section": {"index": refusal.get("row")}},
                         reason=refusal["reason"])

    def _compare(self, kind, key, date, incoming):
        from .reconcile import _same_scale, same_draw
        series = self.profile.get(kind, {}).get(key, {})
        if not date or len(date) < 10:
            return "review", "date"
        points = [p for p in series.get("series", ()) if same_draw(p.get("date"), date)]
        if not points:
            return "absent", "no_draw"
        if len(points) != 1 or points[0]["date"] != date:
            return "review", "draw_precision"
        saved = points[0]
        if kind == "observations":
            return ("matched", "same_observation") if equivalent(saved, incoming) else ("conflict", "observation")
        spec = self.markers.get(key, {})
        printed = incoming.get("unit") or spec.get("unit")
        stored = series.get("unit")
        if (spec.get("unit_from_form") and not printed and not spec.get("unitless")) or not _same_scale(
                spec, lab_review.scale(key, stored), lab_review.scale(key, printed)):
            return "review", "unit"
        if any(incoming.get(k) != saved.get(k) for k in ("value", "censored")):
            return "conflict", "value_or_sign"
        for field in ("method", "sample_id", "specimen"):
            previous = saved.get(field)
            if field == "specimen":
                # Older imports retained the material in the saved cell but
                # did not always project it onto the numeric point.
                record = saved.get("source_record") or {}
                material = {"сыворотка": "serum", "плазма": "plasma",
                            "кровь цельная": "whole_blood"}.get(record.get("material"))
                if material and previous and previous != material:
                    return "review", field
                previous = previous or material
            if incoming.get(field) != previous:
                if field == "specimen" and (not incoming.get(field) or not previous):
                    return "value_only", "specimen_unspecified"
                return "review", field
        return "matched", "same_result"

    def _page(self, text, page, date, path, found):
        """Check candidate lines on gridless pages without importing a second parser's guesses."""
        from .reconcile import _page_readings
        pages = text.split("\f")
        if not page or page > len(pages) or not date or getattr(text, "problem", ""):
            return []
        body = pages[page-1]
        if "Показатель Результат" not in body:
            return []
        secondary = _page_readings(text, path, self.markers, page)
        available = {key: value for (stamp, key), (value, _) in secondary.items() if stamp == date}
        for key, reading in found.items():
            src = reading.get("source_record") or {}
            if page in src.get("pages", ()):
                if key in available and any(available[key].get(f) != reading.get(f)
                                            for f in ("value", "censored", "method")):
                    return []
                available[key] = reading
        checked = []
        body = body.split("Показатель Результат", 1)[1].split("Комментарий к пробе:")[0]
        for line in body.splitlines():
            if re.fullmatch(r"\d+(?:[.,]\d+)? *[-–] *\d+(?:[.,]\d+)?", line):
                continue
            if not re.match(r"^(?:\d+\. )?[A-ZА-ЯЁ0-9]", line) or not re.search(
                    r"(?:^| )\d+[,.]\d+|[<>≤≥] *\d| \d+ (?:[A-Za-zА-Яа-я]+/|мк|мМ|нг|пг|мг|нм|Ед|индекс|титр|%)", line):
                continue
            if re.match(r"^(?:Мужчины|Женщины|Дети|Девочки|Мальчики|Взрослые|Общая группа|Дата|Лицензия)\b", line):
                continue
            matches = []
            for key, reading in available.items():
                source = reading.get("source_record") or {}
                label = source.get("label") or ""
                names = core.marker_rules(self.markers.get(key, {}), "names")
                if not any(n and line.casefold().startswith(n.casefold()) for n in [label, *names]):
                    continue
                for m in re.finditer(r" (?P<op>[<>≤≥]=? *)?(?P<n>\d+(?:[,.]\d+)?)(?= |$)", line):
                    if (float(m["n"].replace(",", ".")) == reading["value"]
                            and (core.lab_comparator((m["op"] or "").strip()) or None) == reading.get("censored")):
                        matches.append(key)
                    break
            if len(matches) != 1 or matches[0] in checked:
                return []
            key = matches[0]
            state, _ = self._compare("markers", key, date, available[key])
            if state not in ("matched", "value_only"):
                return []
            checked.append(key)
        return checked if set(available) == set(checked) else []

    def section(self, path, document, date=None, found=None, observations=(), unknown=(), conflicts=(), units=(), reason=""):
        doc = self.docs[str(path)]
        text = document["text"]
        ordinal = len(doc["sections"])
        rows: list[dict] = []
        blocked = reason or document.get("problem") or ("" if date else "no_draw")
        section = {"index": (document.get("section") or {}).get("index", ordinal),
                   "date": date, "reason": blocked, "rows": rows}
        doc["sections"].append(section)
        if document.get("pages"):
            section["pages"] = document["pages"]
        linked: Counter = Counter()

        def event(kind, state, why, key=None, pages=(), fingerprint=""):
            identity = (doc["path_id"], doc.get("sha256"), ordinal, date, kind, key, pages, fingerprint, len(rows))
            entry = {"id": hashlib.sha256(repr(identity).encode()).hexdigest(), "kind": kind,
                     "marker": key, "pages": list(pages), "state": state, "reason": why}
            rows.append(entry)
            return entry

        if (blocked == "no_draw" and not document.get("problem") and not date and not any(
                (found, observations, unknown, conflicts, units))):
            route = outside_panel(text)
            if (document.get("section") and document["section"].get("index") == 0 and
                    re.fullmatch(r"ЭПИКРИЗ №\d+\n[а-яё .-]+\n\(Д\.Р\.: \d\d\.\d\d\.\d{4}\)\n[а-яё .-]+",
                                 text.strip(), re.I)):
                route = "document_header"
            if route:
                section["reason"] = ""
                event("document", "context", route)
                return []
            if re.search(r"(?m)^Эндотоксин \(сумма\) +\d+(?:[.,]\d+)? +\d+(?:[.,]\d+)? *наномоль/мл", text):
                event("hint", "review", "unverified_draw")["label"] = "Эндотоксин"
                return []
        words: dict = {}
        if not blocked and any(k.startswith("stool_") for k in (found or {})):
            from .ingest_labs import _parse_stool
            _parse_stool(text, {k: spec for k, spec in self.markers.items() if k.startswith("stool_")},
                         audit=True, evidence=words)
        for kind, values in (("markers", (found or {}).items()), ("observations", ((o["key"], o) for o in observations))):
            for key, reading in values:
                record = reading.get("source_record") or {}
                pages = record.get("pages") or ()
                label = record.get("label") or reading.get("label")
                state, why = ("review", blocked) if blocked else self._compare(kind, key, date, reading)
                entry = event(kind, state, why, key, pages)
                if not blocked and kind == "markers" and record.get("ordered_results"):
                    choices = record["ordered_results"]
                    entry.update(state="conflict", reason="multiple_results", label=label, ordered_results=choices,
                                 candidates=choices)
                    for choice in choices:
                        for page in choice["pages"]:
                            linked[page, label, choice["result"], choice["unit"]] += 1
                    continue
                if kind == "markers" and state == "value_only":
                    self.pending_specimens.append((entry, doc.get("sha256"), key, date, reading, document.get("section")))
                if kind == "markers" and not blocked:
                    if record.get("result"):
                        self.results[entry["id"]] = " ".join(str(record.get(name) or "")
                                                             for name in ("result", "unit", "reference")).strip()
                    elif key in words:
                        self.results[entry["id"]] = words[key][:160]
                        if not document.get("section") and len(words[key]) <= 160:
                            locations = [i for i, body in enumerate(text.split("\f"), 1)
                                         for line in body.splitlines() if line.strip() == words[key]]
                            if len(locations) == 1:
                                entry["pages"] = locations
                for page in pages:
                    linked[page, label, record.get("result"), record.get("unit")] += 1
                if date and not blocked:
                    signature = tuple(reading.get(k) for k in ("value", "censored", "unit", "specimen", "method",
                                                                "sample_id", "kind", "code", "low", "high"))
                    if reading.get("code") in ("printed_bound", "as_printed"):
                        signature += (reading.get("result_text"),)
                    self.groups.setdefault((kind, key, date), []).append((entry, signature))
        for key in sorted(conflicts):
            sources = getattr(text, "conflict_rows", {}).get(key, [])
            pages = sorted({page for src in sources for page in src["pages"]})
            conflict = event("markers", "conflict", "multiple_results", key, pages)
            if sources:
                # The disputed cells are accounted for by the conflict. They
                # are neither missing nor independently accepted readings.
                conflict["candidates"] = []
                for src in sources:
                    conflict["candidates"].append({k: src[k] for k in ("result", "unit", "pages", "reference")})
                    for page in src["pages"]:
                        linked[page, src["label"], src["result"], src["unit"]] += 1
        for key in sorted(set(units)):
            if key == "mchc" and not blocked and str(path) in self.scale_lines:
                scale_rows = lab_transcripts.discrepant_scale(text, self.scale_lines[str(path)])
                if self._transcribe(path, key, scale_rows, section):
                    continue
            event("markers", "review", "unit", key)
        # Enumerate physical cells independently of recognition and label deduplication.
        physical = set()
        bindings = {} if blocked else _links(text, found or {}, observations, date, path, self.markers)
        used = set()
        represented = set()
        for cell_index, row in enumerate([*getattr(text, "rows", ()), *getattr(text, "cells", ())], 1):
            if not row.label:
                if row.result:
                    event("cell", "review", "missing_label", pages=[row.page])["cell"] = cell_index
                continue
            if not row.result and row.label == "Показатель":
                continue
            physical.add((row.page, row.label[:120], row.unit[:32]))
            ident = (row.page, row.label, row.result, row.unit)
            if linked[ident]:
                linked[ident] -= 1
                represented.add(row)
            elif row in represented:
                event("cell", "context", "repeated_cell", pages=[row.page], fingerprint=ident)["cell"] = cell_index
            elif row in bindings and bindings[row] not in used:
                used.add(bindings[row])
                event("cell", "context", "identified_result", bindings[row], [row.page], ident)["cell"] = cell_index
            else:
                if not blocked:
                    old_key = {("Ширина распространения тромбоцитов по объему (PDW) %", ""): "pdw_percent",
                               ("Антитела к поверхностному антигену вируса гепатита В, anti-HBsAg",
                                "мМЕ/мл"): "hbs_ab_miu_ml"}.get((row.label, row.unit))
                    if old_key and re.fullmatch(r"\d+(?:[,.]\d+)?", row.result):
                        proof = {"value": float(row.result.replace(",", ".")), "unit": row.unit or "%"}
                        state, why = self._compare("markers", old_key, date, proof)
                        if state in ("matched", "value_only"):
                            event("cell", state, why, old_key, [row.page], ident)["cell"] = cell_index
                            continue
                cause = "unlinked_cell" if row.result else "empty_cell"
                if row.label == "Лактат" and not row.unit and row.result:
                    if (not blocked and not section.get("source_table")
                            and lab_transcripts.unitless_lactate(text) == row
                            and self._transcribe(path, "lactate", [lab_transcripts._row(
                                row.label, row.result, "", [row.page], reference=row.reference)], section)):
                        continue
                    cause = "missing_unit"
                entry = event("cell", "review", cause, pages=[row.page], fingerprint=ident)
                entry["cell"] = cell_index
                if cause == "missing_unit":
                    entry["label"] = row.label
        pending = []
        for hint_index, item in enumerate(unknown, 1):
            page = item.get("page")
            label = item["label"]
            why = _hint_reason(text, item, found or {}, observations)
            if why == "unresolved_layout" and not blocked:
                checked = self._page(text, page, date, path, found or {})
                if checked:
                    event("hint", "context", "checked_lines", pages=[page])["markers"] = checked
                    continue
            if item.get("page") and label == "Лактат" and not item.get("unit") and (page, label, "") in physical:
                continue
            if why in ("missing_unit", "unverified_draw"):
                state = "review"
            elif not why:
                pending.append(item)
                if (page, label, item.get("unit", "")) in physical:
                    continue
                state, why = "review", "unresolved_label"
            else:
                state = "page" if why == "unresolved_layout" else "context"
            entry = event("hint", state, why, pages=[page] if page else [], fingerprint=label)
            entry["hint"] = hint_index
            if why in ("missing_unit", "unverified_draw"):
                entry["label"] = label.split(" (")[0] if why == "unverified_draw" else label.split("/")[0]
        if (blocked == "no_draw" and rows and all(r["reason"] == "genetic_report" for r in rows)
                and outside_panel(text) == "genetic_report"):
            section["reason"] = ""
        if not rows and not blocked:
            section["reason"] = "no_candidates"
        return pending

    def finish(self):
        for group in self.groups.values():
            if len(group) < 2:
                continue
            if any(signature != group[0][1] for _, signature in group[1:]):
                for entry, _ in group:
                    entry.update(state="conflict", reason="competing_sources")
            else:
                for entry, _ in group[1:]:
                    entry["repeat_of"] = group[0][0]["id"]
        for entry, digest, key, date, reading, section in self.pending_specimens:
            if entry["state"] == "value_only" and self._specimen_match(digest, key, date, reading, section):
                reason = "specimen_from_cited_page" if reading.get("specimen") else "specimen_from_section"
                entry.update(state="matched", reason=reason)
        _rank_reports(self.docs.values(), self.headers)
        counts = Counter({k: 0 for k in (*STATES, "unassessed", "repeats")})
        for doc in self.docs.values():
            sections = doc["sections"]
            doc["counts"] = dict(Counter(r["state"] for s in sections for r in s["rows"]))
            if not sections or any(s["reason"] for s in sections):
                counts["unassessed"] += 1
            else:
                doc["status"] = "inventoried"
            for section in sections:
                for row in section["rows"]:
                    if row["state"] == "conflict" and row["id"] in self.results:
                        row["printed_row"] = self.results[row["id"]]
                    counts[row["state"]] += 1
                    counts["repeats"] += int("repeat_of" in row)
        unique_missing = sum(1 for group in self.groups.values() if all(
            entry["state"] == "absent" for entry, _ in group))
        counts["unique_absent"] = unique_missing
        return {"schema": 1, "basis": "before_write", "counts": dict(counts),
                "documents": list(self.docs.values())}
