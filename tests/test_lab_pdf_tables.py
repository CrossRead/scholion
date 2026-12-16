"""Synthetic blood reports only. No patient PDF or extracted measurements."""
from __future__ import annotations

import json
import os
from unittest import mock

from tests.test_ingest_reads_a_table import TableCase
from scholion import core, ingest_labs, lab_archive, lab_pdf_tables as tables

DRAW = "Заявка №: 501\nБиоматериал: Сыворотка крови\nДата взятия биоматериала: 04.03.2020 08:15\n"
HEADER = ["Показатель", "Результат", "Ед. изм.", "Нормы"]


def report(*pages, columns=None):
    texts = [s + "\nПоказатель Результат Ед. изм. Нормы" for s, _ in pages]
    extracted = []
    for i, (_, data) in enumerate(pages):
        pg = mock.Mock()
        pg.extract_tables.return_value = data
        pg.extract_words.return_value = []
        if columns:
            pg.extract_words.return_value = [
                {"text": token, "x0": 100, "x1": 120, "top": 30 + 10 * j}
                for j, token in enumerate(["Результат", *columns[i]])]
        extracted.append(pg)
    return tables.read(extracted, texts)


class TestBloodTables(TableCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(os.environ["SCHOLION_CACHE_DIR"], str(self.root / "cache"))
        self.markers = core.lab_markers()["markers"]
        (self.forms / "synthetic.pdf").write_bytes(b"synthetic extraction fixture")

    def parse(self, text):
        return ingest_labs.parse_report(text, self.markers)[1]

    def test_cells_not_neighbouring_numbers_or_completion_date(self):
        text = report((DRAW, [[["Показатель", "Ед. изм.", "Результат", "Референтные значения"],
                                ["Тироксинсвязывающий\nглобулин", "мкг/мл", "<2,71", "1 - 4"]],
                               [HEADER, ["Фибриноген", "241", "мг/дл", "190 - 450"]]]),
                      ("Заявка №: 501\nДата выполнения анализа 05.03.2020",
                       [[["Показатель", "Результат\nмкмоль/л", "Комментарий", "Нормы"],
                         ["51. Аланин (Ala)", "112", "7", "60 - 1 200"]]]))
        date, values = ingest_labs.parse_report(text, self.markers)
        self.assertEqual(date, "2020-03-04T08:15")
        self.assertEqual(set(values), {"tbg", "fibrinogen", "aa_alanine"})
        self.assertEqual(values["tbg"]["censored"], "<")
        self.assertEqual(values["tbg"]["source_record"]["unit"], "мкг/мл")
        self.assertEqual(values["aa_alanine"]["value"], 112)
        self.assertEqual(values["aa_alanine"]["ref_high"], 1200)
        self.assertEqual(values["aa_alanine"]["source_record"]["pages"], [2])
        self.assertAlmostEqual(values["fibrinogen"]["value"], 2.41)
        self.assertAlmostEqual(values["fibrinogen"]["ref_low"], 1.9)

    def test_method_and_multilevel_ranges(self):
        def panel(result):
            return [[HEADER, ["Кортизол", result, "нмоль/л", "Группа 1: 5 - 10\nГруппа 2: 15 - 20"]]]
        values = self.parse(report((DRAW+"иммунотест", panel("60")),
                                   (DRAW+"Стероидный профиль", panel("70"))))
        self.assertEqual(values["cortisol"]["value"], 70)
        self.assertEqual(values["cortisol_immuno"]["value"], 60)
        self.assertIsNone(values["cortisol"]["ref_high"])
        self.assertTrue(values["cortisol"]["reference_withheld"])
        self.assertFalse(self.parse(report((DRAW, panel("70")))))

    def test_thyroid_units_match_plain_form_and_anchors_stay_separate(self):
        for ratio, unit in (("Индекс Т3 / rТ3", "индекс"), ("Индекс Т3/rT3", "индекс значения")):
            rows = [[ratio, "7,3", unit, "4 - 9"], ["Т3 реверсивный", "0,41", "нмоль/л", "0,2 - 0,6"]]
            values = self.parse(report((DRAW, [[HEADER, *rows]])))
            plain = self.parse(DRAW + "\n".join(" ".join(row) for row in rows))
            for key in ("t3_rt3_index", "t3_reverse"):
                self.assertEqual(values[key]["specimen"], "serum")
                self.assertTrue(values[key]["form_id"])
                for field in ("value", "unit", "ref_low", "ref_high"):
                    self.assertEqual(values[key][field], plain[key][field])

    def test_bad_rows_are_reported_and_cannot_authorise_an_archive(self):
        for result, unit in [("", "ммоль/л"), ("8", "мг/дл"), ("8 9", "ммоль/л")]:
            text = report((DRAW, [[HEADER, ["Глюкоза", result, unit, "2 - 7"],
                                   ["Ферритин", "35", "мкг/л", "10 - 50"]]]))
            self.assertEqual(set(self.parse(text)), {"ferritin"})
            self.assertEqual(ingest_labs._unrecognised_labels(text)[0]["label"], "Глюкоза")
            self.assertFalse(lab_archive.split_forms(text)["ok"])

    def test_conflicting_duplicates_and_orphans(self):
        def panel(value):
            return [[HEADER, ["Глюкоза", value, "ммоль/л", "2 - 7"]]]
        for other in ("Заявка №: 502", DRAW.replace("08:15", "09:15"),
                      DRAW.replace("Сыворотка крови", "Моча"), DRAW):
            text = report((DRAW, panel("4")), (other, panel("5")))
            self.assertFalse(self.parse(text))
            self.assertFalse(lab_archive.split_forms(text)["ok"])

    def test_wrapped_index_and_interpretation_bands(self):
        heading = "Показатель Результат Ед. изм. Нормы\n"
        section = ("Индекс инсулинорезистентности 2,10 Ед 0,4 - 2,7\n"
                   "НОМА-IR\nМетод выполнения: Расчетный")
        text = report((DRAW + heading + section, []))
        self.assertIsInstance(text, tables.BloodReport)
        self.assertEqual(self.parse(text)["homa_ir"]["value"], 2.1)
        for incomplete in (section.replace("Расчетный", "Иной"), section.replace("2,10", "")):
            self.assertNotIn("homa_ir", self.parse(report((DRAW + heading + incomplete, []))))
        grid = report((DRAW, [[HEADER, ["Индекс инсулинорезистентности\nНОМА-IR", "2,1", "Ед", "до 2,7"],
                                ["Хеликобактер пилори, антитела IgG", "0,3", "коэф. позитивности",
                                 "<0,8 отрицательно, 0,8-1 сомнительно"]]]))
        values = self.parse(grid)
        self.assertEqual(values["homa_ir"]["ref_high"], 2.7)
        self.assertEqual(values["hpylori_igg_index"]["reference_grade"], "отрицательно")
        self.assertEqual(len(values["hpylori_igg_index"]["reference_table"]), 2)
        fatty = report((DRAW + "Индексы жирных кислот\nИндекс ПНЖК : НЖК * 1,4\n"
                       "Низкий :: Менее 1,0\nСредний :: 1,0 - 1,8\nВысокий :: более 1,8\n",
                       []), columns=[["1,4"]])
        row = self.parse(fatty)["pufa_sfa_index"]
        self.assertEqual(row["reference_grade"], "Средний")
        self.assertEqual(len(row["reference_table"]), 3)
        self.assertTrue(row["reference_withheld"])
        self.assertIsNone(row["ref_high"])

    def test_fatty_acid_scale_straddles_only_its_own_index(self):
        text = report((DRAW + """Индексы жирных кислот
Индекс АК : ЭПК * 6,5 1 - 22
:: Менее 0,7 - недостаток ПНЖК,
индекс
Индекс ПНЖК : НЖК * 1,1 оптимальное содержание :: 0,7 - 1,2 - оптимальное соотношение,
значения
:: более 1,3 - избыток ПНЖК
Индекс омега-6 : омега-3 * 1,1 0,8 - 1,5""", []), columns=[["6,5", "1,1", "1,1"]])
        values = self.parse(text)
        row = values["pufa_sfa_index"]
        self.assertIn("Менее 0,7", row["source_record"]["reference"])
        self.assertIn("более 1,3", row["source_record"]["reference"])
        self.assertEqual(len(row["reference_table"]), 3)
        self.assertEqual(row["reference_grade"], "оптимальное соотношение")
        self.assertTrue(row["reference_withheld"])
        self.assertIsNone(row["ref_low"])
        self.assertEqual(values["ak_epk_index"]["ref_high"], 22)
        self.assertEqual(values["omega6_omega3_ratio"]["ref_low"], 0.8)

    def test_english_collection_date_alone_cannot_authorise_a_continuation(self):
        page = [[HEADER, ["Триглицериды", "1,2", "ммоль/л", "до 1,7"]]]
        text = report((DRAW, page), ("Date of collection: 04.03.2020 08:15", page))
        self.assertEqual(text.problem, "conflicting_continuation")
        self.assertFalse(self.parse(text))
        self.assertFalse(lab_archive.split_forms(text)["ok"])

    def test_non_grid_sections(self):
        text = report((DRAW + """Эссенциальные микро- и макроэлементы
Железо (Fe) 651 400 - 1 400 мкг/л Кальций (Ca) 81 60 - 100 мг/л""", []),
                      (DRAW + """Индексы жирных кислот
Индекс омега-3 (ЭПК+ДГК : 2% - 4%
8,2 %
ЖК) * пример
Индекс АК : ЭПК * 6,5 1 - 22""", []),
                      (DRAW + """Вязкость цельной крови (скорость сдвига 5) 7,7 6 - 9 мПа.С
Предел текучести 8,8 повышено 2 - 7 мПа
Результат""", []), columns=[["651", "81"], ["8,2", "6,5"], ["7,7", "8,8"]])
        values = self.parse(text)
        self.assertEqual({k: p["value"] for k, p in values.items()},
                         {"iron_serum_mass": 651, "calcium_serum_mass": 81, "omega3_index": 8.2,
                          "ak_epk_index": 6.5, "viscosity_shear_5": 7.7, "yield_stress": 8.8})

    def test_blank_unruled_column_cannot_borrow_a_reference(self):
        text = report((DRAW + "Индексы жирных кислот\nИндекс АК : ЭПК * 6,5 1 - 22", []),
                      columns=[[]])
        self.assertFalse(self.parse(text))
        self.assertFalse(lab_archive.split_forms(text)["ok"])

    def test_repeated_result_keeps_pages_and_withholds_disagreeing_ranges(self):
        text = report(*[(DRAW, [[HEADER, ["Ферритин", "35", "мкг/л", interval]]])
                        for interval in ["10 - 50", "30 - 90"]])
        point = self.parse(text)["ferritin"]
        self.assertEqual(point["source_record"]["pages"], [1, 2])
        self.assertTrue(point["reference_withheld"])
        self.assertIsNone(point["ref_low"])

    def test_catalogue_round_trip_and_idempotence(self):
        rules = core._read_knowledge_raw("lab_blood_tables.json")["markers"]
        groups = {"": [], "иммунотест": [], "Стероидный профиль": []}
        for key, entries in rules.items():
            group = ("иммунотест" if key.endswith("_immuno") else
                     "Стероидный профиль" if key in tables._ASSAYS else "")
            for name, unit in entries["aliases"]:
                # Every alias of one assay represents the same quantity.
                result = ("33" if unit == "г/дл" else "330") if key == "mchc" else "4,2"
                groups[group].append([name, result, unit, ""])
        text = report(*[(DRAW + title, [[HEADER, *rows]]) for title, rows in groups.items()])
        self.assertEqual(set(self.parse(text)), set(rules))
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=text):
            preview = lab_archive.run(str(self.forms))
            self.assertEqual(preview["status"], "preview")
            dest = self.profile / "labs.json"
            self.assertFalse(dest.exists())
            for _ in range(2):
                result = ingest_labs.ingest(str(self.forms), force=True)
                self.assertEqual(result["not_ingested"], [])
                self.assertFalse(result["unrecognised_rows"])
                data = json.loads(dest.read_text(encoding="utf-8"))["markers"]
                self.assertEqual(set(data), set(rules))
                self.assertTrue(all(len(item["series"]) == 1 for item in data.values()))
            self.assertEqual(data["rbc"]["series"][0]["source_record"]["unit"], "10^12/л")
