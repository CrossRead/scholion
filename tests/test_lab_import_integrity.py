"""Synthetic regressions for reading laboratory tables and checking derived results."""
from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from scholion import core, lab_pdf_tables as tables, provenance
from tests.test_ingest_reads_a_table import TableCase
from tests.test_lab_pdf_tables import DRAW, HEADER, report


class TestProvenanceScope(unittest.TestCase):
    stamp = "2030-03-11T07:10"

    def audit(self, components, coverage=None, index="homa_ir", value=2):
        data = {**components, index: [{"value": value, "date": self.stamp}]}
        labs = {"markers": {k: {"series": v} for k, v in data.items()}}
        with patch.object(core, "labs", return_value=labs), patch.object(
                provenance, "_load_coverage", return_value=coverage or {"unrelated": {}}):
            return provenance.audit(marker=index)["points"][0]

    def test_components_are_selected_by_draw_in_both_orders(self):
        rows = [{"date": self.stamp, "value": 9}, {"date": "2030-03-11T07:15", "value": 27}]
        for insulin in [rows, rows[::-1]]:
            point = self.audit({"glucose": [{"date": self.stamp, "value": 5}], "insulin": insulin})
            self.assertEqual(point["verdict"], "derived_ok")

    def test_no_splicing_a_day_across_draws_or_limits(self):
        for other in ({"date": "2030-03-11T07:15", "value": 27},
                      {"date": self.stamp, "value": 27, "censored": "<"},
                      {"date": self.stamp, "value": 27, "sample_id": "other"}):
            point = self.audit({"glucose": [{"date": self.stamp, "value": 5, "sample_id": "one"}],
                                "insulin": [other]})
            self.assertNotIn(point["verdict"], ("derived_bad", "derived_ok"))

    def test_same_time_different_panels(self):
        def src(name, value):
            return {"2030-03": {"sources": [{"file": name, "draw_date": self.stamp, "value": value}]}}
        comp = {"albumin": [{"date": self.stamp, "value": 40}],
                "total_protein": [{"date": self.stamp, "value": 60}]}
        cov = {"ag_ratio": src("fractions.pdf", 1.4), "albumin": src("panel.pdf", 40),
               "total_protein": src("panel.pdf", 60)}
        self.assertEqual(self.audit(comp, cov, "ag_ratio", 1.4)["verdict"], "form")
        cov["ag_ratio"] = src("panel.pdf", 1.4)
        self.assertEqual(self.audit(comp, cov, "ag_ratio", 1.4)["verdict"], "derived_bad")

    def test_zero_denominator_is_not_a_defect_or_an_exception(self):
        comp = {"albumin": [{"date": self.stamp, "value": 20}],
                "total_protein": [{"date": self.stamp, "value": 20}]}
        point = self.audit(comp, index="ag_ratio")
        self.assertIn("derived", point)
        self.assertNotEqual(point["verdict"], "derived_bad")

    def test_amino_acid_indices_share_a_panel(self):
        for key, expected in (("aa_fischer_ratio", 1.5), ("aa_ratio_trp_lnaa", .2)):
            comp = {n: [{"date": self.stamp, "value": 1}] for n in provenance.DERIVED[key]["needs"]}
            self.assertEqual(self.audit(comp, index=key, value=expected)["verdict"], "derived_ok")

    def test_missing_index_cannot_identify_the_entry_channel(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, patch.object(core, "profile_dir", return_value=Path(folder)), \
                patch("scholion.reconcile.reconcile", return_value={"ok": False}):
            self.assertEqual(provenance._load_coverage(False, None), {})


class TestStrictTableInput(unittest.TestCase):
    def test_aliases_keep_units_and_references(self):
        rows = [["Аполипопротеин В", "90", "мг/дл", "50 - 120"],
                ["Аполипопротеин А1", "130", "мг/дл", ""],
                ["С-реактивный белок (СРБ)\nультрачувствительный", "0,6", "мг/л", ""],
                ["С-реактивный белок (СРБ)", "1,5", "мг/л", ""]]
        panel = report((DRAW, [[HEADER, *rows]]))
        values = tables.measurements(panel, core.lab_markers()["markers"])
        self.assertAlmostEqual(values["apob"]["value"], .9)
        self.assertAlmostEqual(values["apob"]["ref_high"], 1.2)
        self.assertAlmostEqual(values["apoa1"]["value"], 1.3)
        self.assertEqual(values["crp_hs"]["value"], .6)
        self.assertEqual(values["crp"]["value"], 1.5)
        rows[0][2] = "ммоль/л"
        self.assertNotIn("apob", tables.measurements(report((DRAW, [[HEADER, *rows]])),
                                                     core.lab_markers()["markers"]))

    def test_borderless_result_requires_verified_column(self):
        header = "Показатель Результат Ед. изм. Нормы"
        line = "Тиреотропный гормон (ТТГ) 2,51 мкМЕ/мл 0,40 - 4,25"
        for x, expected in [(131, True), (185, False)]:
            page = Mock()
            page.extract_tables.return_value = []
            words = []
            for top, row, coords in [(10, header, [10, 125, 175, 193, 230]),
                                     (25, line, [10, 60, 92, x, 175, 230, 257, 278])]:
                for label, left in zip(row.split(), coords):
                    words.append(dict(text=label, x0=left, x1=left + (40 if left == 125 else 15), top=top))
            page.extract_words.return_value = words
            panel = tables.read([page], [DRAW + header + "\n" + line])
            got = tables.measurements(panel, core.lab_markers()["markers"])
            self.assertEqual("tsh" in got, expected)
            if expected:
                self.assertEqual(got["tsh"]["value"], 2.51)
                self.assertEqual(got["tsh"]["ref_low"], .4)
            else:
                self.assertTrue(panel.unknown)
        page.extract_words.return_value = words + [dict(words[1], top=50)]
        self.assertFalse(list(tables._borderless_panel(page, 1, "")))
        page.extract_words.return_value = words[1:]
        self.assertFalse(list(tables._borderless_panel(page, 1, "")))
        page.extract_words.return_value = words[:5] + [dict(words[0], top=19)] + [
            dict(words[0], text=DRAW.splitlines()[-1].split()[0], top=22)] + words[5:]
        self.assertFalse(list(tables._borderless_panel(page, 1, "")))


class TestAmbiguousInput(TableCase):
    def test_first_row_is_visible_with_its_alternatives_and_no_flag(self):
        from scholion import format_labs, ingest_labs, lab_review
        label, unit = core._read_knowledge_raw("lab_blood_tables.json")["markers"]["creatinine"]["aliases"][0]
        rows = [[label, "93", unit, "52 - 110"], [label, "81", unit, "54 - 108"]]
        header = DRAW + "Ф.И.О.: Тестов Иван Петрович\nДата рождения: 01.01.1980\nДата выдачи анализа: "
        docs = [report((header+"05.03.2020\n", [[HEADER, rows[1]]])),
                report((header+"06.03.2020\n", [[HEADER, *rows]]))]
        for name in ("a.pdf", "b.pdf"):
            (self.forms / name).write_bytes(name.encode())
        with patch.object(ingest_labs, "_ensure_extractor", return_value="fixture"), \
                patch.object(ingest_labs, "_read_any", side_effect=lambda path: docs[int(path.name == "b.pdf")]):
            plan = ingest_labs.ingest(str(self.forms), force=True, dry_run=True)
            self.assertTrue(plan["approval_token"])
            self.assertFalse((self.profile / "labs.json").exists())
            for preview in (plan, {**plan, "preview": True}):
                message = format_labs.ingest_labs_report(preview)
                self.assertIn("52 - 110", message)
                self.assertIn("54 - 108", message)
            result = ingest_labs.ingest(str(self.forms), force=True, approval=plan["approval_token"])
            self.assertEqual(result["points_added"], 1)
            again = ingest_labs.ingest(str(self.forms), force=True, dry_run=True)
            self.assertEqual([x["state"] for x in again["changes"]], ["same"])
            self.run_ingest()
        marker = core.labs()["markers"]["creatinine"]
        point, = marker["series"]
        self.assertEqual(point["value"], 93)
        choices = point["source_record"]["ordered_results"]
        self.assertEqual([x["result"] for x in choices], ["93", "81"])
        projected = lab_review.project("creatinine", marker)
        note, = projected["review_notes"]
        self.assertIn("93", note)
        self.assertIn("81", note)
        self.assertEqual(projected["series"][0]["comparison_issue"], "conflict")
        self.assertIsNone(projected["series"][0]["ref_high"])

    def test_order_is_print_order_and_never_resolves_different_units(self):
        from scholion import ingest_labs
        markers = core.lab_markers()["markers"]
        for audit in (True, False):
            for first, last in ((81, 93), (93, 81)):
                raw = DRAW + f"Креатинин <{first} мкмоль/л\nКреатинин {last} мкмоль/л"
                _, results = ingest_labs.parse_report(raw, markers, audit_rows=audit)
                point = results["creatinine"]
                self.assertEqual((point["value"], point["censored"]), (first, "<"))
                self.assertEqual(point["source_record"]["ordered_results"][0]["result"], f"<{first}")
                _, mixed = ingest_labs.parse_report(raw.replace("мкмоль/л", "мг/дл", 1), markers, audit_rows=audit)
                self.assertNotIn("ordered_results", mixed.get("creatinine", {}).get("source_record", {}))

    def test_conflict_inside_one_file_is_not_overruled_by_another(self):
        from scholion import ingest_labs
        # TableCase pins SCHOLION_CACHE_DIR to this isolated test directory.
        self.assertEqual(core.cache_dir().resolve(), self.root / "cache")
        aliases = core._read_knowledge_raw("lab_blood_tables.json")["markers"]
        label, unit = aliases["creatinine"]["aliases"][0]
        for reverse in [False, True]:
            rows = [[label, str(value), unit, "52 - 110"] for value in (81, 93)]
            docs = [report((DRAW, [[HEADER, *rows]])), report((DRAW, [[HEADER, rows[1]]]))]
            if reverse:
                docs.reverse()
            for name in ("a.pdf", "b.pdf"):
                (self.forms / name).write_bytes(name.encode())
            with patch.object(ingest_labs, "_ensure_extractor", return_value="fixture"), \
                    patch.object(ingest_labs, "_read_any", side_effect=lambda path: docs[int(path.name == "b.pdf")]):
                plan = ingest_labs.ingest(str(self.forms), force=True, dry_run=True)
            self.assertTrue(plan["ok"])
            self.assertFalse(plan["errors"])
            self.assertFalse(plan["changes"])
            self.assertTrue(any(r.get("marker") == "creatinine" for r in plan["not_ingested"]))


class TestBatchComparison(unittest.TestCase):
    def test_round_trip_retains_conflict_but_counts_net_result_once(self):
        from scholion.lab_changes import Projection, reading
        plan = Projection()
        a = reading({"value": 7}, "mmol/L")
        b = reading({"value": 8}, "mmol/L")
        for before, after in [(a, b), (b, a)]:
            plan.compare("glucose", "2030-10-11", before, after, False)
        result = plan.report()
        self.assertEqual(result["change_counts"], {"same": 1})
        self.assertEqual(result["changes"][0]["intermediate"], [b])
        self.assertEqual(result, plan.report())
        from scholion import format_labs
        import json
        self.assertIn("8 ", "\n".join(format_labs._lab_comparison(result)))
        safe = json.loads(format_labs.agent_import_report(result))
        self.assertEqual(safe["intermediate_count"], 1)
        self.assertNotIn("glucose", str(safe))

    def test_separate_draws_and_manual_discrepancies_remain_visible(self):
        from scholion.lab_changes import Projection, reading
        plan = Projection()
        a = reading({"value": 7}, "mmol/L")
        b = reading({"value": 8}, "mmol/L")
        plan.compare("glucose", "2030-10-11T12:15", None, a, False)
        plan.compare("glucose", "2030-10-11T12:15", a, b, False)
        plan.compare("glucose", "2030-10-11T12:25", a, b, True)
        plan.compare("glucose", "2030-10-11T12:25", a, a, True)
        result = plan.report()
        self.assertEqual(result["change_counts"], {"new": 1, "manual": 1, "same": 1})
        self.assertIsNone(result["changes"][0]["current"])
        self.assertEqual(result["changes"][0]["incoming"], b)
