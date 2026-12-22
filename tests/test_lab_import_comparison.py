"""One comparison before writing, including an explicit manual result entered first."""
from __future__ import annotations

import json
from unittest import mock

import support  # noqa: F401
from scholion import core, format as fmt, ingest_labs, lab_archive, recompute, store
from tests.test_a_lab_row_is_read_whole import _parse
from tests.test_a_point_of_the_same_draw_replaces_rather_than_doubles import STAMPED, _Profile
from tests.test_lab_pdf_tables import DRAW, HEADER, report


class TestCitedReports(_Profile):
    stamp = "2020-03-04T08:15"

    def setUp(self):
        super().setUp()
        import hashlib
        self.pdf = self.forms / "witness.pdf"
        self.pdf.write_bytes(b"synthetic A")
        self.link = {"path": str(self.pdf), "source_sha256": hashlib.sha256(self.pdf.read_bytes()).hexdigest(),
                     "pages": [1]}
        self.text = DRAW + "Ферритин <31,0 мкг/л 13,0 - 150,0\n"

    def check(self, key="ferritin", value=31, unit="ug/L", sign="<", date=None, link=None, coverage=None):
        from scholion import provenance
        point = {"date": date or self.stamp, "value": value, "censored": sign,
                 "source_record": self.link if link is None else link}
        labs = {"markers": {key: {"unit": unit, "series": [point]}}}
        with mock.patch.object(core, "labs", return_value=labs), \
                mock.patch.object(ingest_labs, "_read_pdf", return_value=self.text), \
                mock.patch.object(provenance, "_load_coverage", return_value=coverage or {}):
            return provenance.audit(lab_dir=str(self.forms))["points"][0]

    def test_exact_citation_does_not_depend_on_the_month_index(self):
        from scholion import provenance
        row = self.check(unit="ng/mL")
        self.assertEqual((row["verdict"], row["source_check"]), ("form", "measurement"))
        for changes in ({"sign": None}, {"sign": ">"}, {"value": 31.01}, {"unit": "mg/L"},
                        {"date": "2020-03-04T08:16"}, {"date": "2020-03-05"}, {"key": "iron"}):
            result = self.check(**changes)
            self.assertEqual((result["source_check"], result["verdict"]), ("file_only", "manual"))
        self.text += "Ферритин <32,0 мкг/л\n"
        self.assertEqual(self.check()["source_check"], "file_only")
        self.assertFalse((self.profile / "labs.json").exists())
        self.text = DRAW + "HOMA-IR 2,1 U"
        index = self.check("homa_ir", 2.2, "U", None)
        self.assertEqual((index["source_check"], index["verdict"]), ("file_only", "manual"))
        for unit in ("ед", "Ед", "U"):
            self.assertEqual(self.check("homa_ir", 2.1, unit, None)["verdict"], "form")
        self.assertIn("file", provenance.format_report({"ok": True, "counts": dict.fromkeys(
            ("form", "manual", "derived_ok", "derived_bad", "derived_orphan", "alt_form", "conflict"), 0),
            "total": 1, "defects": [], "unverified": [result]}).lower())

    def test_a_stale_index_cannot_validate_a_replaced_or_unavailable_file(self):
        cached = {"ferritin": {"2020-03": {"sources": [{"file": "witness.pdf", "value": 31,
                                                       "draw_date": self.stamp, "censored": "<"}]}}}
        for change in ({"pages": []}, {"pages": [2]}, {"pages": [True]}, {"path": "../bad.pdf"},
                       {"source_sha256": "0"*64}, {"path": str(self.forms / "missing.pdf")}):
            self.assertEqual(self.check(link={**self.link, **change}, coverage=cached)["source_check"], "unverified")
        with mock.patch.object(ingest_labs, "_content_hash", side_effect=OSError):
            self.assertEqual(self.check(coverage=cached)["source_check"], "unverified")
        with mock.patch.object(ingest_labs, "_content_hash", side_effect=[self.link["source_sha256"], "x"]):
            self.assertEqual(self.check(coverage=cached)["source_check"], "unverified")
        self.pdf.write_bytes(b"synthetic B")
        self.assertEqual(self.check(coverage=cached)["verdict"], "manual")

    def test_cited_page_only_and_no_fallback_across_structural_conflicts(self):
        self.text = DRAW + "Ферритин 32 мкг/л\f" + self.text
        self.assertEqual(self.check()["source_check"], "file_only")
        self.assertEqual(self.check(link={**self.link, "pages": [2]})["source_check"], "measurement")
        self.text = report((DRAW, [[HEADER, ["Ферритин", "<31", "мкг/л", ""]]]))
        self.assertEqual(self.check()["verdict"], "form")
        self.assertEqual(self.check(date="2020-03-05")["source_check"], "file_only")
        self.text.problem = "conflicting_continuation"
        self.assertEqual(self.check()["source_check"], "file_only")
        self.text = report((DRAW, [[HEADER, ["Ферритин", "<31", "мкг/л", ""],
                                             ["Ферритин", "<32", "мкг/л", ""]]]))
        self.assertEqual(self.check()["source_check"], "file_only")

    def test_secondary_read_cannot_borrow_a_neighbour_or_a_different_scale(self):
        from scholion.lab_pdf_tables import BloodReport
        for key, value, unit, line, valid in (
            ("aa_alanine", 344, "umol/L", "4. Аланин (Ala) 344,0 160,0 - 530,0 мкмоль/л", True),
            ("testosterone", 12.3, "nmol/L", "Тестостерон 12,3 Мужчины нмоль/л", True),
            ("ferritin", 31, "ug/L", "Ферритин 31,0 Железо 14,0 мкг/л", False),
            ("wbc", 5.4, "10*9/L", "Лейкоциты (WBC) 10⁹/л 5,4 4,0 - 10,0", True),
            ("prolactin", 7, "m[IU]/L", "Пролактин 7 мкМЕ/мл", True),
            ("aa_aaba", 25, "umol/L", "a-аминомасляная\nкислота (AABA) 25 мкмоль/л", True),
            ("aa_aaba", 25, "umol/L", "a-аминомасляная кислота (AABA)\n25 мкмоль/л\nАланин (Ala)", False),
            ("psa_free", 1.3, "ng/mL", "ПСА свободный* 1,3 нг/мл", True),
            ("psa_free", 1.3, "ng/mL", "ПСА свободный/ПСА общий 1,3 %", False),
            ("rheumatoid_factor", 7, "[IU]/mL", "Ревматоидный фактор 7 Ед/мл", False),
            ("pdw", 12, "fL", "Гетерогенность тромбоцитов по объему (PDW) 12 %", False),
            ("hbs_ab", 7, "[IU]/mL", "Антитела к поверхностному антигену вируса гепатита В 7 мМЕ/мл", False),
            ("cortisol_saliva", 7, "ng/mL", "Биоматериал: слюна\nКортизол 7 нмоль/л", False),
        ):
            with self.subTest(key=key, valid=valid):
                self.text = BloodReport(DRAW + line)
                self.text.problem, self.text.stamp, self.text.rows, self.text.unknown = "", self.stamp, [], []
                self.assertEqual(self.check(key, value, unit, None)["source_check"],
                                 "measurement" if valid else "file_only")

    def test_only_a_proven_continuation_can_supply_stool_context(self):
        # Fabricated tokens, not a person.
        first = (DRAW.replace("Сыворотка крови", "кал") + "Ф.И.О.: Тестовый Пример Образец\n"
                 "Копрограмма\nМакроскопическое исследование\nСлизь отсутствует\n"
                 "Микроскопическое исследование\nЛейкоциты 7 отсутствуют\n")
        second = "Заявка №: 501\nФ.И.О.: Тестовый П. О.\nСлизь отсутствует\n"
        link = {**self.link, "pages": [2]}
        self.text = first + "\f" + second
        self.assertEqual(self.check("stool_mucus", 0, "{score}", None, link=link)["verdict"], "form")
        self.assertEqual(self.check("stool_mucus_macro", 0, "{score}", None, link=link)["verdict"], "manual")
        for changed in (second.replace("501", "502"), second.replace("П.", "Т."),
                        second + "Дата взятия биоматериала: 04.03.2020 18:30\n",
                        second + "Биоматериал: кровь\n"):
            self.text = first + "\f" + changed
            self.assertEqual(self.check("stool_mucus", 0, "{score}", None, link=link)["source_check"], "file_only")

    def test_native_panel_context_survives_without_a_row_unit(self):
        self.text = (DRAW.replace("Сыворотка крови", "моча") + "Органические кислоты\n"
                     "2-гидроксимасляная кислота 4,3 0,1 - 5,0")
        for ending, valid in (("", True), (" ммоль/моль креат.", True), (" нг/мл", False)):
            with mock.patch.object(self, "text", self.text + ending):
                point = self.check("oa_2hydroxybutyric", 4.3, "mmol/mol{creat}", None)
                self.assertEqual(point["verdict"] == "form", valid)
        self.text = DRAW.replace("Сыворотка крови", "кал") + "Копрограмма\nAncylostomidae отсутствуют\n"
        self.assertEqual(self.check("stool_ancylostoma", 0, "", None)["verdict"], "form")

    def test_native_and_secondary_reads_are_cached_only_for_one_audit(self):
        from scholion import provenance
        self.text = DRAW + "Ферритин 31 мкг/л\nПролактин 7 мкМЕ/мл\nЛейкоциты (WBC) 10⁹/л 5,4\n"
        rows = [("ferritin", "ug/L", 31), ("prolactin", "m[IU]/L", 7), ("wbc", "10*9/L", 5.4)]
        labs = {"markers": {k: {"unit": u, "series": [{"date": self.stamp, "value": v,
                                                       "source_record": self.link}]} for k, u, v in rows}}
        with mock.patch.object(core, "labs", return_value=labs), \
                mock.patch.object(ingest_labs, "_read_pdf", return_value=self.text) as reader, \
                mock.patch.object(provenance, "_load_coverage", return_value={}):
            self.assertEqual(provenance.audit(lab_dir=str(self.forms))["counts"]["form"], 3)
            reader.assert_called_once()
            self.pdf.write_bytes(b"synthetic B")
            self.assertEqual(provenance.audit(lab_dir=str(self.forms))["counts"]["form"], 0)

    def test_reference_groups_are_not_measurements_or_units_from_another_column(self):
        from scholion.reconcile import _page_readings
        text = DRAW + """Альдостерон < 0,40 Взрослые нмоль/л
Эстрадиол < 0,11 Мужчины: 0,03 - 0,34 нмоль/л
Прогестерон 0,56 Мужчины: < 0,9 нмоль/л
Кортикостерон 1,21 повышено Взрослые нмоль/л
Кортизол 210 До полудня: 140 - 620 нмоль/л
Дегидроэпиандростерон (ДГЭА) 8,3 Взрослые (20-35 лет): 2 - 12 нмоль/л
Лимфоциты % 32 17 - 48 Лимфоциты 109/л 2,8 0,4 - 4,2"""
        markers = core.lab_markers()["markers"]
        rows = _page_readings(text, "LC-MS.pdf", markers, 1)
        self.assertEqual({key: (row["value"], row.get("censored")) for (_, key), (row, _) in rows.items()},
                         {"aldosterone": (.4, "<"), "estradiol": (.11, "<"), "progesterone": (.56, None),
                          "corticosterone": (1.21, None), "cortisol": (210, None), "dhea": (8.3, None),
                          "lymph_abs": (2.8, None), "lymph_pct": (32, None)})
        self.assertNotIn((self.stamp, "estradiol"), _page_readings(text, "unknown.pdf", markers, 1))

    def test_a_stool_count_cannot_verify_a_score_or_hide_a_separate_reading(self):
        self.text = (DRAW.replace("Сыворотка крови", "кал") + "Копрограмма\nЛейкоциты 7 отсутствуют\n"
                     "Эритроциты отсутствуют\n")
        self.assertEqual(self.check("stool_erythrocytes", 0, "{score}", None)["verdict"], "form")
        self.assertEqual(self.check("stool_leukocytes", 7, "{score}", None)["source_check"], "file_only")


