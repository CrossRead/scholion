"""Synthetic source rows, designed to disagree on one dimension at a time."""
from __future__ import annotations

import hashlib
import os
from unittest import mock

from tests.test_ingest_reads_a_table import TableCase
from tests.test_lab_pdf_tables import DRAW, HEADER, report
from scholion import core, ingest_labs, lab_cells as cells, lab_review, reconcile


class TestCellEvidence(TableCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(os.environ["SCHOLION_CACHE_DIR"], str(self.root / "cache"))
        self.markers = core.lab_markers()["markers"]
        self.date = "2020-03-04T08:15"
        self.path = self.forms / "witness.pdf"
        self.path.write_bytes(b"synthetic")
        self.link = {"pages": [1], "path": self.path.name, "source_sha256": hashlib.sha256(b"synthetic").hexdigest()}

    def check(self, text, key, value, unit, **kwargs):
        link = {**self.link, **kwargs.pop("link", {})}
        point = {"source_record": link, "date": self.date, "value": value, **kwargs}
        with mock.patch.object(ingest_labs, "_read_pdf", return_value=text):
            evidence = reconcile.CitedForms(self.forms, self.markers)
            return evidence.check(key, point, unit)

    def test_rounding_is_exact_and_scale_specific(self):
        for name, key, raw, unit, saved, target in [
                ("Фолиевая кислота", "folate", "8,4", "нг/мл", 19.03, "nmol/L"),
                ("Паратгормон", "pth", "2,7", "пмоль/л", 25.46, "pg/mL"),
                ("Дигидротестостерон", "dht", "100", "пг/мл", .3444, "nmol/L")]:
            text = report((DRAW, [[HEADER, [name, raw, unit, "1 - 20"]]]))
            self.assertEqual(self.check(text, key, saved, target)["value"], saved)
            self.assertEqual(self.check(text, key, saved + .00001, target)["failure"], "result")
            self.assertEqual(self.check(text, key, saved, target, censored="<")["failure"], "result")
            self.assertEqual(self.check(text, key, saved, "kg")["failure"], "unit")
            self.assertEqual(self.check(text, key, saved, target, specimen="urine")["failure"], "method")

    def test_titer_and_renal_method(self):
        rows = [HEADER, ["Антитела к ретикулину IgG", "<1:40", "титр", "<1:40"],
                ["Клубочковая фильтрация, расчет по формуле CKD-EPI – креатинин",
                 "90", "мл/мин/1.73 кв.м.", ">60"]]
        text = report((DRAW, [rows]))
        out = self.check(text, "anti_reticulin_igg", 40, "{titer}", censored="<")
        self.assertEqual((out["cells"]["titer"], out["ref_high"]), ([1, 40], 40))
        self.assertEqual(self.check(text, "egfr_ckdepi", 90, "mL/min/{1.73_m2}", method="CKD-EPI cr-cys")["failure"], "method")
        rows[1][1] = "2:40"
        self.assertNotIn("anti_reticulin_igg", ingest_labs.parse_report(report((DRAW, [rows])), self.markers)[1])

    def test_scale_and_both_limits(self):
        text = report((DRAW, [[HEADER, ["Антитела к митохондриям (АМА-2М)", "8", "U/ml", "0 - 10"],
                                         ["Антитела к нуклеосомам", "7", "Ед/мл",
                                          "< 40 - не обнаружено; 40 - 45\nсомнительно; >45 - обнаружено"]]]))
        first = self.check(text, "ana_ama_m2", 8, "U/ml")
        second = self.check(text, "ana_nucleosomes", 7, "U/ml")
        self.assertEqual(cells.review("ana_ama_m2", {"ref_high": 10}, first)["bounds"], [0, 10])
        self.assertEqual(cells.review("ana_ama_m2", {"ref_low": 1}, first)["reason"], "reference")
        self.assertEqual(cells.review("ana_ama_m2", {"source_record": {"relation": "<"}}, first)["reason"], "reference")
        self.assertEqual(cells.review("ana_nucleosomes", {}, second)["grade"], "не обнаружено")
        self.assertEqual(cells.review("ana_nucleosomes", {"reference_grade": "сомнительно"}, second)["reason"], "reference")
        self.assertNotIn("grade", cells.review("ana_nucleosomes", {"ref_low": 40, "ref_high": 45}, second))
        row = {"date": self.date, "source_record": self.link, "value": 8, "ref_high": 10}
        for entry in (first, second, {"value": 8, "reference_withheld": True, "printed_comment": "повышено"}):
            token = lab_review.token("ana_ama_m2", "U/ml", row)
            result = cells.review("ana_ama_m2", row if entry is first else {}, entry)
            with mock.patch.object(core, "_read_json", return_value={"comparison_checks": {token: result}}):
                with mock.patch.object(lab_review, "token", return_value=token):
                    shown = lab_review.project("ana_ama_m2", {"unit": "U/ml", "series": [row]})
                    point = shown["series"][0]
                    self.assertTrue(point["verification"]["measurement"])
                    if entry is first:
                        self.assertEqual(point["ref_low"], 0)
                        from scholion.engine.corridor import point_corridor
                        with mock.patch.object(lab_review, "token", return_value="different"):
                            c = point_corridor("ana_ama_m2", shown, point)
                            self.assertEqual((c["ref_origin"], c["ref_low"], c["ref_high"]), ("form", 0, 10))
                            self.assertEqual(lab_review.reason("ana_ama_m2", shown, dict(point)), "refresh")
                    else:
                        self.assertTrue(shown["review_notes"])
                    self.assertNotIn("ref_low", row)

    def test_age_selects_only_one_row_on_the_draw_date(self):
        groups = "Мужчины (18-40 лет): 1 - 2\nМужчины (старше 40 лет): 2 - 3\nЖенщины: 3 - 4"
        for sex, born, expected in [("male", "1985-04-04", "1 - 2"), ("male", "1970-03-05", "2 - 3"),
                                    ("female", "1985-01-02", "3 - 4"), ("", "1985-01-02", None),
                                    ("male", "2014-01-01", None), ("male", None, None)]:
            with mock.patch.object(core, "metrics_json", return_value={"profile": {"sex": sex, "birth_date": born}}):
                self.assertEqual(cells.group_interval(groups, self.date), expected)
                self.assertIsNone(cells.group_interval(groups + "\nМужчины: 0 - 7\nЖенщины: 1 - 3", self.date))
                self.assertIsNone(cells.group_interval("Мужчины: см. комментарий", self.date))

    def test_bilingual_pair_and_identity(self):
        table = [["Липидограмма", "Результат", "Нормы", "Представление"],
                 ["Холестерин ЛПНП, ммоль/л / LDL cholesterol,\nmmol / l", "3,1", "1 - 4", ""]]
        body = "Холестерин ЛПНП, ммоль/л / LDL cholesterol,3,1 1 - 4\nmmol / l"
        original = cells.CellText(body)
        original.cells = list(cells.grids([table], 1))
        part = cells.section_text(original, body)
        self.assertFalse(cells.section_text(original, "another section").cells)
        result = {}
        cells.supplement(part, self.date, self.markers, result, set(), None, True)
        self.assertEqual(result["ldl"]["value"], 3.1)
        table[1][0] = table[1][0].replace("mmol / l", "mmol / dL")
        self.assertFalse(list(cells.grids([table], 1)))
        self.assertEqual(cells.refusal(body.replace("mmol / l", "mmol / dL"), "ldl", 1), "contradictory_unit")
        self.assertEqual(cells.refusal("Базофилы абс/ basophils abs. 0,1", "baso_abs", 1), "missing_unit")
        header = ["Ед.\nПоказатель Результат Норма\nизм.", None, None, None] * 2
        two = [header, ["Лейкоциты(WBC)", "109/л", "5", "3 - 8", "Ширина распределения RBC по объему", "%", "14", "11 - 15"]]
        rows = list(cells.grids([two], 1))
        self.assertEqual([(r.result, r.unit) for r in rows], [("5", "109/л"), ("14", "%")])

    def test_same_analyte_must_match_on_both_pages(self):
        body = "Органические кислоты в моче\nммоль/моль креатинина ммоль/моль креатинина\n"
        text = body + "1. Метилянтарная кислота 4,2 1 - 5\f" + body + "2. Метилянтарная кислота 4,2 1 - 5"
        for raw, conflict in [(text, False), (text.replace("кислота 4,2", "кислота 3,2", 1), True)]:
            out, duplicates = {}, set()
            cells.supplement(raw, self.date, self.markers, out, duplicates, "urine", True)
            self.assertEqual(bool(duplicates), conflict)
            if not conflict:
                self.assertEqual(out["oa_methylsuccinic"]["source_record"]["pages"], [1, 2])

    def test_local_unit_is_never_an_alias_of_the_other_scale(self):
        line = DRAW + "Ревматоидный фактор (РФ) 8 Ед/мл < 10"
        key = "rheumatoid_factor_u_ml"
        link = {"previous_key": "rheumatoid_factor", "unit": "Ед/мл"}
        self.assertEqual(self.check(line, key, 8, "Ед/мл", link=link)["value"], 8)
        self.assertNotIn("value", self.check(line, key, 8, "МЕ/мл", link=link))
        self.assertNotIn("value", self.check(line, key, 8, "Ед/мл", link={**link, "previous_key": "unknown"}))
        self.assertNotIn("value", self.check(line.replace("Ед/мл", "МЕ/мл"), key, 8, "Ед/мл", link=link))
        self.assertNotIn("value", self.check(line + "\nРевматоидный фактор (РФ) 9 Ед/мл < 10", key, 8, "Ед/мл", link=link))

    def test_wrapped_units_are_bound_to_the_column(self):
        def word(s, x, y):
            return {"text": s, "x0": x, "x1": x + 24, "top": y}
        page = mock.Mock()
        header = [word(label, i*50, 0) for i, label in enumerate(["Показатель", "Результат", "Ед.", "изм.", "Нормы"])]
        row = [word("Гомоцистеин", 0, 10), word("6,1", 50, 10), word("мкмоль/", 100, 10), word("<15", 200, 10)]
        page.extract_words.return_value = header + row + [word("л", 100, 20)]
        found, = cells.wrapped(page, 1, "")
        self.assertEqual((found.label, found.result, found.unit), ("Гомоцистеин", "6,1", "мкмоль/л"))
        for last in [word("л", 151, 20), word("л", 100, 50), word("мл", 100, 20)]:
            page.extract_words.return_value = header + row + [last]
            self.assertFalse(list(cells.wrapped(page, 1, "")))

    def test_import_binds_new_cells_to_the_file_and_two_sided_review(self):
        import json
        form = report((DRAW, [[HEADER, ["Ферритин", "35", "мкг/л", "10 - 60"]]]))
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=form):
            ingest_labs.ingest(str(self.forms), force=True)
        record = json.loads((self.profile / "labs.json").read_text(encoding="utf-8"))["markers"]["ferritin"]["series"][0]["source_record"]
        self.assertEqual((record["pages"], record["source_sha256"]), ([1], self.link["source_sha256"]))
        self.assertEqual(record["path"], str(self.path.resolve()))
        point = {"date": self.date, "value": 35, "source_record": {**record, "unit": "kg"}}
        result = cells.review("ferritin", point, {"value": 35, "ref_low": 10, "ref_high": 60})
        token = lab_review.token("ferritin", "ug/L", point)
        with mock.patch.object(lab_review, "token", return_value=token), \
                mock.patch.object(core, "lab_markers", return_value={"markers": self.markers}), \
                mock.patch.object(core, "_read_json", return_value={"comparison_checks": {token: result}}):
            shown = lab_review.project("ferritin", {"unit": "ug/L", "series": [point]})
        self.assertEqual(shown["series"][0]["verification"]["reason"], "unit")

    def test_age_blocks_and_signed_bound(self):
        reference = "Дети до 1 года\nдефицит: < 15\nот 3 года\nдефицит: < 10\nоптимальный уровень: 10 - 25"
        for birth, expected in (("1984-05-06", 2), ("2019-10-10", 0), (None, 0)):
            with mock.patch.object(core, "metrics_json", return_value={"profile": {"birth_date": birth}}):
                self.assertEqual(len(cells.reference_lines(reference, self.date)), expected)
        checked = {"value": 4, "ref_low": 4, "ref_high": 20, "cells": {"relation": "<="}}
        self.assertFalse(cells.review("ferritin", {"censored": "<="}, checked)["verification"]["assessment"])
        self.assertTrue(cells.review("ferritin", {"censored": "<"}, checked)["verification"]["assessment"])
        self.assertEqual(cells.review("cea", {}, {"value": 3, "cells": {"reference": "Некурящие 1-3"}})["reason"], "reference")
        point = {"reference_table": [{"relation": ">", "ref_low": 8}]}
        self.assertEqual(cells.review("a", point, {"value": 9, "reference_table": [{"relation": ">=", "ref_low": 8}]})["reason"], "reference")

    def test_grid_is_read_through_pdf_reader_without_changing_text(self):
        page = mock.Mock()
        page.extract_tables.return_value = [[HEADER, ["Паратгормон", "2,7", "пмоль/л", "1 - 4"]]]
        plain = "Дата взятия: 04.03.2020 08:15\nПоказатель Результат Ед. изм. Нормы\nПаратгормон 2,7 пмоль/л 1 - 4"
        from scholion import lab_pdf_tables
        text = lab_pdf_tables.read([page], [plain])
        self.assertEqual(str(text), plain)
        for audit in (True, False):
            result = ingest_labs.parse_report(text, self.markers, audit_rows=audit)[1]
            self.assertEqual(result["pth"]["value"], 25.46)
        self.assertTrue(cells.review("a", {}, {"value": 9, "legacy_scale": True})["reason"])
        self.assertFalse(cells.review("a", {"reference_grade": "low"},
                                      {"value": 9, "printed_comment": "low"})["verification"]["assessment"])

    def test_steroid_and_age_rows_are_in_the_same_columns(self):
        def word(s, x, y):
            return {"text": s, "x0": x, "x1": x + 24, "top": y}
        page = mock.Mock()
        header = [word(label, i*50, 0) for i, label in enumerate(["Показатель", "Результат", "Комментарий", "Норма", "Единицы"])]
        row = [word("17-OH-прегненолон", 0, 10), word("6,1", 50, 10), word("Женщины:", 140, 10),
               word("<9", 170, 10), word("нмоль/л", 200, 10)]
        page.extract_words.return_value = header + row + [word("Мужчины:", 140, 20), word("<8", 170, 20)]
        found, = cells.wrapped(page, 1, "ms")
        self.assertIn("Мужчины: <8", found.reference)
        self.assertEqual(found.assay, "ms")
        page.extract_words.return_value = header + row[:-1] + [word("мг/л", 200, 10)]
        self.assertFalse(list(cells.wrapped(page, 1, "ms")))

    def test_grid_continuation_keeps_identity_and_method(self):
        first = (DRAW + "Стероидный профиль", [[HEADER, ["Ферритин", "35", "мкг/л", "15 - 69"]]])
        second = ("Заявка №: 501\n", [[["Тестостерон", "13", "нмоль/л", "5 - 17"]]])
        text = report(first, second)
        self.assertEqual(self.check(text, "testosterone", 13, "nmol/L", link={"pages": [2]})["value"], 13)
        self.assertEqual(self.check(text, "testosterone", 13, "nmol/L")["failure"], "pages")
        for heading in ("Заявка №: 502\n", DRAW.replace("04.03.", "05.03."), DRAW.replace("04.03.", "41.03."),
                        DRAW.replace("501", "502"), ""):
            other = report(first, (heading, second[1]))
            self.assertTrue(other.problem)
        form = report((DRAW, [[HEADER, ["Эстрадиол", "39", "пмоль/л", "Мужчины: 15 - 43"]]]))
        with mock.patch.object(core, "metrics_json", return_value={"profile": {"sex": "male", "birth_year": 1980}}):
            result = ingest_labs.parse_report(form, self.markers, source="(Ответ ИХЛА)")[1]
            self.assertEqual(result["estradiol_immuno"]["ref_low"], 15)

    def test_multiple_hormone_bands_and_split_result(self):
        from scholion import lab_pdf_tables as pdf
        def word(s, x, y):
            return {"text": s, "x0": x, "x1": x + 24, "top": y}
        page = mock.Mock()
        page.extract_tables.return_value = []
        header = [word(label, i*50, 0) for i, label in enumerate(["Показатель", "Результат", "Комментарий", "Норма", "Единицы"])]
        row = [word("25-гидрокси-витамин", 0, 10), word("D3", 25, 10), word("16", 50, 10),
               word("оптимальная", 100, 10), word("Дети до 1 года", 140, 10), word("нг/мл", 200, 10)]
        page.extract_words.return_value = header + row + [word("концентрация", 100, 20), word("оптимальный уровень: 1-9", 140, 20),
            word("от 3 года", 140, 30), word("оптимальный уровень: 10 - 25", 140, 40)]
        text = pdf.read([page], [DRAW + "Показатель Результат Комментарий Норма Единицы\n25-гидрокси-витамин D3"])
        with mock.patch.object(core, "metrics_json", return_value={"profile": {"birth_year": 1985}}):
            point = ingest_labs.parse_report(text, self.markers)[1]["vitamin_d3_25oh"]
            self.assertEqual(point["source_record"]["comment"], "оптимальная концентрация")
            self.assertTrue(point["reference_withheld"])
            self.assertEqual(point["reference_grade"], "оптимальный уровень")
            self.assertEqual(cells.reference_lines("от 3 года\nдефицит: < 10", self.date), ["дефицит: < 10"])
        self.assertIsNone(pdf._point(cells.Row("X", "5", "kg", "", 1), {"unit": "nmol/L"}, self.date, {}))
        self.assertTrue(pdf.read([page], [""]).strip() == "")
        self.assertEqual(pdf._point(cells.Row("X", "5", "U", "", 1, comment="повышено"), {}, self.date, {})["printed_comment"], "повышено")

    def test_signed_reference_is_preserved_in_both_parsers(self):
        from scholion.engine.labs import _flag_value
        for sign, exact, bound, edge in [("<", "high", "<=", "norange"), ("<=", "ok", "<=", "ok"),
                                          (">", "low", ">=", "norange"), (">=", "ok", ">=", "ok")]:
            text = DRAW + f"Ферритин 20 мкг/л {sign}20"
            grid = report((DRAW, [[HEADER, ["Ферритин", "20", "мкг/л", sign+"20"]]]))
            for source in (text, grid):
                for audit in (True, False):
                    p = ingest_labs.parse_report(source, self.markers, audit_rows=audit)[1]["ferritin"]
                    self.assertEqual(p["source_record"]["relation"], sign)
                    p["ref_relation"] = sign
                    self.assertEqual(_flag_value(p, 20), exact)
                    self.assertEqual(_flag_value(p, 20, bound), edge)
        self.assertEqual(_flag_value({"ref_low": 20, "ref_relation": ">"}, 20, "<="), "low")
        self.assertEqual(_flag_value({"ref_high": 20, "ref_relation": "<"}, 20, ">="), "high")

    def test_wrapped_and_age_headings(self):
        for op in ("", "<=", "≥"):
            row = f"Витамин 25-ОН D\n{op}12,7 нг/мл\n(25-гидроксикальциферол), ВЭЖХ-МС/МС"
            self.assertEqual(cells.join_vitamin_d(row), f"Витамин 25-ОН D {op}12,7 нг/мл")
        with mock.patch.object(core, "metrics_json", return_value={"profile": {"birth_year": 1985}}):
            for heading in ("Дети до 1 года", "Возраст до 1 года"):
                block = f"Взрослые:\nдефицит: < 15\n{heading}\nдефицит: < 5"
                self.assertEqual(cells.reference_lines(block, self.date), ["дефицит: < 15"])

    def test_profile_and_source_unit_aliases(self):
        for unit, printed, expected in (("мкМЕ/мл", "мМЕ/л", None),
                                         ("мМЕ/л", "мкМЕ/мл", None),
                                         ("мкМЕ/мл", "МЕ/мл", "unit"),
                                         ("мкМЕ/мл", "kg", "unit")):
            point = {"date": self.date, "value": 2, "source_record": {**self.link, "unit": printed}}
            token = lab_review.token("tsh", unit, point)
            proof = cells.review("tsh", point, {"value": 2, "ref_low": 1, "ref_high": 3})
            with mock.patch.object(lab_review, "token", return_value=token), \
                    mock.patch.object(core, "lab_markers", return_value={"markers": self.markers}), \
                    mock.patch.object(core, "_read_json", return_value={"comparison_checks": {token: proof}}):
                result = lab_review.project("tsh", {"unit": unit, "series": [point]})["series"][0]
                self.assertEqual(result.get("comparison_issue"), expected)
                self.assertEqual(result["verification"]["assessment"], expected is None)
                self.assertNotIn("ref_low", point)
