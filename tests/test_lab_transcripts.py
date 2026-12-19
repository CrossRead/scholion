"""Synthetic source tables, never clinical time-series inputs."""
import copy
import hashlib
import json
import os
from unittest.mock import Mock, patch

from scholion import core, engine, format_labs, ingest_labs, lab_archive, lab_completeness, lab_review
from scholion import lab_transcripts as tr, store
from scholion.lab_pdf_tables import PageText
from tests.test_ingest_reads_a_table import TableCase
from tests.test_lab_pdf_tables import report, HEADER, DRAW


def flow():
    page = Mock()
    grid = [[tr._GATE, "29,05"], ["Тестовые антигены\nCD3\nCD4\n" + tr._RATIO,
                                 "% в гейте\n60\n40,1\n1,4"]]
    page.extract_tables.return_value = [grid]
    text = PageText(tr._GATE + " 29,05\nТестовые антигены % в гейте\nCD3 60\nCD4 40,1\n" +
                    tr._RATIO + " 1,4\nCD3+CD4+ (40,1%)")
    text.printed_table = tr.read([page], [text])
    return page, text


def micro():
    page = Mock()
    headers = ["№", "Микроорганизм", "Проба", "Норма", "№"]
    words = []
    for y, items in [(10, headers), (20, ["1", "Example", "1 001", "800", "1"]),
                     (30, ["2", "Test", "0", "7", "2"])]:
        for i, word in enumerate(items):
            words.append({"text": word, "top": y, "x0": 50*i, "x1": 50*i + 20})
    page.extract_words.return_value = words
    page.extract_tables.return_value = [[["Сумма:", "999", "807"],
                                         ["Плазмологен (по 16а)", "17,5", "22", "мкг/мл"],
                                         ["Эндотоксин (сумма)", "0,4", "0,6", "наномоль/мл"]]]
    prefix = "Ф.И.О. пациента Тестов И.И.\n"
    texts = [prefix + tr._MICRO + "\nТест 105 клеток/грамм\n1 Example 1 001 800 1\n2 Test 0 7 2\n"
             "Сумма: 999 807\nПлазмологен (по 16а) 17,5 22мкг/мл\nЭндотоксин (сумма) 0,4 0,6наномоль/мл\n",
             prefix + "Дата: 07.01.2020\n", "Notes\n", prefix + tr._BALANCE +
             "\nТест 105 кл/г\n1 Example 201 1\n2 Test -7 2\nСумма: 192\n"]
    return page, [s + f"Страница {i} из 4" for i, s in enumerate(texts, 1)]