class TestImportComparison(_Profile):
    def setUp(self):
        super().setUp()
        # The inherited fixture pins SCHOLION_CACHE_DIR. Verify its destination.
        self.assertEqual(core.cache_dir().resolve(), (self.root / "cache").resolve())
        self.csv = self.forms / "panel.csv"
        self.csv.write_text(STAMPED, encoding="utf-8")
        self.folder = str(self.forms)

    def preview(self, **kw):
        return ingest_labs.ingest(self.folder, dry_run=True, **kw)

    def snapshot(self):
        return {str(p.relative_to(self.profile)): p.read_bytes() for p in self.profile.rglob("*") if p.is_file()}

    def test_force_keeps_only_verified_citations_for_unchanged_results(self):
        import hashlib
        import os

        self.csv.unlink()
        pdf = self.forms / "test.pdf"
        pdf.write_bytes(b"synthetic A")
        path = self.profile / "labs.json"
        citation = {"path": str(pdf.resolve()), "source_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
                    "pages": [1]}
        text = DRAW + "Ферритин 31,0 мкг/л 13,0 - 150,0\nПЦР\nИсследование на коронавирус SARS не обнаружено\n"

        def points(data):
            return (data["markers"]["ferritin"]["series"][0], data["observations"]["pcr_sars_cov_2"]["series"][0])

        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=text):
            ingest_labs.ingest(self.folder, force=True)
            data = json.loads(path.read_text(encoding="utf-8"))
            for point in points(data):
                point["source_record"] = dict(citation)
            path.write_text(json.dumps(data), encoding="utf-8")
            core.reset_cache()
            before = path.read_bytes()
            self.preview(force=True)
            self.assertEqual(before, path.read_bytes())
            ingest_labs.ingest(self.folder, force=True)
            for point in points(json.loads(path.read_text(encoding="utf-8"))):
                self.assertEqual(point["source_record"], citation)
            stamp = pdf.stat()
            pdf.write_bytes(b"synthetic B")
            os.utime(pdf, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
            ingest_labs.ingest(self.folder, force=True)
            for point in points(json.loads(path.read_text(encoding="utf-8"))):
                self.assertNotIn("pages", point.get("source_record", {}))
                self.assertNotIn("source_sha256", point.get("source_record", {}))

    def test_initial_manual_record_survives_and_counts_are_safe(self):
        self.add("2018-05-22T08:22", value=47, ref_low=15, ref_high=150)
        before = self.snapshot()
        plan = self.preview()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(plan["change_counts"], {"manual": 1})
        self.assertEqual(plan["points_added"], 0)
        self.assertEqual(plan["changes"][0]["current"]["ref_low"], 15)
        report = fmt.ingest_labs_report(plan)
        self.assertEqual(report.count("47 "), 1)
        comparison = plan["changes"][0]
        self.assertNotEqual(comparison["name"], comparison["marker"])
        self.assertIn(comparison["name"], report)
        self.assertIn(comparison["unit_label"], report)
        safe = json.loads(fmt.agent_import_report(plan))
        self.assertEqual(safe["change_counts"]["manual"], 1)
        for field in ("changes", "manual_retained", "folder"):
            self.assertNotIn(field, safe)
        saved = ingest_labs.ingest(self.folder, approval=plan["approval_token"])
        self.assertTrue(saved["manual_retained"][0]["disagrees"])
        self.assertEqual(recompute._summary(saved)["lab_review"]["different"], 1)
        self.assertEqual(self.snapshot()["labs.json"], before["labs.json"])
        self.assertEqual(self.preview(force=True)["change_counts"], {"manual": 1})

    def test_modified_input_and_destination_require_a_new_review(self):
        plan = self.preview()
        self.assertEqual(plan["change_counts"], {"new": 1})
        self.csv.write_text(STAMPED.replace(",31,", ",51,"), encoding="utf-8")
        self.assertFalse(ingest_labs.ingest(self.folder, approval=plan["approval_token"])["ok"])
        self.assertFalse((self.profile / "labs.json").exists())
        plan = self.preview()
        self.add("2018-05-22", value=62)
        self.assertFalse(ingest_labs.ingest(self.folder, approval=plan["approval_token"])["ok"])
        self.assertFalse(ingest_labs.ingest(self.folder, force=True, approval=self.preview()["approval_token"])["ok"])
        self.assertEqual(self.series()[0]["value"], 62)

    def test_different_draws_and_repeat_import(self):
        self.add("2018-05-22T10:24", value=40)
        plan = self.preview()
        self.assertEqual(plan["change_counts"], {"new": 1})
        self.assertTrue(ingest_labs.ingest(self.folder, approval=plan["approval_token"])["ok"])
        self.assertEqual(len(self.series()), 2)
        self.assertFalse(self.preview()["changes"])
        self.assertEqual(self.preview(force=True)["change_counts"], {"same": 1})
        self.csv.write_text(STAMPED.replace(",31,", ",52,"), encoding="utf-8")
        self.assertEqual(self.preview(force=True)["change_counts"], {"changed": 1})

    def test_table_archive_and_incremental_reader_keep_a_manual_interval(self):
        self.csv.unlink()
        (self.forms / "test.pdf").write_bytes(b"synthetic extraction")
        text = report((DRAW, [[HEADER, ["Фибриноген", "241", "мг/дл", "190 - 450"]]]))
        store.add_lab_point("fibrinogen", "2020-03-04", 2.5, unit="g/L", subject="owner",
                            date_source="manual", ref_low=2.1, ref_high=4.8)
        before = self.snapshot()
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=text):
            archive = lab_archive.run(self.folder)
            self.assertEqual(archive["change_counts"], {"manual": 1})
            self.assertEqual(self.preview()["changes"], archive["changes"])
            self.assertEqual(before, self.snapshot())
            result = lab_archive.run(self.folder, archive["approval_token"])
            self.assertEqual(result["points_added"], 0)
            self.assertEqual(result["manual_retained"][0]["comparison"]["incoming"]["value"], 2.41)
            self.assertEqual(self.snapshot()["labs.json"], before["labs.json"])

    def test_legacy_invalid_unit_cannot_be_relabelled(self):
        path = self.profile / "labs.json"
        path.write_text(json.dumps({"markers": {"t3_reverse": {"unit": "{index}", "series": [
            {"date": "2021-03-01", "value": 2.1}]}}}), encoding="utf-8")
        before = path.read_bytes()
        result = store.add_lab_point("t3_reverse", "2021-03-01", 0.21, unit="nmol/L", date_source="form",
                                     from_import=True, subject="owner")
        self.assertFalse(result["ok"])
        self.assertEqual(path.read_bytes(), before)

    def test_wrong_unit_does_not_consume_a_later_concentration(self):
        true = "Т3 реверсивный 0,30 нмоль/л 0,14 - 0,54"
        for label in ("Т3 реверсивный 6,5 индекс", "Т3 реверсивный 6,5 отн. ед.",
                      "Reverse T3 6.5 %", "Индекс Т3/rT3 6,5 нмоль/л"):
            for rows in ((label, true), (true, label)):
                values = _parse("\n".join(rows))
                self.assertEqual(set(values), {"t3_reverse"})
                self.assertEqual(values["t3_reverse"]["value"], 0.30)
        self.assertFalse(_parse("Total T3 to reverse T3 ratio 1.5 ng/mL"))

    def test_no_trimester_without_a_dated_context(self):
        for suffix in ("II триместр 3,5 - 6,4", "Беременность\n3,5 - 6,4",
                       "Pregnancy 3.5 - 6.4", "Second trimester\n3.5 - 6.4"):
            row = _parse("Фибриноген 3,1 г/л " + suffix)["fibrinogen"]
            self.assertEqual((row["ref_low"], row["ref_high"]), (None, None))
            self.assertTrue(row["reference_withheld"])
        form = report((DRAW, [[HEADER, ["Фибриноген", "241", "мг/дл", "II триместр 350 - 640"]]]))
        row = ingest_labs.parse_report(form, core.lab_markers()["markers"])[1]["fibrinogen"]
        self.assertIsNone(row["ref_high"])
        self.assertTrue(row["reference_withheld"])

    def test_preview_cli_plugin_and_recompute_counts(self):
        from argparse import Namespace
        from scholion import cli, ouroboros_tools
        args = Namespace(folder=self.folder, force=True, dry_run=True, approve=None)
        before = self.snapshot()
        plan, render = cli._cmd_ingest_labs(args)
        self.assertIn("--force --approve ", render(plan))
        ctx = ouroboros_tools.ToolContext()
        answer = json.loads(ouroboros_tools._h_ingest_labs(ctx, self.folder, dry_run=True, force=True))
        self.assertEqual(answer["approval_token"], plan["approval_token"])
        self.assertNotIn("ferritin", str(answer))
        args.approve = ""
        self.assertFalse(cli._cmd_ingest_labs(args)[0]["ok"])
        step = {"state": "ready", "key": "scholion ingest-labs", "folder": self.folder,
                "command": "scholion ingest-labs --force", "force": True}
        with mock.patch.object(recompute, "plan", return_value={"steps": [step], "ready": 1}):
            res, show = cli._cmd_recompute(Namespace(since=None))
            self.assertEqual(step["lab_preview"], {"new": 1})
            self.assertTrue(show(res))
        self.assertEqual(self.snapshot(), before)
        applied = json.loads(ouroboros_tools._h_ingest_labs(ctx, self.folder, force=True,
                                                           approve=answer["approval_token"]))
        self.assertEqual(applied["points_added"], 1)
        self.assertEqual(self.series()[0]["value"], 31)

    def test_archive_explains_bad_unit_and_legacy_series(self):
        from tests.test_pdf_archive_requires_its_reviewed_boundaries import form
        self.csv.unlink()
        (self.forms / "rows.pdf").write_bytes(b"synthetic extraction")
        for unit in ("index", "nmol/L"):
            marker = {"unit": "{index}", "series": [{"date": "2021-03-01", "value": 2.1}]}
            (self.profile / "labs.json").write_text(json.dumps({"markers": {"t3_reverse": marker}}), encoding="utf-8")
            core.reset_cache()
            text = form(extra="Reverse T3 0.3 " + unit + " 0.1 - 0.6\n")
            before = self.snapshot()
            with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                    mock.patch.object(ingest_labs, "_read_any", return_value=text):
                plan = lab_archive.run(self.folder)
                self.assertIsNone(plan["approval_token"], plan)
                self.assertTrue(plan["not_ingested"])
                self.assertTrue(fmt.ingest_labs_report(plan))
                preview = self.preview()
                self.assertTrue(preview["not_ingested"])
                self.assertEqual(self.snapshot(), before)

    def test_same_report_refinements_are_held_without_renaming_old_series(self):
        self.csv.unlink()
        pdf = self.forms / "panel.pdf"
        pdf.write_bytes(b"synthetic extraction")
        contexts = {"ingest_method": {"path": str(pdf.resolve()), "priority": 1}}
        cases = [
            ("iron_blood", "Железо (Fe)", 780, "мкг/л", "ug/L"),
            ("magnesium_blood", "Магний (Mg)", 24, "мг/л", "mg/L"),
            ("calcium_blood", "Кальций (Ca)", 95, "мг/л", "mg/L"),
            ("zinc", "Цинк (Zn)", 900, "мкг/л", "ug/L"),
            ("vitamin_d", "25-гидрокси-витамин D3", 40, "нг/мл", "ng/mL")]
        rows = [HEADER]
        for key, label, value, printed, unit in cases:
            result = store.add_lab_point(key, "2020-03-04T08:15", value, unit=unit,
                                         date_source="form", reference_context=contexts, from_import=True)
            self.assertTrue(result["ok"], result)
            rows.append([label, str(value), printed, ""])
        form = report((DRAW, [rows]))
        before = self.snapshot()["labs.json"]
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=form):
            for plan in (self.preview(force=True), ingest_labs.ingest(self.folder, force=True)):
                self.assertEqual(len(plan["not_ingested"]), 5, plan)
                self.assertTrue(all(r["reason"] == "point_refused" for r in plan["not_ingested"]))
                self.assertEqual(plan["points_added"], 0)
            self.assertFalse(lab_archive.run(self.folder)["approval_token"])
        self.assertEqual(before, self.snapshot()["labs.json"])

    def test_whole_blood_and_serum_remain_separate(self):
        old = {"specimen": "whole_blood", "ingest_method": {"path": "old.pdf"}}
        new = {"specimen": "serum", "source_record": {"material": "сыворотка"},
               "ingest_method": {"path": "current.pdf"}}
        for key, ctx in (("iron_blood", old), ("iron_serum_mass", new)):
            result = store.add_lab_point(key, "2020-03-04", 720, unit="ug/L", date_source="form",
                                         reference_context=ctx, from_import=True)
            self.assertTrue(result["ok"], result)
        self.assertEqual(set(core.labs()["markers"]), {"iron_blood", "iron_serum_mass"})

    def test_review_matches_only_the_relevant_draw_and_source(self):
        from scholion.lab_changes import review_identity
        data = {"iron_blood": {"series": [{"date": "2020-03-04T08:13", "value": 500}], "unit": "ug/L"}}
        incoming = {"value": 500, "unit": "ug/L", "censored": None}
        ctx = {"source_record": {"pages": [2]}, "specimen": "serum"}
        def check(stamp="2020-03-04"):
            return review_identity(data, "iron_serum_mass", stamp, incoming, ctx)
        self.assertEqual(check(), "iron_blood")
        self.assertIsNone(check("2020-03-04T10:14"))
        ctx["specimen"] = "plasma"
        self.assertIsNone(check())
        ctx.update(specimen="serum", source={"path": "second.pdf"})
        old = data["iron_blood"]["series"][0]
        old.update(source={"path": "first.pdf"})
        self.assertIsNone(check())
        old["source_record"] = {"source_sha256": "a"*64}
        ctx["_report_digest"] = "a"*64
        self.assertEqual(check(), "iron_blood")
        del ctx["_report_digest"]
        old.update(form_id="same")
        ctx["form_id"] = "same"
        self.assertEqual(check(), "iron_blood")

    def test_bounds_and_scales_survive_real_store(self):
        self.csv.unlink()
        (self.forms / "panel.pdf").write_bytes(b"synthetic extraction")
        form = report((DRAW, [[HEADER,
            ["Триглицериды", "<1,2", "ммоль/л", "до 1,70"],
            ["Фибриноген", "241", "мг/дл", "По умолчанию: 190 - 450\nII триместр 350 - 640"],
            ["Д-димер", "180", "нг/мл", "По умолчанию: до 500\nI триместр: до 750"],
            ["Раковоэмбриональный антиген (РЭА)", "2", "нг/мл", "Курящие: до 5\nНекурящие: до 3"],
            ["Холестерин ЛПВП", "1,4", "ммоль/л", "Высокий риск <1,0\nНизкий риск >1,5"],
            ["С-реактивный белок (СРБ) ультрачувствительный", "1,2", "мг/л", "Низкий риск <1\nСредний риск 1 - 3"],
            ["Индекс омега-3 (ЭПК+ДГК : ЖК)", "7", "%", "Дефицит <4\nОптимальный 8 - 12"]]]))
        store.add_lab_point("triglycerides", "2020-03-04T08:15", 1.2, unit="mmol/L",
                            ref_high=1.7, censored="<", date_source="form", from_import=True)
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=form):
            plan = self.preview(force=True)
            self.assertEqual(plan["change_counts"], {"same": 1, "new": 6}, plan)
            applied = ingest_labs.ingest(self.folder, force=True, approval=plan["approval_token"])
            self.assertEqual(applied["points_added"], 6)
            self.assertEqual(applied["points_updated"] + applied["points_unchanged"], 1)
        data = {k: m["series"][0] for k, m in core.labs()["markers"].items()}
        self.assertEqual(data["triglycerides"]["ref_high"], 1.7)
        self.assertEqual(data["triglycerides"]["censored"], "<")
        self.assertEqual(data["d_dimer"]["ref_high"], 500)
        self.assertAlmostEqual(data["fibrinogen"]["ref_low"], 1.9)
        self.assertEqual(data["fibrinogen"]["ref_high"], 4.5)
        for key in ("cea", "hdl", "crp_hs", "omega3_index"):
            self.assertTrue(data[key]["reference_withheld"])
            self.assertNotIn("ref_high", data[key])
            self.assertNotIn("ref_low", data[key])
            self.assertIn("\n", data[key]["source_record"]["reference"])

    def test_inconsistent_mchc_scale_is_held_without_adjustment(self):
        for text in ("MCHC 33,1 г/л 31 - 35", report((DRAW, [[HEADER, ["MCHC", "33,1", "г/л", "31 - 35"]]]))):
            issues = []
            _, items = ingest_labs.parse_report(text, core.lab_markers()["markers"], unit_issues=issues)
            self.assertNotIn("mchc", items)
            self.assertEqual(issues, ["mchc"])
        for text in ("MCHC 33,1 г/дл 31 - 35", "MCHC 331 г/л 310 - 350"):
            self.assertEqual(_parse(text)["mchc"]["value"], 331)

    def test_wrapped_printed_index_is_a_source_even_without_joint_components(self):
        from scholion import provenance
        self.csv.unlink()
        texts = {"index.pdf": "Индекс инсулинорезистентности\nНОМА-IR\nЕд\n2,10\n0,4 - 2,7",
                 "glucose.pdf": "Глюкоза 5,1 ммоль/л", "insulin.pdf": "Инсулин 30 мкМЕ/мл"}
        for file in texts:
            (self.forms / file).write_bytes(b"synthetic extraction")
        for key, value, unit in (("homa_ir", 2.1, "U"), ("glucose", 5.1, "mmol/L"), ("insulin", 30, "u[IU]/mL")):
            saved = store.add_lab_point(key, "2020-03-04T08:15", value, unit=unit, date_source="form", from_import=True)
            self.assertTrue(saved["ok"], saved)
        with mock.patch.object(ingest_labs, "_read_pdf", side_effect=lambda f: DRAW + "Lab report\n" * 18 + texts[f.name]):
            audit = provenance.audit(refresh=True, lab_dir=self.folder, marker="homa_ir")
        self.assertEqual(audit["points"][0]["verdict"], "form", audit)
        self.assertIn("index.pdf", audit["points"][0]["detail"])
        self.assertNotIn("homa_ir", _parse("Индекс инсулинорезистентности\nНОМА-IR\nЕд\nГлюкоза 6 ммоль/л"))

    def test_collection_time_does_not_come_from_issued_clock(self):
        markers = core.lab_markers()["markers"]
        for header, expected in (("Дата взятия: — Дата выдачи: 01.02.2020 14:50", None),
                                 ("Дата взятия: 01.02.2020 Выдано: 14:50", "2020-02-01"),
                                 ("Дата взятия: 01.02.2020 Issued 14:50", "2020-02-01"),
                                 ("Report date: 2020-02-02 14:50\nCollected: 2020-02-01 09:00", "2020-02-01T09:00"),
                                 ("Дата взятия / Collection date: 01.02.2020 08:04\nДата выдачи / Report Date: 01.02.2020 14:50", "2020-02-01T08:04")):
            text = header + "\nПЦР / PCR"
            self.assertEqual(ingest_labs.parse_report(text, markers)[0], expected)
            self.assertEqual(lab_archive._stamp(text), expected)

    def test_bilingual_completion_is_not_another_pcr_draw(self):
        text = (DRAW + "ПЦР\nИсследование на коронавирус SARS не обнаружено\n"
                "Дата выполнения анализа 04.03.2020 14:55\n"
                "Date of collection: 04.03.2020 08:15\nPCR\nTesting on coronavirus SARS not detected")
        documents = ingest_labs.lab_documents(text)
        self.assertEqual(len(documents), 1)
        self.assertEqual(ingest_labs._form_stamps(documents[0]["text"]), ["2020-03-04T08:15"])
        self.assertEqual(len(ingest_labs.parse_observations(documents[0]["text"])), 1)
        self.assertIsNone(ingest_labs.lab_documents("Дата выполнения анализа 04.03.2020 14:55\nPCR")[0]["date_hint"])
        other = text.replace("collection: 04.03.2020 08:15", "collection: 04.03.2020 11:15")
        self.assertEqual(len(ingest_labs._form_stamps(other)), 2)
        self.assertFalse(ingest_labs.parse_report(other, core.lab_markers()["markers"])[1])

    def test_one_assay_key_per_steroid_result(self):
        text = "Тестостерон 12,7 нмоль/л\nКортизол 300 нмоль/л\nПрогестерон 3,5 нмоль/л"
        keys = {"testosterone", "cortisol", "progesterone"}
        for label in ("", "Стероидный профиль\n", "Анализ антител (ИФА)\n"):
            self.assertEqual(set(_parse(label + text)), keys)
        self.assertEqual(set(_parse("Иммунохимия\n" + text)), {k + "_immuno" for k in keys})
        self.assertEqual(set(_parse(text.replace("300", "(ИХЛА) 300"))),
                         {"testosterone", "cortisol_immuno", "progesterone"})
        self.assertEqual(set(_parse("Кортизол 300 нмоль/л\nМетод: ИХЛА")), {"cortisol_immuno"})

    def test_conflicting_files_cannot_replace_the_previous_result(self):
        self.csv.unlink()
        key = "creatinine"
        stamp = "2020-03-04T08:15"
        self.assertTrue(store.add_lab_point(key, stamp, 79, unit="umol/L",
                                           date_source="form", from_import=True)["ok"])
        def one(value, reference="60 - 110"):
            return ["Креатинин", value, "мкмоль/л", reference]
        normal = report((DRAW, [[HEADER, one("80")]]))
        pair = [self.forms / "a.pdf", self.forms / "z.pdf"]
        for path in pair:
            path.write_bytes(b"synthetic extraction")
        variants = ((DRAW, [one("90")]), (DRAW, [one("80", "50 - 101")]),
                    (DRAW, [one("80"), one("90")]),
                    (DRAW.replace("№", "(cid:8470)"), [one("80"), one("90")]),
                    (DRAW.replace("№", ""), [one("80"), one("90")]))
        for heading, extra in variants:
            other = report((heading, [[HEADER, *extra]]))
            for sequence in ((normal, other), (other, normal)):
                by_file = dict(zip(pair, sequence))
                with self.subTest(extra=extra, first=sequence[0] is normal), \
                        mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                        mock.patch.object(ingest_labs, "_read_any", side_effect=lambda p: by_file[p]):
                    before = self.snapshot()["labs.json"]
                    archive = lab_archive.run(self.folder)
                    self.assertIsNone(archive["approval_token"])
                    self.assertEqual(archive["changes"], [])
                    plan = self.preview(force=True)
                    self.assertEqual(plan["changes"], [])
                    self.assertEqual(plan["would_add"], 0)
                    self.assertFalse(plan["unrecognised_rows"])
                    self.assertEqual([r["reason"] for r in plan["not_ingested"]],
                                     ["point_refused", "point_refused"])
                    for forced in (True, False):
                        result = ingest_labs.ingest(self.folder, force=forced)
                        self.assertEqual(result["points_added"], 0)
                        refused = [v for v in result["not_ingested"] if v.get("marker") == key]
                        self.assertEqual({v["file"] for v in refused}, {"a.pdf", "z.pdf"}, result)
                        self.assertEqual(self.snapshot()["labs.json"], before)

    def test_collisions_keep_unrelated_results_and_recover_after_removal(self):
        second = self.forms / "second.csv"
        second.write_text(STAMPED.replace(",31,", ",32,") + STAMPED.splitlines()[1].replace(
            "08:22", "09:22") + "\n", encoding="utf-8")
        plan = self.preview()
        self.assertEqual(plan["change_counts"], {"new": 1})
        self.assertEqual(plan["changes"][0]["date"], "2018-05-22T09:22")
        result = ingest_labs.ingest(self.folder, approval=plan["approval_token"])
        self.assertEqual(result["points_added"], 1)
        self.assertEqual(len(result["repeats"]), 0)
        self.assertEqual(len(result["not_ingested"]), 2)
        second.unlink()
        self.assertEqual(ingest_labs.ingest(self.folder)["points_added"], 1)
        self.assertEqual(len(self.series()), 2)

    def test_identical_files_deduplicate_and_an_incremental_mismatch_is_held(self):
        second = self.forms / "repeat.csv"
        second.write_text(STAMPED, encoding="utf-8")
        self.assertEqual(ingest_labs.ingest(self.folder)["points_added"], 1)
        third = self.forms / "third.csv"
        third.write_text(STAMPED.replace(",31,", ",51,"), encoding="utf-8")
        result = ingest_labs.ingest(self.folder)
        self.assertEqual(result["points_added"], 0, result)
        self.assertTrue(result["not_ingested"])
        self.assertEqual(self.series()[0]["value"], 31)


