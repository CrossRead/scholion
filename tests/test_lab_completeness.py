"""Source-first checks, synthetic documents only."""
from pathlib import Path
from unittest.mock import patch, Mock

from tests.test_ingest_reads_a_table import TableCase
from tests.test_lab_pdf_tables import report, HEADER, DRAW
from scholion import core, lab_completeness, lab_cells, lab_columns, lab_observations
from scholion import ingest_labs, reconcile


class TestCompleteness(TableCase):
    def test_conflicting_reports_have_review_order_not_an_automatic_correction(self):
        from scholion.lab_pdf_tables import PageText
        stamp = "2021-01-02T08:30"
        raw = ("Заявка №: 987\nФ.И.О.: Тестов Иван Петрович\nДата рождения: 01.02.1990\n"
               "Дата взятия биоматериала: 02.01.2021 08:30\nДата выдачи анализа: 03.01.2021 г.")
        paths = [Path("first.pdf"), Path("second.pdf")]
        def replay(second, creation):
            with patch.object(core, "labs", return_value={}):
                scan = lab_completeness.Inventory(paths, {"m": {"unit": "g/L"}})
            for i, path in enumerate(paths):
                text = PageText(second if i else raw)
                setattr(text, "created_at", creation if i else "D:20210103091213+03'00'")
                scan.source(path, str(i) * 64)
                with patch.object(ingest_labs, "_content_hash", return_value=str(i) * 64):
                    scan.inspect(path, text)
                scan.section(path, {"text": text}, stamp, {"m": {"value": i}})
            out = scan.finish()
            self.assertEqual(out["counts"]["conflict"], 2)
            self.assertNotIn("Тестов", str(out))
            return [d["sections"][0]["rows"][0].get("report_order") for d in out["documents"]]
        later = "D:20210103091214+03'00'"
        first, second = replay(raw, later)
        self.assertFalse(first["preferred"])
        self.assertTrue(second["preferred"])
        self.assertEqual(second["basis"], "created")
        self.assertEqual(replay(raw.replace("03.01.", "04.01."), "")[1]["basis"], "issued")
        for text, ts in [(raw, ""), (raw, later.replace("14+", "13+")), (raw.replace("987", "777"), later),
                         (raw.replace("Иван", "Яков"), later), (raw.replace("08:30", "08:31"), later),
                         (raw.replace("1990", "1991"), later), (raw, later.replace("03'", "02'"))]:
            self.assertEqual(replay(text, ts), [None, None])

    def test_missing_specimen_requires_verified_bytes_and_page_with_same_material(self):
        path = Path("test.pdf")
        text = "Дата взятия биоматериала: 02.01.2021 08:30\nБиоматериал: Сыворотка\n"
        stamp = "2021-01-02T08:30"
        incoming = {"value": 4, "specimen": "serum", "unit": "g/L"}
        def replay(body=text, digest="a", positions=(1,), **changed):
            saved = {"value": 4, "date": stamp, "source_record": {
                "path": str(path), "pages": [1], "source_sha256": "a" * 64}}
            with patch.object(core, "labs", return_value={"markers": {"m": {"unit": "g/L", "series": [saved]}}}):
                scan = lab_completeness.Inventory([path], {"m": {"unit": "g/L"}})
            scan.source(path, "a" * 64)
            with patch.object(ingest_labs, "_content_hash", return_value=digest * 64), patch.object(
                    reconcile, "_native_readings", return_value={
                        (stamp, "m"): ({**incoming, **changed}, "", list(positions))}):
                scan.inspect(path, body)
            scan.section(path, {"text": body}, stamp, {"m": incoming})
            self.assertNotIn("specimen", saved)
            return scan.finish()["counts"]["matched"]
        self.assertEqual(replay(), 1)
        self.assertEqual(replay(digest="b"), 0)
        self.assertEqual(replay(positions=(2,)), 0)
        self.assertEqual(replay(value=5), 0)
        self.assertEqual(replay(censored="<"), 0)
        self.assertEqual(replay(specimen="urine"), 0)
        self.assertEqual(replay(body=text + "Биоматериал: Моча\n"), 0)
        self.assertEqual(replay(body=text + text.replace("08:30", "09:30")), 0)

    def test_repeat_form_specimen_needs_matching_order_patient_method_and_page(self):
        stamp = "2021-01-02T08:30"
        raw = ("Заявка №: 987\nФ.И.О.: Тестов Иван Петрович\nДата рождения: 01.02.1990\n"
               "Дата взятия биоматериала: 02.01.2021 08:30\nБиоматериал: Кровь цельная с ЭДТА\n")
        original, copy = Path("original.pdf"), Path("copy.pdf")
        saved = {"value": 4, "date": stamp, "source_record": {
            "path": str(original), "pages": [1], "source_sha256": "a" * 64}}
        source = {"value": 4, "unit": "g/L", "specimen": "whole_blood",
                  "source_record": {"pages": [1], "assay": "m"}}
        def replay(body=raw, assay="m", page=1):
            with patch.object(core, "labs", return_value={"markers": {"m": {"unit": "g/L", "series": [saved]}}}):
                scan = lab_completeness.Inventory([copy, original], {"m": {"unit": "g/L"}})
            for path, digest, text in [(copy, "b", body), (original, "a", raw)]:
                scan.source(path, digest * 64)
                with patch.object(ingest_labs, "_content_hash", return_value=digest * 64), patch.object(
                        reconcile, "_native_readings", return_value={(stamp, "m"): (source, "", [1])}):
                    scan.inspect(path, text)
                if path == copy:
                    point = dict(source, source_record={"pages": [page], "assay": assay})
                    scan.section(path, {"text": text}, stamp, {"m": point})
            return scan.finish()["counts"]["matched"]
        self.assertEqual(replay(), 1)
        self.assertEqual(replay(raw.replace("987", "988")), 0)
        self.assertEqual(replay(raw.replace("Иван", "Яков")), 0)
        self.assertEqual(replay(raw.replace("08:30", "08:40")), 0)
        self.assertEqual(replay(raw.replace("Кровь цельная с ЭДТА", "Плазма")), 0)
        self.assertEqual(replay(assay="other"), 0)
        self.assertEqual(replay(page=2), 0)

    def test_d3_assay_only_from_its_own_subheading(self):
        markers = core.lab_markers()["markers"]
        label = "25-гидрокси-витамин D3"
        for gap, expected in [("", "ms"), ("Другой раздел\n", None)]:
            text = DRAW + "Микронутриенты (метод ЖХ-МС/МС)\n" + gap + label + " 20 нг/мл"
            form = report((text, [[HEADER, [label, "20", "нг/мл", ""]]]))
            _, values = ingest_labs.parse_report(form, markers)
            self.assertEqual(values["vitamin_d3_25oh"]["source_record"].get("assay"), expected)

    def test_preferred_document_does_not_make_an_older_profile_number_actionable(self):
        from scholion import lab_review
        stamp = "2021-01-02T08:30"
        point = {"date": stamp, "value": 4, "source_record": {"source_sha256": "a" * 64}}
        rows = {"m": {"unit": "g/L", "series": [point]}}
        docs = []
        for preferred, digest, text in [(False, "a", "4 g/L"), (True, "b", "7 g/L")]:
            row = {"marker": "m", "reason": "competing_sources", "printed_row": text,
                   "report_order": {"preferred": preferred, "basis": "issued", "created": "",
                                    "issued": "2021-01-04" if preferred else "2021-01-03"}}
            docs.append({"sha256": digest * 64, "sections": [{"date": stamp, "rows": [row]}]})
        versions = lab_completeness.ranked_conflicts({"documents": docs})
        validator = Mock()
        validator.check.return_value = {"value": 4, "ref_low": 2, "ref_high": 5}
        check, = lab_review.index(validator, rows, versions).values()
        self.assertEqual(check["reason"], "conflict")
        proof = check["verification"]
        self.assertTrue(proof["measurement"])
        self.assertFalse(proof["assessment"])
        self.assertEqual(proof["reports"][0]["printed"], "7 g/L")
        note = lab_cells.explain(proof)
        self.assertLess(note.index("7 g/L"), note.index("4 g/L"))
        self.assertEqual(point["value"], 4)
        point["source_record"]["source_sha256"] = "c" * 64
        check, = lab_review.index(validator, rows, versions).values()
        self.assertNotEqual(check["reason"], "conflict")

    def test_archive_context_requires_an_identifiable_non_lab_document(self):
        for sample in ("ЭКГ\nЗаключение", "Протокол приема\nДиагноз", "Генотип\nГенотип\nГенотип"):
            self.assertTrue(lab_completeness.outside_panel(sample))
            for row in ("Ферритин 7", "Глюкоза 5,0 ммоль/л", "Показатель Результат"):
                self.assertFalse(lab_completeness.outside_panel(sample + "\n" + row))
        self.assertFalse(lab_completeness.outside_panel("Заключение"))
        scan = lab_completeness.Inventory(["plain", "mixed"], {})
        scan.section("plain", {"text": "ЭКГ\nЗаключение"}, reason="no_draw")
        scan.section("mixed", {"text": "ЭКГ\nЗаключение\nТТГ 4"}, reason="no_draw")
        self.assertEqual(scan.finish()["counts"]["unassessed"], 1)

    def test_saved_material_must_belong_to_the_saved_result(self):
        scan = lab_completeness.Inventory(["demo"], {"m": {"unit": "mg/L"}})
        stamp = "2024-01-02"
        pt = {"date": stamp, "value": 4, "source_record": {"material": "плазма"}}
        scan.profile = {"markers": {"m": {"unit": "mg/L", "series": [pt]}}}
        incoming = {"value": 4, "specimen": "plasma"}
        self.assertEqual(scan._compare("markers", "m", stamp, incoming)[0], "matched")
        pt["specimen"] = "serum"
        self.assertEqual(scan._compare("markers", "m", stamp, incoming)[0], "review")
        del pt["specimen"], pt["source_record"]
        self.assertEqual(scan._compare("markers", "m", stamp, incoming)[0], "value_only")

    def test_approval_and_issue_dates_cannot_be_sample_dates(self):
        for heading in ("Дата выдачи анализа", "Дата выполнения анализа",
                        "Метод сертифицирован. Разрешение ФС 2012/012 от"):
            text = f"Описание\n{heading} 05.01.2012\nФерритин 9 мкг/л"
            for part in ingest_labs.lab_documents(text):
                self.assertFalse(part.get("date_hint"))
        scan = lab_completeness.Inventory(["demo"], {})
        scan.section("demo", {"text": "Эндотоксин (сумма) 0,1 0,4наномоль/мл"}, reason="no_draw")
        out = scan.finish()
        self.assertEqual((out["counts"]["review"], out["counts"]["unassessed"]), (1, 1))

    def test_conflicting_cells_are_accounted_for_once(self):
        rows = [HEADER, ["Креатинин", "85", "мкмоль/л", "52 - 98"],
                ["Креатинин", "88", "мкмоль/л", "49 - 90"]]
        text = report((DRAW, [[*rows]]))
        stamp, values = ingest_labs.parse_report(text, core.lab_markers()["markers"])
        self.assertEqual(values["creatinine"]["value"], 85)
        self.assertTrue(values["creatinine"]["reference_withheld"])
        scan = lab_completeness.Inventory(["demo"], {})
        scan.section("demo", {"text": text}, stamp, values, conflicts=text.conflicting_markers)
        out = scan.finish()
        self.assertEqual((out["counts"]["conflict"], out["counts"]["review"]), (1, 0))
        row, = out["documents"][0]["sections"][0]["rows"]
        self.assertEqual([x["result"] for x in row["candidates"]], ["85", "88"])

    def test_blood_differential_does_not_absorb_the_microscope_table(self):
        draw = ("Заявка №: 987\nФ.И.О.: Тестов Иван Петрович\nОБЩИЙ АНАЛИЗ КРОВИ\n"
                "Биоматериал: Кровь с ЭДТА\nВзятие биоматериала: 04.03.2020 08:15\n"
                "Базофилы (BASO) 0,5 % 0,1 - 1,4\nМикроскопическое исследование\n"
                "Миелоциты 0,00 % 0 - 0,01\nСтр. 1\fЗаявка №: 987\nФамилия И.О.: Тестов И. П.\n"
                "Эозинофилы 3 % 1 - 6\nБазофилы 1 % 0,1 - 1,4\nМоноциты 5 % 1 - 9\nЛимфоциты 33 % 18 - 45")
        markers = core.lab_markers()["markers"]
        for audit in (False, True):
            conflicts = set()
            stamp, values = ingest_labs.parse_report(draw, markers, audit_rows=audit, conflicts=conflicts)
            self.assertEqual(stamp, "2020-03-04T08:15")
            self.assertFalse(conflicts)
            self.assertEqual(values["baso_pct"]["value"], .5)
            self.assertEqual(values["baso_mic"]["value"], 1)
            self.assertEqual(values["baso_mic"]["source_record"]["pages"], [2])
            self.assertEqual(values["baso_mic"]["source_record"]["assay"], "microscopy")
            for invalid in ("987\nФамилия", "Тестов И.", "Микроскопическое исследование",
                            "Базофилы 1 %", "Моноциты 5 %"):
                changed = draw.replace(invalid, "other")
                self.assertNotIn("baso_mic", ingest_labs.parse_report(changed, markers, audit_rows=audit)[1])

    def test_collection_and_result_on_english_pcr_form(self):
        heading = "Test RNA of SARS- CoV-2 (COVID-19) Real-Time PCR\n"
        raw = ("Biomaterial registration: 14.05.2024\nSampling: 13.05.2024 17:20\n"
               "Analysis execution date: 14.05.2024 09:00\n" + heading)
        text = raw + "RNA SARS-CoV-2 (COVID-19) Negative\nRNA SARS-CoV-2 (COVID-19): reagent\n"
        self.assertEqual(ingest_labs.parse_report(text, {})[0], "2024-05-13T17:20")
        footer = "Address: Example 10 Apt\nPassport: series: 0000 issued\nPASPORTNYM STOLOM NOMER 1 OVD\n"
        self.assertFalse(ingest_labs._unrecognised_labels(text + footer))
        obs, = lab_observations.parse_observations(text)
        self.assertEqual((obs["key"], obs["code"]), ("pcr_sars_cov_2", "not_detected"))
        self.assertFalse(lab_observations.parse_observations(text.replace(heading, "PCR controls\n")))
        self.assertFalse(lab_observations.parse_observations(raw + "RNA SARS-CoV-2: Negative control"))
        self.assertEqual(len(lab_observations.parse_observations(text + "RNA SARS-CoV-2 Positive")), 2)
        self.assertIsNone(ingest_labs.parse_report(text + "Sampling: 14.05.2024 08:00\n", {})[0])

    def test_prolactin_equivalent_scale_is_scoped(self):
        markers = core.lab_markers()["markers"]
        for audit in (True, False):
            for unit in ("мкМЕ/мл", "МЕ/мл", "мМЕ/мл", "нг/мл"):
                text = "Дата взятия: 01.02.2024\nПролактин 105 " + unit + " 75 - 220"
                _, results = ingest_labs.parse_report(text, markers, audit_rows=audit)
                if unit == "мкМЕ/мл":
                    pt = results["prolactin"]
                    self.assertEqual((pt["value"], pt["ref_low"], pt["ref_high"]), (105, 75, 220))
                else:
                    self.assertNotIn("prolactin", results, unit)

    def test_partial_section_and_different_samples_cannot_pass_as_complete(self):
        scan = lab_completeness.Inventory(["panel"], {"probe": {"unit": "g/L"}})
        for sample in ("a", "b"):
            scan.section("panel", {"text": ""}, "2024-06-01", {"probe": {"sample_id": sample, "value": 2}})
        scan.section("panel", {"text": ""}, reason="ambiguous_date")
        out = scan.finish()
        self.assertEqual(out["counts"]["unassessed"], 1)
        self.assertEqual(out["counts"]["conflict"], 2)
        self.assertEqual(out["counts"]["repeats"], 0)
        self.assertTrue(lab_completeness.unresolved({"completeness": out}))

    def test_inventory_is_not_a_claim_of_full_import(self):
        files = [Path("one/a.pdf"), Path("two/a.pdf"), Path("empty.pdf")]
        profile = {"markers": {"m": {"unit": "mg/L", "series": [
            {"date": "2022-01-03", "value": 4, "censored": "<"}]}}}
        with patch.object(core, "labs", return_value=profile):
            scan = lab_completeness.Inventory(files, {"m": {"unit": "mg/L"}})
        for f in files[:2]:
            scan.source(f, "same")
            scan.section(f, {"text": ""}, "2022-01-03", {"m": {"value": 4, "censored": "<"}},
                         unknown=[{"label": "Показатель", "page": 2}])
        out = scan.finish()
        self.assertEqual(len({d["path_id"] for d in out["documents"]}), 3)
        self.assertEqual([out["counts"][k] for k in ("matched", "page", "unassessed", "repeats")], [2, 2, 1, 1])
        self.assertEqual(out["counts"], scan.finish()["counts"])
        self.assertIn("2", lab_completeness.summary({"completeness": out}))

    def test_strict_identity(self):
        for date, extra, state in [
            ("2021-01-02", {"censored": "≤"}, "conflict"), ("2021-01-02", {"value": 5.00001}, "conflict"),
            ("2021-01", {}, "review"), ("2021-01-02", {"unit": "mg/L"}, "review"),
            ("2021-01-02", {"method": "other"}, "review"), ("2021-01-03", {}, "absent")]:
            with patch.object(core, "labs", return_value={"markers": {"m": {"unit": "g/L", "series": [
                    {"date": "2021-01-02", "value": 5}]}}}):
                scan = lab_completeness.Inventory(["a"], {"m": {"unit": "g/L"}})
            scan.section("a", {"text": ""}, date, {"m": {"value": 5, **extra}})
            self.assertEqual(scan.finish()["counts"][state], 1)

    def test_conflicts_never_collapse_into_repeats(self):
        scan = lab_completeness.Inventory(["a", "b"], {"test": {"unit": "g/L"}})
        for f, v in zip("ab", [1, 2]):
            scan.section(f, {"text": ""}, "2020-03-01", {"test": {"value": v}})
        self.assertEqual(scan.finish()["counts"]["conflict"], 2)

    def test_unknown_physical_cells_survive_even_if_labels_repeat(self):
        raw = lab_cells.CellText("panel")
        raw.cells = [lab_cells.Row("Unknown", n, "%", "", 1) for n in ("4", "5")]
        scan = lab_completeness.Inventory(["a"], {})
        scan.section("a", {"text": raw}, "2020-03-01")
        self.assertEqual(scan.finish()["counts"]["review"], 2)

    def test_no_guess_from_flattened_unit(self):
        row = lab_cells.Row("Эритроциты(RBC)", "4,3", "1012/л", "", 1, specimen="кровь цельная")
        for raised in (False, True):
            pg = Mock()
            grid = pg.find_tables.return_value = [Mock()]
            grid[0].extract.return_value = [[row.label, row.unit, row.result, "", "", "", "", ""]]
            grid[0].rows = [Mock(cells=[None, (1, 2, 3, 4)])]
            pg.within_bbox.return_value.chars = [
                dict(text=c, size=6 if raised and i in (2, 3) else 9, bottom=8 if i in (2, 3) else 10, x0=i)
                for i, c in enumerate(row.unit)]
            result = lab_columns.count_units(pg, [row])[0]
            self.assertEqual(lab_columns.marker(result), "rbc" if raised else None)

    def test_amino_columns_exclude_number_and_reference(self):
        pg = Mock()
        def word(text, x, y, width=20):
            return dict(text=text, x0=x, x1=x+width, top=y)
        pg.extract_words.return_value = [word(t, i*100, 1, 50) for i, t in enumerate(
            "Показатель Результат Комментарий Норма Единицы".split())] + [
            word("3.", 1, 20), word("Гомоцистин (Hcy)", 26, 20), word("<", 101, 20),
            word("0,8", 118, 20), word("7", 310, 20), word("мкмоль/л", 420, 20)]
        panel = lab_columns._PANEL + " мкмоль/л"
        rows = lab_columns.amino_rows(pg, 2, "плазма", panel)
        self.assertEqual((rows[0].result, rows[0].reference), ("< 0,8", "7"))
        self.assertFalse(lab_columns.amino_rows(pg, 2, "urine", panel))
        del pg.extract_words.return_value[7:9]
        self.assertEqual(lab_columns.amino_rows(pg, 2, "плазма", panel)[0].result, "")

    def test_qualitative_requires_the_result_column(self):
        for value in ("", "не обнаружено"):
            t = report((DRAW, [[HEADER, ["Сифилис, RPR", value, "", "не обнаружено"]]]))
            items = lab_observations.parse_observations(t)
            self.assertEqual(len(items), int(bool(value)))
            if items:
                self.assertEqual(items[0]["code"], "not_detected")
                self.assertNotIn("value", items[0])

    def test_mass_not_converted_to_moles_and_cited_on_replay(self):
        text = DRAW + "Synthetic panel\n" * 12 + "Липопротеин (а) 7,5 мг/дл < 22"
        path = self.forms / "input.pdf"
        path.write_bytes(b"synthetic")
        with patch.object(ingest_labs, "_read_pdf", return_value=text):
            out = reconcile.reconcile(str(self.forms))
        self.assertEqual([r["marker"] for r in out["missing"]], ["lpa_mass"])
        self.assertEqual(out["completeness"]["counts"]["absent"], 1)

    def test_delimited_notices_retain_each_occurrence(self):
        csv = ("Date,Test,Result,Units\n2020-03-04,Ferritin,30,ng/mL\n"
               "2020-03-04,UnknownXYZ,3,g/L\n2020-03-04,UnknownXYZ,6,g/L\n2020-03-05,Incomplete\n")
        table = ingest_labs.parse_table(csv, core.lab_markers()["markers"])
        scan = lab_completeness.Inventory(["demo.csv"], core.lab_markers()["markers"])
        scan.table("demo.csv", table)
        out = scan.finish()
        self.assertEqual(len(table["unrecognised"]), 1)
        self.assertEqual(out["counts"]["review"], 2)
        self.assertEqual(sorted(s["index"] for s in out["documents"][0]["sections"]), [2, 3, 4, 5])

    def test_conflicting_observations_do_not_overwrite_one_another(self):
        from scholion import store
        items = [{"key": "probe", "label": "Probe", "kind": "qualitative", "code": v, "result_text": v}
                 for v in ("present", "absent")]
        data = {}
        out = store._add_lab_observations(items, "2024-01-01", source="demo.pdf",
                                          date_source="form", subject="owner", _data=data)
        self.assertTrue(out["conflicts"])
        self.assertNotIn("probe", data["observations"])

    def test_specimen_and_antibody_class_are_not_substitutable(self):
        markers = core.lab_markers()["markers"]
        for material in ("Слюна", "Сыворотка"):
            text = DRAW.replace("Сыворотка крови", material) + "Эстрадиол 2,7 пг/мл"
            _, found = ingest_labs.parse_report(text, markers)
            self.assertEqual("estradiol_saliva_pg" in found, material == "Слюна")
        for suffix, key in [("M", "cmv_igm_au"), ("G", None)]:
            row = lab_cells.Row("Антитела к цитомегаловирусу lgM, CMV Ig" + suffix, "0,5", "УЕ", "", 1)
            self.assertEqual(lab_columns.marker(row), key)

    def test_notices_keep_refusals_separate_from_layout_and_unknown_assays(self):
        raw = lab_cells.CellText("Page 1 of 3")
        raw.cells = [lab_cells.Row("Лактат", "2,3", "", "", 1)]
        scan = lab_completeness.Inventory(["demo"], {})
        issues = [{"label": "Page", "unit": "of"}, {"label": "Лактат", "unit": "", "page": 1},
                  {"label": "Unknown", "unit": "mg/L"}]
        pending = scan.section("demo", {"text": raw}, "2024-01-02", unknown=issues)
        self.assertEqual(pending, issues[-1:])
        report = {"completeness": scan.finish()}
        self.assertEqual(report["completeness"]["counts"]["review"], 2)
        self.assertIn("Лактат", next(lab_completeness.review_lines(report)))
        self.assertTrue(lab_completeness.unresolved(report))

    def test_same_cell_bands_keep_the_endpoints_and_refuse_overlaps(self):
        scale = lab_columns.assay_scale
        bands = "<0,6 - отрицательный\n>=0,6 - =<1,1 - сомнительный\n>1,1 - положительный"
        self.assertEqual(scale(bands, .6, None)["reference_grade"], "сомнительный")
        self.assertEqual(scale(bands, .6, "<")["reference_grade"], "отрицательный")
        self.assertIsNone(scale(bands, .6, "≤")["reference_grade"])
        self.assertIsNone(scale(bands.replace("<0", "<=0"), .6, None)["reference_grade"])
        self.assertEqual(scale(bands + "\n>1.3 unknown", .2, None), {})
        self.assertFalse(scale(">=4", 3, None))

    def test_split_prostate_label_requires_unique_result_and_qualifier(self):
        row = lab_cells.Row("Простатспецифический антиген", "1,23", "нг/мл", "", 1, specimen="сыворотка")
        text = f"{row.label} {row.result} {row.unit} >0\n(ПСА свободный)\n"
        self.assertEqual(lab_columns.marker(lab_columns.complete_label(row, text)), "psa_free")
        self.assertIsNone(lab_columns.marker(lab_columns.complete_label(row, text + text)))
        self.assertIsNone(lab_columns.marker(lab_columns.complete_label(row, text.replace("1,23", "4,56"))))

    def test_ratio_panel_and_decimal_gravity(self):
        from scholion import lab_pdf_tables as pdf
        text = ("Показатель Результат Комментарий Норма Единицы\n"
                "Индексы аминокислот (расчётные показатели)\nPhe : Tyr * 0,7 0,2 - 1,3")
        self.assertEqual(next(lab_columns.ratios(text, 2)).result, "0,7")
        self.assertFalse(list(lab_columns.ratios(text.split("\n", 1)[1], 2)))
        row = lab_cells.Row("Относительная плотность", "1,016", "", "1,011 - 1,023", 1, section="urinalysis")
        point = pdf._point(row, {}, "2023-08-03", {}, lab_columns.marker(row))
        self.assertEqual([point[k] for k in ("ref_low", "value", "ref_high")], [1011, 1016, 1023])
        self.assertEqual(point["source_record"]["result"], "1,016")
        self.assertIsNone(lab_columns.marker(pdf.replace(row, section="")))

    def test_translation_rejects_different_identity_draw_measurement_or_threshold(self):
        from scholion import lab_pdf_tables as pdf
        first = ("Заявка №: 12345\nФ.И.О.: Тестов Иван Иванович\nДата рождения: 01.01.1990\n"
                 "Дата взятия биоматериала: 02.03.2022 08:42")
        second = ("Request form №: 12345\nSurname/ Forename: TESTOV IVAN\nDate of birth: 01.01.1990\n"
                  "Date of collection: 02.03.2022 08:42\nSample type: Blood serum\n"
                  "Total IgM / IgG antibodies to the receptor\nbinding domain (RBD) of the protein S of\n"
                  "the SARS-CoV-2 coronavirus, quantitative\ndetermination (Roche, Germany)\n"
                  "4.22 BAU/ml\n<1.12 BAU / ml Negative for anti-SARS-CoV-2-S\n"
                  ">1.12 BAU / ml Anti-SARS-CoV-2-S antibody\npositive")
        row = lab_cells.Row("Суммарные антитела IgM/IgG к рецептор-связывающему домену (RBD) протеина S коронавируса "
                            "SARS-CoV-2, количественное определение (Roche, Германия)", "4,22", "BAU/ml",
                            "< 1,12 BAU/ml Отрицательный по анти-SARS-CoV-2-S антителам\n"
                            "> 1,12 BAU/ml Положительный по анти-SARS-CoV-2-S антителам", 1, specimen="сыворотка")
        self.assertTrue(pdf._translated_antibody(first, second, [row]))
        for fragment in ("TESTOV", "12345", "1990", "08:42", "1.12", "4.22", "Blood serum", "RBD"):
            self.assertFalse(pdf._translated_antibody(first, second.replace(fragment, "0"), [row]), fragment)

    def test_graph_ticks_alone_do_not_supply_a_range(self):
        page = Mock(images=[])
        page.extract_words.return_value = []
        self.assertIsNone(lab_columns.graphic_limits(page, "vitamin_d", 19))
        raw = lab_cells.CellText("Vitamin")
        raw.cells = []
        raw.graphics = [("vitamin_d", 19, (12, 42), 1, "verified row")]
        for actual, expected in ((19, 42), (22, None)):
            found = {"vitamin_d": {"value": actual}}
            lab_cells.supplement(raw, "2024-01-03", {}, found, set(), "serum", True)
            self.assertEqual(found["vitamin_d"].get("ref_high"), expected)

    def test_lithium_distinguishes_printed_ranges_and_preserves_a_bound(self):
        text = ("Биоматериал: Сыворотка крови\nПоказатель Единицы Результат Комментарии Справочная информация\n"
                "В сыворотке/плазме:\n0,003 - 0,025\nТерапевтический интервал:\nЛитий мг/л < 0,005\n"
                "3,2 - 7,5\nТоксические эффекты:\nвыше 8,0")
        row, = lab_columns.extra_lines(text, "blood")
        self.assertEqual(row.result, "< 0,005")
        self.assertEqual(row.reference, "0,003 - 0,025")
        self.assertFalse(list(lab_columns.extra_lines(text.replace("мг/л", "ммоль/л"), "blood")))

    def test_comment_threshold_is_not_a_second_measurement(self):
        text = DRAW + ("Ферритин 51 нг/мл 20 - 155\n"
                       "Комментарии к пробе: Концентрация ферритина выше 300 нг/мл у мужчин\n")
        for audited in (False, True):
            conflicts = set()
            _, found = ingest_labs.parse_report(text, core.lab_markers()["markers"], conflicts=conflicts, audit_rows=audited)
            self.assertEqual(found["ferritin"]["value"], 51)
            self.assertNotIn("ferritin", conflicts)

    def test_serum_typed_columns_refuse_a_different_scale(self):
        row = lab_cells.Row("Антитела к капсидному антигену вируса Эпштейна-Барр lgG, EBV VCA lgG",
                            "1,23", "УЕ", "", 1, specimen="serum")
        self.assertEqual(lab_columns.marker(row), "ebv_vca_igg_au")
        from dataclasses import replace
        self.assertIsNone(lab_columns.marker(replace(row, unit="%")))
        self.assertIsNone(lab_columns.marker(replace(row, specimen="urine")))

    def test_descriptive_observations_do_not_collapse_or_become_scores(self):
        raw = lab_cells.CellText("Биоматериал: Кал")
        table = [["Макроскопическое исследование", "", ""], ["Цвет", "светлый", ""],
                 ["Консистенция", "плотная", ""], ["Запах", "", "обычный"]]
        raw.cells = list(lab_columns.physical_rows([table], 1, raw))
        entries = lab_observations.parse_observations(raw)
        self.assertEqual([o["result_text"] for o in entries], ["светлый", "плотная"])
        self.assertTrue(all(o["code"] == "as_printed" and "value" not in o for o in entries))
        self.assertFalse(lab_observations.equivalent(entries[0], dict(entries[0], result_text="иной")))
        self.assertFalse(list(lab_columns.physical_rows([table], 1, "Биоматериал: Сыворотка")))

    def test_smoking_history_must_cover_the_draw_and_change_the_token(self):
        from scholion import lab_review
        point = {"date": "2022-05-01", "value": 2.4}
        checked = {"value": 2.4, "reference_withheld": True,
                   "cells": {"reference": "Курящие 1 - 5; Некурящие 1 - 3"}}
        with patch.object(core, "metrics_json", return_value={"profile": {}}) as metrics:
            tokens = set()
            for when, allowed in (("2022-04-30", False), ("2022-05-02", True)):
                metrics.return_value["profile"]["smoking"] = {"status": "never", "as_of": when}
                tokens.add(lab_review.token("cea", "ug/L", point))
                verdict = lab_cells.review("cea", point, checked)
                self.assertEqual(verdict.get("bounds"), [1.0, 3.0] if allowed else None)
            self.assertEqual(len(tokens), 2)

    def test_a_generated_summary_is_not_a_source_of_new_lab_values(self):
        text = "АНАЛИЗ ЛАБОРАТОРНЫХ ИССЛЕДОВАНИЙ\nАнализ подготовлен с помощью ИИ"
        self.assertTrue(ingest_labs.derived_summary(text))
        self.assertFalse(ingest_labs.derived_summary(text + "\nДата взятия биоматериала: 04.03.2023"))
        scan = lab_completeness.Inventory(["demo"], {})
        scan.secondary("demo")
        self.assertEqual(scan.finish()["counts"]["context"], 1)

    def test_scanner_reasons_require_specific_context(self):
        def why(name, unit="", text="panel", found=None, obs=()):
            return lab_completeness._hint_reason(text, {"label": name, "unit": unit}, found or {}, obs)
        value = {"m": {"source_record": {"label": "Probe", "unit": "U"}}}
        self.assertEqual(why("Probe", "U", found=value), "identified_result")
        self.assertFalse(why("Probe", "%", found=value))
        obs = [{"key": "culture", "label": "Target", "result_text": "negative"}]
        self.assertEqual(why("Target negative", obs=obs), "identified_observation")
        self.assertFalse(why("Target positive", obs=obs))
        self.assertEqual(why("Мужчины: 1 -"), "reference_note")
        self.assertFalse(why("Грибы, дрожжи", "кл/г"))
        self.assertEqual(why("Грибы, дрожжи", "кл/г", "Кокки, бациллы Актинобактерии"), "chart_legend")
        self.assertEqual(why("КОЕ/г", "менее", "КОЕ/г КОЕ/г"), "unit_fragment")
        self.assertEqual(why("rs12345", text="rs12345"), "genetic_report")
        self.assertEqual(why("FVC:"), "instrumental_report")
        self.assertEqual(why("Рост:", "см"), "anthropometry")
        self.assertEqual(why("Холестерин/Сholesterol,", found={"cholesterol_total": {}}), "identified_result")
        self.assertEqual(why("Коэффициент атерогенности/Atherogenicity 1",
                             text="Коэффициент атерогенности/Atherogenicity 1 2\nindex"), "missing_unit")
        self.assertEqual(why("Эндотоксин (сумма) 1 наномоль/мл"), "unverified_draw")
        self.assertFalse(lab_completeness.summary({}))

    def test_all_result_lines_must_agree_before_retiring_a_page_notice(self):
        date = "2024-01-03"
        scan = lab_completeness.Inventory(["demo"], {"probe": {"unit": "U"}})
        scan.profile = {"markers": {"probe": {"unit": "U", "series": [{"date": date, "value": 4}]}}}
        source = {"label": "Probe", "pages": [1]}
        found = {"probe": {"value": 4, "source_record": source}}
        text = "Показатель Результат\n2 - 7\nВзрослые 3.2\nProbe 4.0 U\n"
        with patch.object(reconcile, "_page_readings", return_value={(date, "probe"): (found["probe"], 1)}):
            for bad in ("Probe 4.0 U", "Other 4.0 U", "Probe <4.0 U"):
                self.assertEqual(scan._page(text + bad, 1, date, "demo", found), [])
            self.assertFalse(scan._page(text, 2, date, "demo", found))
            self.assertFalse(scan._page(text, 1, date, "demo", {"probe": dict(found["probe"], value=5)}))
            scan.section("demo", {"text": text}, date, found, unknown=[{"label": "Показатель", "page": 1}])
            self.assertEqual(scan.docs["demo"]["sections"][0]["rows"][-1]["markers"], ["probe"])
            scan.profile = {}
            self.assertFalse(scan._page(text, 1, date, "demo", found))

    def test_matching_cell_requires_the_same_page_value_and_assay(self):
        date = "2024-02-01"
        raw = lab_cells.CellText("Probe 4 U\nTest absent\n\fOther 3 U")
        raw.cells = [lab_cells.Row("Probe", "4", "U", "", i) for i in (1, 2)]
        raw.cells += [lab_cells.Row("Test", "absent", "", "", 1), lab_cells.Row("", "7", "", "", 1)]
        def replay(*args, evidence, **kwargs):
            evidence["probe"] = "Probe 4 U"
            return date, {"probe": {"value": 4}}
        with patch.object(ingest_labs, "parse_report", side_effect=replay):
            for value, expected in ((4, 1), (6, 0)):
                scan = lab_completeness.Inventory(["demo"], {})
                scan.section("demo", {"text": raw}, date, {"probe": {"value": value}},
                             observations=[{"key": "culture", "label": "Test", "result_text": "absent"}],
                             units=["other"], conflicts=["disputed"])
                self.assertEqual(scan.finish()["counts"]["context"], 1+expected)
                self.assertEqual(scan.finish()["counts"]["review"], 4-expected)
                self.assertEqual(scan.finish()["counts"]["conflict"], 1)

    def test_bitmap_requires_both_transitions_and_the_matching_reading(self):
        from unittest.mock import MagicMock
        page = Mock()
        data = Mock()
        data.get_data.return_value = b"\x89PNG"
        image = dict(width=200, height=10, srcsize=(200, 10), x0=200, x1=400, top=20, bottom=30, stream=data)
        def word(text, x, y):
            return dict(text=text, x0=x, x1=x+4, top=y)
        page.extract_words.return_value = [word(t, 30*i, 17) for i, t in enumerate(
            ["25-ОН", "(25-гидроксикальциферол),", "19", "нг/мл"])] + [word("12", 248, 30), word("42", 348, 30)]
        decoder = MagicMock()
        decoder.DecompressionBombError = RuntimeError
        img = decoder.open.return_value.__enter__.return_value
        img.size, img.width, img.height, img.mode = (200, 10), 200, 10, "RGB"
        img.getpixel.side_effect = lambda xy: ((0, 0, 255) if xy[0] < 50 else
                                             (0, 255, 0) if xy[0] < 150 else (255, 0, 0))
        with patch.dict("sys.modules", {"PIL": Mock(Image=decoder)}):
            page.images = [image]
            self.assertEqual(lab_columns.graphic_limits(page, "vitamin_d", 19), (12, 42))
            self.assertIsNone(lab_columns.graphic_limits(page, "vitamin_d3_25oh", 19))
            self.assertIsNone(lab_columns.graphic_limits(page, "vitamin_d", 18))
            page.images = [image, image]
            self.assertIsNone(lab_columns.graphic_limits(page, "vitamin_d", 19))
            page.images = [image]
            img.getpixel.side_effect = lambda xy: (90, 90, 90)
            self.assertIsNone(lab_columns.graphic_limits(page, "vitamin_d", 19))
            data.get_data.return_value = b"invalid"
            self.assertIsNone(lab_columns.graphic_limits(page, "vitamin_d", 19))

    def test_scoped_marker_names_keep_the_printed_specimen_and_scale(self):
        def key(name, unit, specimen, section=""):
            return lab_columns.marker(lab_cells.Row(name, "3", unit, "", 1, specimen=specimen, section=section))
        self.assertEqual(key("Лимфоциты", "%", "кровь цельная"), "lymph_pct")
        self.assertEqual(key("Лимфоциты", "10*9/L", "кровь цельная"), "lymph_abs")
        self.assertIsNone(key("Тромбоциты(PLT)", "10*9/L", "urine"))
        self.assertEqual(key("Литий", "мг/л", "serum", "serum_plasma"), "lithium")
        self.assertIsNone(key("Литий", "мг/л", "urine", "serum_plasma"))
        self.assertEqual(key("РН реакция", "", "urine", "urinalysis"), "urine_ph")
        self.assertEqual(key("Валин (Val)", "мкмоль/л", "плазма", "Аминокислоты в плазме крови"), "valine")
        self.assertEqual(key("Phe : Tyr", "", "плазма", "Индексы аминокислот (расчётные показатели)"),
                         "aa_ratio_phe_tyr")

    def test_separate_inventory_of_duplicate_and_unverified_cells(self):
        raw = lab_cells.CellText("panel")
        row = lab_cells.Row("Probe", "7", "%", "", 1)
        raw.cells = [row, row, lab_cells.Row("Показатель", "", "", "", 1),
                     lab_cells.Row("Ширина распространения тромбоцитов по объему (PDW) %", "5", "", "", 1)]
        scan = lab_completeness.Inventory(["demo"], {"pdw_percent": {"unit": "%"}})
        date = "2024-01-03"
        scan.profile = {"markers": {"pdw_percent": {"unit": "%", "series": [{"date": date, "value": 5}]}}}
        scan.section("demo", {"text": raw}, date,
                     {"m": {"value": 7, "source_record": {"pages": [1], "label": "Probe", "result": "7", "unit": "%"}}},
                     observations=[{"key": "other", "label": "Other", "result_text": "red", "code": "as_printed"}],
                     unknown=[{"label": "Эндотоксин (сумма) 1 наномоль/мл"}, {"label": "Probe", "page": 1, "unit": "%"}])
        rows = scan.docs["demo"]["sections"][0]["rows"]
        self.assertEqual([r["reason"] for r in rows if r["kind"] == "cell"], ["repeated_cell", "same_result"])
        self.assertEqual(rows[-1]["reason"], "unverified_draw")
        self.assertEqual(rows[-1]["state"], "review")

    def test_link_embedded_scale_without_borrowing_another_page(self):
        label = "Глюкоза/Glucose, ммоль/л"
        raw = lab_cells.CellText("panel")
        raw.cells = [lab_cells.Row(label, "4", "", "", i, section="panel") for i in (1, 2)]
        point = {"source_record": {"label": label, "result": "4", "unit": "mmol/L", "pages": [1]}}
        bindings = lab_completeness._links(raw, {"glucose": point}, [], "2024-01-03", "demo", {})
        self.assertEqual(bindings, {raw.cells[0]: "glucose"})

    def test_pcr_repeat_keeps_a_citation_to_the_actual_document(self):
        from scholion import lab_pdf_tables, store

        heading = "Test RNA of SARS- CoV-2 (COVID-19) Real-Time PCR\n"
        line = "RNA SARS-CoV-2 Negative"
        date = "2024-01-03T08:30"
        data = {"markers": {}}
        for filename, page, digest in (("combined.pdf", 3, "a"*64), ("translated.pdf", 1, "b"*64),
                                       ("translated.pdf", 1, "b"*64)):
            raw = lab_pdf_tables.PageText("\f"*(page-1) + heading + line)
            raw.page_count = page
            records = lab_observations.parse_observations(raw)
            store._add_lab_observations(records, date, source=filename, date_source="form",
                                        subject="owner", source_digest=digest, _data=data)
            point, = data["observations"]["pcr_sars_cov_2"]["series"]
            record = point["source_record"]
            self.assertEqual((record["path"], record["source_sha256"], record["pages"]),
                             (filename, digest, [page]))
            self.assertEqual(point["source_row"], line)
        self.assertNotIn("source_record", lab_observations.parse_observations(str(raw))[0])
        raw.page_count = 2
        self.assertNotIn("source_record", lab_observations.parse_observations(raw)[0])

    def test_wrapped_pcr_result_cannot_come_from_the_next_page(self):
        from scholion import lab_pdf_tables

        start = "ПЦР\nИсследование на коронавирус SARS"
        end = "не обнаружено"
        raw = lab_pdf_tables.PageText("\f" + start + "\n" + end)
        raw.page_count = 2
        result, = lab_observations.parse_observations(raw)
        self.assertEqual(result["source_record"]["pages"], [2])
        self.assertEqual(result["source_row"].count(end), 1)
        self.assertEqual(result["source_row"].count("SARS"), 1)
        self.assertFalse(lab_observations.parse_observations(start + "\f" + end))

    def test_registration_date_is_disclosed_and_never_ranks_a_report_by_itself(self):
        from scholion.lab_pdf_tables import PageText
        stamp = "2021-01-02"
        header = ("Заявка №: 987\nФ.И.О.: Тестов Иван Петрович\nДата рождения: 01.02.1990\n"
                  "Регистрация биоматериала: 02.01.2021\nБиоматериал: Сыворотка\n")
        path = self.forms / "order.pdf"
        for body, expected in [(header, "registration"), (header.split("\n", 2)[-1], None),
                               (header + "Фамилия И.О.: Тестов А.П.", None)]:
            path.write_bytes(body.encode())
            inventory = lab_completeness.Inventory([path], {})
            inventory.source(path, ingest_labs._content_hash(path))
            inventory.inspect(path, body)
            self.assertFalse(inventory.headers)
            doc = inventory.docs[str(path)]
            self.assertEqual(doc.get("date_basis"), expected)
            notes = list(lab_completeness.review_lines({"completeness": {"documents": [doc]}}))
            self.assertEqual(len(notes), int(expected is not None))
        for day in ("01.01.2021", "32.01.2021"):
            self.assertIsNone(lab_completeness._issued("Дата выдачи анализа: " + day, stamp))
        printed = PageText("Дата выдачи анализа: 03.01.2021")
        printed.created_at = "D:20210103999999+03'00'"
        self.assertEqual(lab_completeness._issued(printed, stamp), ("2021-01-03", ""))

    def test_section_proof_requires_the_saved_page_value_and_material(self):
        path = self.forms / "section.pdf"
        path.write_bytes(b"fixture")
        digest = ingest_labs._content_hash(path)
        date = "2023-02-14"
        saved = {"date": date, "value": 4, "specimen": "blood", "source_record": {
            "source_sha256": digest, "path": str(path), "pages": [2]}}
        profile = {"markers": {"m": {"unit": "g/L", "series": [saved]}}}
        with patch.object(core, "labs", return_value=profile):
            scan = lab_completeness.Inventory([path], {"m": {"unit": "g/L"}})
        scan.source(path, digest)
        row = {"value": 4, "unit": "g/L", "method": "A"}
        section = {"date": date, "title": "Анализ крови клинический"}
        with patch.object(reconcile, "_native_readings", return_value={(date, "m"): (row, "", [2])}):
            scan.inspect(path, "ЭПИКРИЗ")
        self.assertTrue(scan._specimen_match(digest, "m", date, row, section))
        for change in ({"value": 5}, {"method": "B"}, {"censored": "<"}, {"unit": "mg/L"}):
            self.assertFalse(scan._specimen_match(digest, "m", date, {**row, **change}, section))
        for change in ({"title": "Анализ мочи"}, {"date": "2023-02-15"}):
            self.assertFalse(scan._specimen_match(digest, "m", date, row, {**section, **change}))
        saved["source_record"]["pages"] = [3]
        self.assertFalse(scan._specimen_match(digest, "m", date, row, section))
        scan.evidence.clear()
        path.unlink()
        scan.inspect(path, "ЭПИКРИЗ")
        self.assertFalse(scan.evidence)

    def test_legacy_units_are_verified_only_on_the_matching_scale(self):
        date = "2020-03-04T08:15"
        def read(text, key, old, unit):
            return lab_cells.legacy_cell(text, key, 1, date, {"previous_key": old, "unit": unit})
        label = "Антитела к поверхностному антигену вируса гепатита В, anti-HBsAg"
        text = lab_cells.CellText(DRAW)
        cell = lab_cells.Row(label, "3", "мМЕ/мл", "< 10 (не обнаружены)", 1)
        text.cells = [cell]
        point = read(text, "hbs_ab_miu_ml", "hbs_ab", "мМЕ/мл")
        self.assertEqual(point["reference_grade"], "не обнаружены")
        self.assertEqual(point["source_record"]["reference"], cell.reference)
        self.assertIsNone(read(text, "hbs_ab_miu_ml", "hbs_ab", "МЕ/мл"))
        text.cells.append(cell)
        self.assertIsNone(read(text, "hbs_ab_miu_ml", "hbs_ab", "мМЕ/мл"))
        text.cells = [lab_cells.Row("Ширина распространения тромбоцитов по объему (PDW) %",
                                    "14", "", "11 - 19", 1, section="Анализ крови клинический")]
        with patch.object(ingest_labs, "lab_documents", return_value=[{"text": text, "date_hint": date}]):
            point = read(text, "pdw_percent", "pdw", "%")
            self.assertEqual((point["value"], point["ref_low"], point["ref_high"]), (14, 11, 19))
        raw = DRAW.replace("Сыворотка крови", "Кал") + "Копрограмма\nЛейкоциты 7 отсутствуют\n"
        count = read(raw, "stool_leukocytes_unscaled", "stool_leukocytes", "")
        self.assertTrue(count["reference_withheld"])
        self.assertEqual(count["value"], 7)
        self.assertIsNone(read(raw, "stool_leukocytes_unscaled", "stool_leukocytes", "{score}"))

    def test_bilingual_swab_suffix_demands_same_order_and_consistent_results(self):
        from scholion.lab_pdf_tables import _swab_suffix
        start = DRAW + "Ф.И.О.: Тестов Иван Петрович\nДата рождения: 01.02.1990\n"
        swab = start.replace("Сыворотка крови", "Мазок из зева и носа")
        en = ("Surname/ Forename: Testov Ivan\nRequest form №: 501\nDate of birth: 01.02.1990\n"
              "Date of collection: 04.03.2020 08:15\nSample type: Nasopharyngeal swab for COVID-19\n"
              "Testing on Coronavirus SARS CoV2, COVID -19 negative negative")
        panel = swab + "Тест не обнаружено не обнаружено"
        negative = {"key": "pcr_sars_cov_2", "code": "not_detected", "specimen": "respiratory_swab"}
        with patch.object(lab_observations, "parse_observations", return_value=[negative]):
            self.assertTrue(_swab_suffix([start, swab, en, panel]))
            for wrong in (en.replace("Testov", "Testova"), en.replace("501", "502"),
                          en.replace("08:15", "08:16"), en.replace("negative", "positive")):
                self.assertFalse(_swab_suffix([start, swab, wrong, panel]))
            for wrong in (panel.replace("501", "502"), panel.replace("не обнаружено", "обнаружено")):
                self.assertFalse(_swab_suffix([start, swab, en, wrong]))
        with patch.object(lab_observations, "parse_observations", return_value=[{**negative, "code": "detected"}]):
            self.assertFalse(_swab_suffix([start, swab, en, panel]))

    def test_pcr_label_needs_both_a_unique_line_and_one_result(self):
        heading = "Коронавирус SARS-CoV-2 ПЦР\n"
        line = "не обнаружено не обнаружено\n"
        cell = lab_cells.Row("РНК коронавирус SARS-CoV-2, COVID-19", "не обнаружено", "", "", 1)
        obs = {"label": "ПЦР", "key": "pcr_sars_cov_2", "result_text": cell.result}
        def links(raw, *observations):
            text = lab_cells.CellText(raw)
            text.cells = [cell]
            self.assertFalse(lab_completeness.outside_panel(text))
            return lab_completeness._links(text, {}, observations, "2024-01-02", "stub.pdf", {})
        self.assertEqual(links(heading + line, obs), {cell: obs["key"]})
        for body in (heading, line, heading * 2 + line, heading + line * 2):
            self.assertEqual(links(body, obs), {})
        other = {**obs, "label": "РНК коронавирус", "key": "pcr_other"}
        self.assertEqual(links(heading + line, obs, other), {})

    def test_competing_rows_are_displayed_in_issue_order_without_drop(self):
        path = self.forms / "original.pdf"
        text = lab_cells.CellText("Result")
        text.cells = []
        text.conflict_rows = {"m": [{"label": "M", "result": value, "reference": "1 - 4",
                                     "unit": "g/L", "pages": [page]} for value, page in (("2", 1), ("3", 2))]}
        scan = lab_completeness.Inventory([path], {})
        scan.section(path, {"text": text}, "2024-01-02", conflicts={"m"})
        doc, = scan.finish()["documents"]
        row, = doc["sections"][0]["rows"]
        self.assertEqual(row["pages"], [1, 2])
        self.assertEqual([item["result"] for item in row["candidates"]], ["2", "3"])
        row["report_order"] = {"preferred": True, "basis": "issued", "created": "", "issued": "2024-01-04"}
        note, = lab_completeness.review_lines({"completeness": {"documents": [doc]}})
        self.assertIn("2024-01-04", note)
        self.assertIn("2 g/L 1 - 4 / 3 g/L 1 - 4", note)

    def test_discharge_heading_has_no_missing_measurement(self):
        path = self.forms / "header.pdf"
        scan = lab_completeness.Inventory([path], {})
        heading = "ЭПИКРИЗ №321\nТестов Иван\n(Д.Р.: 01.02.1990)\nОБСЛЕДОВАНИЕ"
        scan.section(path, {"text": heading, "section": {"index": 0}})
        doc, = scan.finish()["documents"]
        self.assertEqual(doc["sections"][0]["rows"][0]["reason"], "document_header")
        self.assertEqual(doc["counts"]["context"], 1)

    def test_graph_scale_matches_the_printed_analyte_and_both_limits(self):
        from scholion import lab_pdf_tables
        page = Mock(images=[])
        page.extract_words.return_value = []
        page.extract_tables.return_value = []
        text = "Показатель Результат\n25-OH-витамин D3 (ВЭЖХ-МС)\n31,2 нг/мл\n(холекальциферол)\n30 100"
        with patch.object(lab_columns, "graphic_limits", return_value=(30, 100)):
            verified = lab_pdf_tables.read([page], [text])
            self.assertEqual(verified.graphics[0][:4], ("vitamin_d3_25oh", 31.2, (30, 100), 1))
            for bad in (text.replace("30 100", "20 100"), text.replace("30 100", "30 120"),
                        text.replace("(холекальциферол)", "(25-гидроксикальциферол), ВЭЖХ-МС/МС")):
                self.assertFalse(lab_pdf_tables.read([page], [bad]).graphics)