class TestReportTables(TableCase):
    def test_micro_checks_the_independent_balance_and_keeps_printed_totals(self):
        page, texts = micro()
        kind, rows = tr.read([page]*4, texts)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[1]["result_text"], "0")
        self.assertEqual(rows[1]["balance"], "-7")
        self.assertEqual(rows[1]["pages"], [1, 4])
        self.assertEqual(rows[-1]["unit"], "наномоль/мл")
        table = tr.create(kind, rows, self.forms / "demo.pdf")
        self.assertEqual(table["differences"]["result_text"], {"printed": 999, "sum": 1001})
        self.assertIn("1001", tr.describe(table))
        for index, old, new in [(3, "201", "200"), (3, "Test", "Another"),
                                (3, "Тестов", "Другой"), (0, "800", "805"), (0, "2 Test", "4 Test"),
                                (0, "Страница", "Page"), (3, "192", "193"), (3, "Сумма:", "Sum")]:
            changed = texts.copy()
            changed[index] = changed[index].replace(old, new)
            self.assertFalse(tr.read([page]*4, changed)[1], (old, new))
        page.extract_words.return_value[2]["text"] = "Example"
        self.assertFalse(tr.read([page]*4, texts)[1])

    def test_flow_requires_the_same_labels_and_values_in_both_channels(self):
        page, text = flow()
        self.assertEqual(len(text.printed_table[1]), 5)
        self.assertEqual(text.printed_table[1][-2]["unit"], "")
        self.assertEqual(text.printed_table[1][-1]["group"], "phenotype")
        for changed in (text.replace("CD3 60", "CD3 63"), text + "\nCD4 40,1", text + "\nCD3+CD4+ (70%)"):
            self.assertFalse(tr.read([page], [changed])[1])
        for extra in ("other", "Заключение:\nДата взятия: 01.01.2020", "Заключение: 4%"):
            self.assertFalse(tr.read([page, page], [text, extra])[1])
        for grid in ([], [[tr._GATE, "1"]], [[tr._GATE, "1"], ["a", None]], [[tr._GATE, "1"], ["A\nB", "1"]]):
            page.extract_tables.return_value = [grid]
            self.assertFalse(tr.read([page], [text])[1])
        self.assertFalse(tr.read([], ["other"])[1])

    def test_roundtrip_without_imputing_dates_and_no_duplicate_on_repeat(self):
        _, text = flow()
        self.assertEqual(os.environ["SCHOLION_CACHE_DIR"], str(self.root / "cache"))
        path = self.forms / "2024-01-03.pdf"
        path.write_bytes(b"fixture")
        with patch.object(ingest_labs, "_read_any", return_value=text), \
                patch.object(ingest_labs, "_ensure_extractor", return_value="fixture"):
            preview = ingest_labs.ingest(str(self.forms), force=True, dry_run=True)
            self.assertEqual(preview["would_transcribe"], 5)
            self.assertFalse((self.profile / "labs.json").exists())
            self.assertEqual(json.loads(format_labs.agent_import_report(preview))["would_transcribe"], 5)
            self.assertIn("5", format_labs.ingest_labs_report(preview))
            applied = ingest_labs.ingest(str(self.forms), force=True, approval=preview["approval_token"])
            self.assertEqual(applied["source_rows_added"], 5)
            self.assertFalse(core.labs()["markers"])
            again = self.run_ingest()
            self.assertEqual(again["source_rows_added"], 0)
            self.assertEqual(again["completeness"]["counts"]["matched"], 5)
            self.assertEqual(again["completeness"]["counts"]["unassessed"], 0)
            result = engine.analyze_labs()
            self.assertIsNone(result["source_tables"][0]["date"])
            self.assertIn("CD4", format_labs.labs_report(result))
            self.assertNotIn("source_tables", engine.analyze_labs(["other"]))
            tables = copy.deepcopy(core.labs()["source_tables"])
            table, = tables.values()
            table["rows"][0]["result_text"] = "7"
            self.assertFalse(store.add_lab_batch([], from_forms=True, source_tables=tables)["ok"])
            path.write_bytes(b"other")
            self.assertFalse(store.add_lab_batch([], from_forms=True, source_tables=tables)["ok"])

    def test_approved_archive_and_mismatched_unit(self):
        _, text = flow()
        p = self.forms / "example.pdf"
        p.write_bytes(b"example")
        with patch.object(ingest_labs, "_read_any", return_value=text), \
                patch.object(ingest_labs, "_ensure_extractor", return_value="fixture"):
            preview = lab_archive.run(str(self.forms))
            self.assertEqual(preview["would_transcribe"], 5)
            self.assertTrue(preview["approval_token"])
            result = lab_archive.run(str(self.forms), preview["approval_token"])
            self.assertEqual(result["source_rows_added"], 5)
        raw = DRAW + "Средняя концентрация HGB (MCHC) g/L 32,1 30 - 37"
        self.assertFalse(tr.discrepant_scale(raw, raw + "\n" + raw))
        inv = lab_completeness.Inventory([p], {})
        inv.source(p, hashlib.sha256(p.read_bytes()).hexdigest())
        inv.inspect(p, "Intro\f" + raw)
        inv.section(p, {"text": raw}, "2020-03-04", units=["mchc"])
        item, = inv.tables.values()
        self.assertEqual(item["rows"][0]["pages"], [2])
        self.assertEqual(item["rows"][0]["unit"], "g/L")
        self.assertEqual(item["rows"][0]["result_text"], "32,1")

    def test_lactate_never_acquires_a_neighbouring_unit(self):
        t = report((DRAW, [[HEADER, ["Лактат", "3,3", "", "1 - 4"], ["Креатинин", "81", "мкмоль/л", "50 - 90"]]]))
        (self.forms / "form.pdf").write_bytes(b"example")
        with patch.object(ingest_labs, "_read_any", return_value=t), \
                patch.object(ingest_labs, "_ensure_extractor", return_value="fixture"):
            preview = lab_archive.run(str(self.forms))
            self.assertEqual(preview["would_transcribe"], 1, preview["not_ingested"])
            r = self.run_ingest()
        self.assertEqual(r["source_rows_added"], 1)
        self.assertEqual(set(core.labs()["markers"]), {"creatinine"})
        table, = tr.view()
        self.assertEqual(table["rows"][0]["unit"], "")
        self.assertEqual(table["rows"][0]["reference_text"], "1 - 4")

    def test_later_matching_order_keeps_both_word_readings(self):
        raw = ("Заявка №: 987\nФ.И.О.: Тестов Иван Петрович\nДата рождения: 01.02.1990\n"
               "Дата взятия биоматериала: 02.01.2021 08:30\nДата выдачи анализа: 03.01.2021 г.\n"
               "Биоматериал: Кал\nКопрограмма\nМикроскопическое исследование\nКристаллы ")
        docs = {}
        for filename, suffix, time in [("a.pdf", "отсутствуют отсутствуют", "16"),
                                       ("b.pdf", "скудно отсутствуют", "12")]:
            (self.forms / filename).write_bytes(filename.encode())
            text = PageText(raw + suffix)
            text.created_at = "D:202101030912"+time+"+03'00'"
            docs[filename] = text
        with patch.object(ingest_labs, "_ensure_extractor", return_value="fixture"), \
                patch.object(ingest_labs, "_read_any", side_effect=lambda path: docs[path.name]):
            plan = self.run_ingest()
            self.assertEqual(plan["points_added"], 1)
            marker = core.labs()["markers"]["stool_crystals"]
            point, = marker["series"]
            self.assertEqual(point["value"], 0)
            self.assertEqual(len(point["source_record"]["competing_reports"]), 2)
            self.assertEqual(lab_review.reason("stool_crystals", marker, point), "conflict")
            self.assertTrue(lab_review.project("stool_crystals", marker)["review_notes"])
            (self.forms / "a.pdf").unlink()
            repeat = self.run_ingest()
            self.assertEqual(repeat["points_added"], 0)
            self.assertTrue(any(x["reason"] == "conflicting_observations" for x in repeat["not_ingested"]))
            self.assertEqual(core.labs()["markers"]["stool_crystals"]["series"], [point])