class TestComparisonSafety(_Profile):
    stamp = TestCitedReports.stamp
    def setUp(self):
        super().setUp()
        import hashlib
        self.pdf = self.forms / "witness.pdf"
        self.pdf.write_bytes(b"synthetic A")
        self.link = {"path": str(self.pdf), "source_sha256": hashlib.sha256(self.pdf.read_bytes()).hexdigest(),
                     "pages": [1]}
        self.markers = core.lab_markers()["markers"]

    def test_fraction_digits_are_never_total_vitamin_d(self):
        d2 = "25-гидрокси-витамин D2 < 0,7 Обычный уровень: до 3,0 нг/мл"
        total = "25-гидрокси-витамин D 38 нг/мл"
        self.assertEqual(list(_parse(d2)), ["vitamin_d2"])
        for d3 in ("25-гидрокси-витамин D3 35 нг/мл", "25-OH-витамин D3 (ВЭЖХ-МС)\n35 нг/мл"):
            for extra in ("", total):
                values = _parse("\n".join((d3, d2, extra)))
                expected = {"vitamin_d2": .7, "vitamin_d3_25oh": 35}
                if extra:
                    expected["vitamin_d"] = 38
                self.assertEqual({k: p["value"] for k, p in values.items()}, expected)
                self.assertEqual(values["vitamin_d2"]["censored"], "<")
        for label in ("25-гидрокси-витамин D3", "25-OH-витамин D3 (ВЭЖХ-МС)"):
            table = report((DRAW, [[HEADER, ["25-гидрокси-витамин D2", "<0,7", "нг/мл", ""],
                                    [label, "35", "нг/мл", ""]]]))
            self.assertEqual(set(ingest_labs.parse_report(table, self.markers)[1]), {"vitamin_d2", "vitamin_d3_25oh"})

    def test_old_d3_is_held_even_when_the_new_report_is_plain_text(self):
        store.add_lab_point("vitamin_d", self.stamp, 35, unit="ng/mL", date_source="form", from_import=True,
                            reference_context={"source_record": self.link})
        path = self.profile / "labs.json"
        before = path.read_bytes()
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=DRAW+"25-гидрокси-витамин D3 35 нг/мл"):
            for dry in (True, False):
                plan = ingest_labs.ingest(str(self.forms), force=True, dry_run=dry)
                self.assertTrue(plan["not_ingested"])
                self.assertEqual(path.read_bytes(), before)
        from scholion import reconcile
        line = DRAW + "Synthetic lab report. " * 7 + "\n25-OH-витамин D3 (ВЭЖХ-МС)\n35 нг/мл"
        with mock.patch.object(ingest_labs, "_read_pdf", return_value=line):
            check = reconcile.reconcile(str(self.forms))
        self.assertFalse(check["missing"])
        entry, = check["review_identity"]
        self.assertEqual(entry["prior"], "vitamin_d")
        self.assertIn(entry["detail"], reconcile.selfcheck_summary(check))
        self.assertIn(entry["detail"], fmt.reconcile_report(check))
        self.assertEqual(path.read_bytes(), before)

    def test_conditioned_and_child_limits_do_not_become_a_corridor(self):
        from scholion.engine.corridor import point_corridor
        for group in ("Ребёнок 1–2 года", "Ребенок 1 г - 2 г", "Новорожденные", "Мужчины/Женщины"):
            limits = f"Взрослые — покой до 0,5\n{group} 0,1–2,1\nВзрослые — ходьба до 0,9"
            text = f"Взрослые — покой до 0,5\nАльдостерон <0,2 {group} 0,1–2,1 нмоль/л\nВзрослые — ходьба до 0,9"
            table = report((DRAW, [[HEADER, ["Альдостерон", "<0,2", "нмоль/л", limits]]]))
            for row in (_parse(text), ingest_labs.parse_report(table, self.markers)[1]):
                point = row["aldosterone"]
                self.assertEqual((point["value"], point["censored"]), (.2, "<"))
                self.assertTrue(point["reference_withheld"])
                self.assertIsNone(point["ref_high"])
            old = {"date": self.stamp, "value": .2, "censored": "<", "ref_low": .1, "ref_high": 2.1,
                   "source_record": self.link}
            corridor = point_corridor("aldosterone", {"unit": "nmol/L", "ref_high": 1}, old)
            self.assertIsNone(corridor["ref_origin"])
            self.assertIsNone(corridor["ref_high"])

    def test_source_check_reaches_the_lab_view_without_mutating_the_profile(self):
        from scholion import engine, reconcile
        old = {"date": self.stamp, "value": 12, "ref_low": 9, "ref_high": 17, "source_record": self.link}
        marker = {"name": "PDW", "unit": "fL", "ref_high": 17, "series": [{"date": "2019-10", "value": 10}, old]}
        path = self.profile / "labs.json"
        path.write_text(json.dumps({"markers": {"pdw": marker}}), encoding="utf-8")
        before = path.read_bytes()
        from scholion import lab_review
        self.assertEqual(lab_review.reason("pdw", marker, old), "refresh")
        line = "Гетерогенность тромбоцитов по объему (PDW) 12 %"
        with mock.patch.object(ingest_labs, "_read_pdf", return_value=DRAW + line):
            self.assertTrue(reconcile.reconcile(str(self.forms))["ok"])
        self.assertEqual(lab_review.reason("pdw", marker, {**old, "censored": "<"}), "refresh")
        self.assertEqual(lab_review.reason("pdw", {**marker, "unit": "%"}, old), "unit")
        data = engine.analyze_labs(["pdw"])
        row = data["markers"][0]
        self.assertEqual((row["comparison_issue"], row["flag"], row["ref_origin"]), ("file_only", "norange", None))
        self.assertIsNone(row["trend"])
        self.assertIn(row["review_notes"][0], fmt.labs_report(data, include_history=True))
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse(_parse(line + " fL"))
        from scholion.engine.corridor import point_corridor
        self.assertIsNone(point_corridor("pdw", {"unit": "%", "ref_high": 17}, old)["ref_origin"])

    def test_method_and_conflicts(self):
        from scholion import lab_review
        from scholion.engine.labs import _trend
        points = []
        for n, (suffix, method) in enumerate(((" – креатинин", " cr"), (" – цистатин С, креатинин", " cr-cys"),
                                              (" – цистатин C", " cys"), ("", ""))):
            row = _parse("СКФ (CKD-EPI" + suffix + ") 93 мл/мин/1.73 м²")["egfr_ckdepi"]
            self.assertEqual(row["method"], "CKD-EPI" + method)
            points.append({**row, "date": f"2020-04-0{n+1}"})
        result = lab_review.project("egfr_ckdepi", {"series": points})
        self.assertIsNone(_trend(result["series"]))
        self.assertTrue(result["review_notes"])
        prefix = DRAW + "Креатинин 84 мкмоль/л\nФерритин 31 мкг/л\n"
        for value in (84, 85):
            conflicts = set()
            _, results = ingest_labs.parse_report(prefix + f"Креатинин {value} мкмоль/л", self.markers,
                                                  conflicts=conflicts)
            self.assertEqual(results["creatinine"]["value"], 84)
            choices = results["creatinine"].get("source_record", {}).get("ordered_results", [])
            self.assertEqual([r["result"] for r in choices], ["84", "85"] if value == 85 else [])
            self.assertNotIn("creatinine", conflicts)
            self.assertIn("ferritin", results)

    def test_comparison_checks_keep_value_and_reference_separate(self):
        from scholion import lab_review
        self.assertEqual(lab_review.reason("aldosterone", {}, {"date_source": "form"}), "reference")
        self.assertEqual(lab_review.reason("pdw", {"unit": "fL"}, {"source_record": {"unit": "%"}}), "unit")
        self.assertEqual(lab_review.reason("pdw", {"unit": "fL"}, {"reference_withheld": True}), "reference")
        self.assertIsNone(lab_review.reason("ferritin", {"unit": "ug/L"}, {"source_record": {"unit": "ng/mL"}}))
        for key, stored, printed in (("ferritin", "нг/мл", "мкг/л"), ("aptt", "сек", "сек."),
                                     ("homa_ir", "ед", "Ед"), ("ag_ratio", "Ед", "отн. ед."),
                                     ("thyroid_iti", "индекс", "индекс значения"),
                                     ("thyroid_ippk", "индекс", "индекс значения")):
            self.assertIsNone(lab_review.reason(key, {"unit": stored}, {"source_record": {"unit": printed}}), key)
        point = {"date": self.stamp, "value": 44, "ref_high": 52, "source_record": self.link}
        validator = mock.Mock()
        validator.check.side_effect = [None, {"value": 44, "ref_high": 50}]
        digest = lab_review.token("ferritin", "ug/L", point)
        rows = {"ferritin": {"unit": "ug/L", "series": [{}, {"date": "2018", "value": 57}, point]}}
        checks = lab_review.index(validator, rows)
        self.assertEqual(checks[digest]["reason"], "reference")
        self.assertEqual(len(checks), 1)
        self.assertTrue(lab_review.project("ferritin", {"series": [point]})["review_notes"])

    def test_mixed_units_and_false_renal_components(self):
        from scholion import lab_review
        for key, unit, other in (("pdw", "fL", "%"), ("rheumatoid_factor", "[IU]/mL", "Ед/мл"),
                                 ("cortisol_saliva", "ng/mL", "нмоль/л"), ("hbs_ab", "[IU]/mL", "мМЕ/мл")):
            point = {"date": self.stamp, "value": 17, "source_record": {"unit": other}}
            self.assertEqual(lab_review.reason(key, {"unit": unit}, point), "unit", key)
        results = _parse("СКФ (CKD-EPI – креатинин) 90 мл/мин/1.73 м²")
        self.assertEqual(set(results), {"egfr_ckdepi"})

    def test_conflicting_plain_rows_stop_archive_approval(self):
        from tests.test_pdf_archive_requires_its_reviewed_boundaries import form
        text = form(extra="Креатинин 91 мкмоль/л 60 - 110\nФерритин 31 мкг/л\n")
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=text):
            plan = lab_archive.run(str(self.forms))
        self.assertIsNone(plan["approval_token"])
        self.assertTrue(any(r["reason"] == "conflicting_observations" for r in plan["not_ingested"]))

    def test_scale_conversion_needs_the_verified_value(self):
        from scholion import lab_review
        point = {"date": self.stamp, "value": 5, "source_record": {"unit": "mg/dL"}}
        marker = {"unit": "mmol/L", "series": [point]}
        projected = lab_review.project("glucose", marker)
        self.assertEqual(lab_review.reason("glucose", projected, projected["series"][0]), "unit")
        self.assertNotIn("comparison_issue", point)

    def test_repeat_replaces_old_interval_with_printed_grade_and_morning_range(self):
        from scholion import engine
        for key, value, unit, lo, hi in (("ana_screen", .62, "{index}", 1, 1.2),
                                         ("cortisol", 145, "nmol/L", 64, 327)):
            self.assertTrue(store.add_lab_point(key, self.stamp, value, unit=unit,
                ref_low=lo, ref_high=hi, date_source="form", from_import=True)["ok"])
        for negative, positive in (("отрицательный", "положительный"), ("не обнаружено", "обнаружено")):
            text = (DRAW + "До полудня: 171 - 536\nКортизол 145 нмоль/л\nПосле полудня: 64 - 327\n"
                    "Антитела к ядерным антигенам (ANA-screen) 0,62 отрицательный\n"
                    f"<1 {negative}\n1-1,2 сомнительно\n>1,2 {positive}\n")
            with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                    mock.patch.object(ingest_labs, "_read_any", return_value=text):
                for _ in range(2):
                    ingest_labs.ingest(str(self.forms), force=True)
                    rows = {r["key"]: r for r in engine.analyze_labs()["markers"]}
                    ana = rows["ana_screen"]
                    self.assertEqual((ana["reference_grade"], ana["ref_origin"], ana["ref_high"]),
                                     (negative, None, None))
                    self.assertEqual(len(ana["series"]), 1)
                    self.assertEqual(len(ana["reference_table"]), 3)
                    self.assertEqual((rows["cortisol"]["ref_low"], rows["cortisol"]["ref_high"]), (171, 536))

    def test_next_assay_cannot_replace_limits_or_supply_a_comment(self):
        scale = "< 40 - не обнаружено; >40 - обнаружено\n"
        text = (DRAW + "Биоматериал: Сыворотка\n"
                "Ферритин 31 мкг/л 13 - 150\n" + scale +
                "Антитела к митохондриям 3,1 Ед/мл 0 - 10\n" + scale +
                "Антитела к нуклеосомам 1,1 Ед/мл\n"
                "Антитела к возбудителю столбняка (Clostridium tetani) 0,08 МЕ/мл см. комментарий\n"
                "<0.12 - отрицательно, иммунитет к\nвирусу кори не выявлен,\n"
                "Антитела к вирусу кори lgG, Measles virus IgG 0,75 МЕ/мл\n")

        def verify(rows):
            for key, lo, hi in (("ferritin", 13, 150), ("ana_ama_m2", 0, 10), ("tetanus_igg", None, None)):
                point = rows[key]
                self.assertEqual((point.get("ref_low"), point.get("ref_high")), (lo, hi))
                self.assertFalse(point.get("reference_grade"))
                self.assertFalse(point.get("reference_table"))
            self.assertTrue(rows["tetanus_igg"]["reference_withheld"])

        for audit in (False, True):
            verify(ingest_labs.parse_report(text, self.markers, audit_rows=audit)[1])
        with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                mock.patch.object(ingest_labs, "_read_any", return_value=text):
            for _ in range(2):
                ingest_labs.ingest(str(self.forms), force=True)
                markers = json.loads((self.profile / "labs.json").read_text(encoding="utf-8"))["markers"]
                self.assertTrue(all(len(m["series"]) == 1 for m in markers.values()))
                verify({key: m["series"][0] for key, m in markers.items()})

    def test_inclusive_scale_boundaries_and_disagreeing_continuations(self):
        from scholion.reference_tables import printed_context
        malformed = printed_context("<=2.59-3.34- оптимальный", [], self.stamp, 1, text_key="hdl")
        self.assertIsNone(malformed["reference_grade"])
        self.assertEqual(malformed["reference_table"], [])
        for sign, field in (("<=", "ref_high"), (">=", "ref_low")):
            grid = report((DRAW, [[HEADER, ["Ферритин", "31", "мкг/л", sign + "40"]]]))
            for source in (grid, DRAW + "Ферритин 31 мкг/л " + sign + "40"):
                row = ingest_labs.parse_report(source, self.markers)[1]["ferritin"]
                self.assertEqual(row[field], 40)
        for sign, other, label in (("<=", ">", "отрицательно"), ("<", ">=", "положительно")):
            bands = f"{sign}1 отрицательно; {other}1 положительно"
            for rest, lines, key in ((bands, [], "ana_screen"), ("", [bands], None)):
                context = printed_context(rest, lines, self.stamp, 1, text_key=key)
                self.assertEqual(context["reference_grade"], label)
                self.assertEqual([r["relation"] for r in context["reference_table"]], [sign, other])
        for rest, key in (("отрицательный", "ana_screen"), ("", "ferritin"), ("", "vitamin_d")):
            context = printed_context(rest, ["<1 отрицательно", ">1 положительно"], self.stamp,
                                      2, text_key=key)
            self.assertFalse(context.get("reference_grade"))
            self.assertFalse(context.get("reference_table"))

    def test_detached_limits_between_two_results_are_not_owned_by_the_first(self):
        prefix = DRAW + "Ферритин 31 мкг/л\n"
        suffix = "\nАнтитела к нуклеосомам 1,1 Ед/мл\n"
        with mock.patch.object(ingest_labs, "_owner", return_value=("male", 40)):
            for block in ("1 - 4", "Мужчины: 1 - 4"):
                for audit in (True, False):
                    rows = ingest_labs.parse_report(prefix + block + suffix, self.markers, audit_rows=audit)[1]
                    self.assertTrue(rows["ferritin"]["reference_withheld"])
                    self.assertIsNone(rows["ferritin"]["ref_low"])
                    self.assertIsNone(rows["ferritin"]["ref_high"])
            for block in ("Референсные значения:\nМужчины: 13 - 150" + suffix, "13 - 150"):
                row = ingest_labs.parse_report(prefix + block, self.markers)[1]["ferritin"]
                self.assertEqual((row["ref_low"], row["ref_high"]), (13, 150))

    def test_timed_intervals_on_above_and_below_the_result(self):
        morning, afternoon = "До полудня: 120 - 450", "После полудня: 30 - 99"
        layouts = [
            ("cortisol", f"Кортизол 145 {morning} нмоль/л\n{afternoon}"),
            ("cortisol_immuno", f"{morning}\nКортизол 145 нмоль/л\n{afternoon}"),
            ("cortisone", f"Кортизон 55 Взрослые нмоль/л\n{morning}\n{afternoon}"),
            ("corticosterone", f"Кортикостерон 5 Взрослые нмоль/л\n{morning}\n{afternoon}"),
        ]
        for key, layout in layouts:
            for time, bounds in (("08:15", (120, 450)), ("16:00", (30, 99)), ("", (None, None))):
                for audit in (True, False):
                    text = DRAW.replace("08:15", time) + layout
                    source = "(Ответ ИХЛА)" if key.endswith("_immuno") else ""
                    row = ingest_labs.parse_report(text, self.markers, source=source, audit_rows=audit)[1][key]
                    self.assertEqual((row["ref_low"], row["ref_high"]), bounds, (layout, time, audit))
                    self.assertEqual(bool(row.get("reference_withheld")), not time)
        row = ingest_labs.parse_report(DRAW + "Ферритин 31 мкг/л " + morning, self.markers)[1]["ferritin"]
        self.assertTrue(row["reference_withheld"])

    def test_interval_inside_the_same_numbered_name(self):
        for key, name, suffix in (("aa_aaba", "Альфа-аминомасляная", "кислота (aAba)"),
                                  ("aa_gaba", "Гамма-аминомасляная", "кислота (gABA)")):
            for audit in (True, False):
                for ending, low in ((suffix, 10), ("кислота (other)", None)):
                    text = (DRAW + f"2. {name} 22,4 мкмоль/л\n10 - 30\n{ending}\n"
                            "3. Аспарагин (Asn) 50,0 20 - 90 мкмоль/л")
                    rows = ingest_labs.parse_report(text, self.markers, audit_rows=audit)[1]
                    self.assertEqual(rows[key]["ref_low"], low)
                    self.assertEqual(rows["aa_asparagine"]["ref_low"], 20)
        text = (DRAW.replace("Сыворотка крови", "Моча") + "Органические кислоты\n"
                "7. 2-Гидрокси-3-метилбутановая кислота 1,42 повышено\n0,02 - 0,32\n"
                "(2-гидроксиизовалериановая кислота)\n8. 3-Метилкротонилглицин 0,2 0,1 - 0,6")
        row = ingest_labs.parse_report(text, self.markers)[1]["oa_2hydroxyisovaleric"]
        self.assertEqual((row["ref_low"], row["ref_high"]), (.02, .32))

    def test_inclusive_sign_survives_parsing_replay_and_comparison(self):
        from scholion.engine import labs
        for raw, sign, value in (("<=", "<=", 4), ("≤", "<=", 4), (">=", ">=", 20), ("≥", ">=", 20)):
            result = raw + str(value)
            text = DRAW + f"Ферритин {result} мкг/л 4 - 20"
            grid = report((DRAW, [[HEADER, ["Ферритин", result, "мкг/л", "4 - 20"]]]))
            for source in (text, grid):
                for audit in (True, False):
                    point = ingest_labs.parse_report(source, self.markers, audit_rows=audit)[1]["ferritin"]
                    self.assertEqual((point["value"], point["censored"]), (value, sign))
            csv = f"Date,Test,Value,Unit\n2026-03-04,Ferritin,{result},ug/L"
            self.assertEqual(ingest_labs.parse_table(csv, self.markers)["points"][0]["censored"], sign)
            with mock.patch.object(ingest_labs, "_ensure_extractor", return_value="synthetic"), \
                    mock.patch.object(ingest_labs, "_read_any", side_effect=[text, grid]):
                from scholion import reconcile
                for source in (text, grid):
                    ingest_labs.ingest(str(self.forms), force=True)
                    with mock.patch.object(ingest_labs, "_read_pdf", return_value=source):
                        self.assertTrue(reconcile.reconcile(str(self.forms))["ok"])
                    row, = labs.analyze_labs(["ferritin"])["markers"]
                    self.assertEqual(len(row["series"]), 1)
                    self.assertEqual((row["value"], row["censored"], row["flag"]), (value, sign, "norange"))
                    self.assertEqual((row["ref_low"], row["ref_high"]), (4, 20))

    def test_bounds_need_an_unambiguous_side_in_labs_and_targets(self):
        from scholion.engine import labs, targets, system_panels
        bounds = {"ref_low": 2, "ref_high": 8}
        for sign, value, flag in (("<", 2, "low"), (">", 8, "high"), ("<=", 2, "norange"),
                                  (">=", 8, "norange"), ("<", 4, "norange"), (">", 6, "norange"),
                                  ("<", 10, "norange"), (">", 1, "norange"), ("?", 10, "norange")):
            self.assertEqual(labs._flag_value(bounds, value, sign), flag)
        self.assertEqual(labs._flag_value({"ref_high": 8}, 4, "<"), "ok")
        self.assertEqual(labs._flag_value({"ref_low": 2}, 6, ">"), "ok")
        self.assertTrue(store.add_lab_point("ferritin", self.stamp, 10, unit="ug/L", censored="<", **bounds)["ok"])
        with mock.patch.object(core, "clinician_targets_by_marker", return_value={"ferritin": {"high": 8}}):
            data = labs.analyze_labs(["ferritin"])
            row, = data["markers"]
            self.assertEqual((row["censored"], row["value"], row["ref_low"], row["ref_high"]), ("<", 10, 2, 8))
            self.assertEqual((row["flag"], row["abnormal"], row["outside_target"]), ("norange", False, None))
            self.assertIn(row["review_notes"][0], fmt.labs_report(data, include_history=True))
            panel = system_panels._target_layer({"markers": ["ferritin"]}, {"ferritin": row})
            for item in (targets.clinician_targets_view()["targets"][0], panel["rows"][0]):
                self.assertIsNone(item["outside_target"])
                self.assertIsNone(item["in_corridor"])
                self.assertEqual(item["current"]["censored"], "<")

    def test_source_index_is_bound_to_demographics_and_reference_fields(self):
        from scholion import lab_review, reconcile
        from scholion.engine.corridor import point_corridor
        point = {"date": self.stamp, "value": 31, "ref_low": 13, "ref_high": 150, "source_record": self.link}
        marker = {"name": "Ferritin", "unit": "ug/L", "series": [point]}
        (self.profile / "labs.json").write_text(json.dumps({"markers": {"ferritin": marker}}), encoding="utf-8")
        text = DRAW + "Synthetic report. "*10 + "\nФерритин 31 мкг/л 13 - 150\n"
        for sex, birth in (("female", "2002-03-05"), ("male", "2002-03-05"), ("male", "2002-03-04")):
            (self.profile / "metrics.json").write_text(json.dumps({"profile": {
                "sex": sex, "birth_date": birth}}), encoding="utf-8")
            self.assertEqual(lab_review.reason("ferritin", marker, point), "refresh")
            self.assertIsNone(point_corridor("ferritin", marker, point)["ref_origin"])
            with mock.patch.object(ingest_labs, "_read_pdf", return_value=text):
                reconcile.reconcile(str(self.forms))
            self.assertEqual(point_corridor("ferritin", marker, point)["ref_origin"], "form")
            for field in ("reference_grade", "reference_table", "reference_withheld"):
                self.assertEqual(lab_review.reason("ferritin", marker, {**point, field: True}), "refresh")
            with mock.patch.object(core, "lab_markers", return_value={"markers": {"test": {
                    "ref_low": 1, "ref_age": {"min": 18}, "ref_sex": "any"}}}):
                self.assertEqual(point_corridor("test", {}, {"date": self.stamp})["ref_age_other"],
                                 birth == "2002-03-05")
