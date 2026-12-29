"""Public discovery, separate runs and frozen catalogue identity."""
import csv
import io
import json
import tempfile
import threading
import time
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch, Mock

from scholion import cli, core, i18n, mcp_server, ouroboros_tools, pgs_catalog as cat, pgs_compare as pair
from scholion import pgs_runs as runs, prs, server
from tests import test_pgs_comparison as fixture


class Catalogue(unittest.TestCase):
    def test_all_ids_and_legacy_models_have_distinct_roles(self):
        models = cat.index()["models"]
        self.assertEqual(len(models), 7037)
        self.assertTrue(all(len(fields) == len(cat._FIELDS) for fields in models.values()))
        pins = prs._pinned_models()
        self.assertEqual(len(pins), 93)
        alternatives = [a for p in pins.values() for a in p.get("alternatives", [])]
        self.assertGreaterEqual(sum(not a.get("comparison_only") for a in alternatives), 63)
        self.assertEqual({a["pgs_id"] for a in alternatives if a.get("comparison_only")},
                         {"PGS018480", "PGS005161", "PGS000033", "PGS001802", "PGS002013"})
        new = [p for p in pins.values() if p.get("pinned") >= "2026-12-09"]
        self.assertEqual(len(new), 20)
        for pin in new:
            r = cat.record(pin["pgs_id"])
            self.assertTrue(r["supported"], pin)
            self.assertEqual(r["trait_id"], pin.get("catalogue_trait_id", pin["trait_id"]))
        self.assertIn("PGS003103", pair.pairs(pins["type 2 diabetes"], "EUR"))
        self.assertIn("PGS003103", prs.alternative_models(pins["type 2 diabetes"], "EUR"))
        self.assertGreaterEqual(sum(len(pair.pairs(p, "EUR")) for p in pins.values()), 45)
        self.assertEqual({"PGS003432", "PGS003852", "PGS003979"},
                         set(pins["colorectal carcinoma"]["scientific_review"]["main"]))
        with patch.object(core, "profile_sex", return_value="male"):
            self.assertFalse(cat.eligible(cat.record("PGS001804")))
            self.assertTrue(cat.eligible(cat.record("PGS001805")))
        self.assertTrue(cat.eligible(cat.record("PGS001954")))

    def test_panel_before_calculation_and_after_upgrade(self):
        from scholion.engine import genomics
        from scholion import format_genome, pgs_applicability
        self.addCleanup(i18n.set_lang, i18n.lang())
        with patch.object(genomics, "_array_only_input", return_value=None), patch.object(core, "prs_results", return_value={}), patch.object(core, "profile_sex", return_value="male"):
            for lang in ("ru", "en"):
                i18n.set_lang(lang)
                empty = genomics.prs_findings()
                self.assertFalse(empty["available"])
                pins = prs._pinned_models()
                eligible, _ = prs._sex_filtered(prs._load_traits())
                expected = {pins[t["term"]]["pgs_id"] for t in eligible if t["term"] in pins}
                research = {"PGS001038", "PGS000319"}
                self.assertEqual(research, {m["pgs_id"] for m in empty["research_traits"]})
                self.assertEqual(expected - research, {m["pgs_id"] for m in empty["pending_models"]})
                self.assertNotIn("PGS001804", expected)
                self.assertTrue(all("percentile" not in m for m in empty["pending_models"]))
                apob = next(m for m in empty["pending_models"] if m["pgs_id"] == "PGS001889")
                self.assertEqual(apob["evidence"], "research")
                self.assertNotIn(apob["label"], format_genome.prs_report(empty))
                self.assertEqual([], empty["patient_view"]["categories"])
                previous = [{"term": t, "pgs_id": p["pgs_id"]} for t, p in pins.items()
                            if p.get("pinned") < "2026-12-09"]
                pending = pgs_applicability.pending_models(previous)
                self.assertEqual(18, len(pending))
                self.assertEqual([], pgs_applicability.pending_models(previous + pending))

    def test_historical_catalogue_follows_the_profile_and_genome(self):
        from scholion import genome
        from scholion.prs_recompute import _stamp
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            first = root / "first.vcf"
            first.write_text("synthetic", encoding="utf-8")
            paper = {"checked_on": "2026-01-15", "connected_genome": {"path": str(first), "stat": _stamp(first)},
                     "states": {"PGS000001": "complete_sum", "PGS000002": "partial_sum", "PGS000003": "no_usable_calls"}}
            (root / "pgs_catalog_audit.json").write_text(json.dumps(paper), encoding="utf-8")
            with patch.object(core, "profile_dir", return_value=root), patch.object(genome, "vcf_path", return_value=first):
                audit = cat.overview()["audit"]
                self.assertEqual((3, 1, 1, 1), tuple(audit[k] for k in ("total", "complete", "partial", "unscored")))
                self.assertEqual("complete_sum", cat.search("PGS000001")["items"][0]["audit"]["state"])
                self.assertEqual(len(cat.index()["models"]), cat.search("*")["total"])
                first.write_text("updated synthetic genome", encoding="utf-8")
                self.assertIsNone(cat.overview()["audit"])
                self.assertNotIn("audit", cat.search("PGS000001")["items"][0])

    def test_historical_catalogue_refuses_damaged_or_unknown_audit_states(self):
        from scholion import genome
        from scholion.prs_recompute import _stamp
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            vcf = root / "synthetic.vcf"
            vcf.touch()
            audit = root / "pgs_catalog_audit.json"
            witness = {"path": str(vcf), "stat": _stamp(vcf)}
            with patch.object(core, "profile_dir", return_value=root), patch.object(genome, "vcf_path", return_value=vcf):
                for damaged in ("{", json.dumps({"checked_on": "2026-01-15", "connected_genome": witness,
                                                 "states": {"PGS000001": "confirmed_percentile"}})):
                    audit.write_text(damaged, encoding="utf-8")
                    self.assertIsNone(cat.overview()["audit"])
                    self.assertNotIn("audit", cat.search("PGS000001")["items"][0])

    def test_search_does_not_fetch_and_matches_across_surfaces(self):
        self.addCleanup(i18n.set_lang, i18n.lang())
        with patch.object(pair.rc, "_model_file", side_effect=AssertionError), patch.object(prs, "_MCP", side_effect=AssertionError):
            for value in (None, "", 1, "x" * 161):
                self.assertFalse(cat.search(value)["ok"])
            self.assertFalse(cat.search("a", -1)["ok"])
            for lang in ("ru", "en"):
                i18n.set_lang(lang)
                for q in ("PGS001889", "ApoB", "EFO:0004615", "apolipoprotein B"):
                    args = Namespace(search=q, recalculate=False, scoring_vcf=None, yes=False)
                    r, render = cli._cmd_prs(args)
                    self.assertIn("PGS001889", [m["pgs_id"] for m in r["items"]])
                    req = Mock(path="/api/prs/compare")
                    req._deny.return_value = None
                    req._wrong_view_profile.return_value = False
                    req._read_body.return_value = {"search": q}
                    req._json.side_effect = lambda value: value
                    self.assertEqual(r, server.Handler._do_post(req))
                    self.assertEqual(r, ouroboros_tools._h_prs.both(search=q)[1])
                    from scholion import container
                    cid = container.named()["id"]
                    expected = render(r)
                    if cid:
                        expected += "\n\n" + i18n.t("tool.container_line", id=cid)
                    self.assertEqual(expected, mcp_server.call_tool("sch_prs", {"search": q})["content"][0]["text"])
                    self.assertNotIn("⟦", render(r))
            self.assertNotEqual(cat.search("diabetes")["items"], cat.search("diabetes", 25)["items"])

    def test_scale_and_model_diffs_tamper_and_rollback(self):
        def table(data, delimiter):
            f = io.StringIO()
            w = csv.DictWriter(f, fieldnames=data[0], delimiter=delimiter)
            w.writeheader()
            w.writerows(data)
            return f.getvalue().encode()
        def inputs(trait, last, scale):
            ids = ["PGS000001", "PGS000002", last]
            scores = table([{"Polygenic Score (PGS) ID": pid, "Reported Trait": trait if i == 0 else "A",
                             "Mapped Trait(s) (EFO ID)": "EFO_1", "Mapped Trait(s) (EFO label)": "A",
                             "Release Date": "2026-01-02", "Number of Variants": "2",
                             "Ancestry Distribution (%) - Score Development/Training": "",
                             "Ancestry Distribution (%) - PGS Evaluation": "European:100",
                             "License/Terms of Use": "PGS obtained from the Catalog",
                             "Number of Interaction Terms": "0", "Type of Variant Weight": "beta"}
                            for i, pid in enumerate(ids)], ",")
            refs = table([dict(pgs_id=pid, reference_state="test", distribution_sha256=(scale if i == 1 else "a")*64)
                          for i, pid in enumerate(ids)], "\t")
            return scores, refs
        with tempfile.TemporaryDirectory() as tmp, patch.object(core, "work_dir", return_value=Path(tmp)):
            root = Path(tmp) / "pgs-review"
            root.mkdir()
            manifest = root / "manifest.json"
            def stage(scores, refs, when="2026-01-03"):
                (root / "scores.csv").write_bytes(scores)
                (root / "reference-screen.tsv").write_bytes(refs)
                manifest.write_text(json.dumps(dict(released=when, scores_sha256=cat.digest(scores), count=3,
                                                    references_sha256=cat.digest(refs))), encoding="utf-8")
                return runs.dispatch({"review_catalog": True})
            original = inputs("A", "PGS000003", "a")
            with patch.object(cat, "index", return_value=cat.snapshot(*original, "2026-01-03")):
                self.assertEqual("invalid", cat.changes()["status"])
                self.assertEqual([], stage(*original)["scales"])
                changed = stage(*inputs("B", "PGS000004", "b"), when="2026-01-04")
                for i, key in enumerate(("changed", "scales", "removed", "added"), 1):
                    self.assertEqual(["PGS00000" + str(i)], changed[key])
                (root / "scores.csv").write_bytes(b"tamper")
                self.assertFalse(cat.changes()["ok"])
                self.assertEqual("rollback", stage(*original, when="2026-01-02")["status"])


class Run(unittest.TestCase):
    setUp = fixture.Comparison.setUp
    write = fixture.Comparison.write
    tearDown = fixture.Comparison.tearDown

    def start(self, **kw):
        with patch.object(cat, "record", return_value=dict(supported=True, trait_id="EFO_1", label="Synthetic")):
            return runs.dispatch(dict(explore=self.first, **kw))

    def test_preview_remember_and_isolate(self):
        with patch.object(core, "work_dir", return_value=self.root):
            self.assertEqual("preview", self.start()["status"])
            self.assertEqual("scored", self.start(confirm=True)["status"])
            self.assertEqual([], runs.dispatch({"history": True})["runs"])
            self.assertTrue(self.start(confirm=True, remember=True)["history_saved"])
            records = runs.dispatch({"history": True})["runs"]
            self.assertEqual(1, len(records))
            self.assertNotIn(str(self.root), json.dumps(records))
            with patch.object(runs, "_scope", return_value="other"):
                self.assertEqual([], runs.dispatch({"history": True})["runs"])
            self.assertFalse(runs.dispatch({"search": "x", "explore": self.first})["ok"])
            self.assertEqual("unsupported", pair.compare("PGS999999", single=True)["status"])
            self.assertFalse(runs.dispatch({"job": []})["ok"])

    def test_bad_history_preserves_the_score_and_original_history_bytes(self):
        with patch.object(core, "work_dir", return_value=self.root):
            self.assertTrue(self.start(confirm=True, remember=True)["history_saved"])
            path = next((self.root / "pgs-runs").glob("*.json"))
            path.write_bytes(b'["invalid history entry"]')
            self.assertEqual("history_error", runs.dispatch({"history": True})["status"])
            result = self.start(confirm=True, remember=True)
            self.assertEqual("scored", result["status"])
            self.assertFalse(result["history_saved"])
            self.assertEqual(b'["invalid history entry"]', path.read_bytes())

    def test_offline_roundtrip_and_tamper(self):
        ref = self.model.parent.parent / "percentiles"
        ref.mkdir()
        file = ref / "1000g_distributions.parquet"
        file.write_bytes(b"test")
        live = self.start(confirm=True)
        with patch.object(prs, "_MCP", side_effect=prs.PrsUnavailable()), patch.object(pair.net, "offline", return_value=True):
            self.assertEqual("scored", live["status"])
            offline = self.start(confirm=True)
            self.assertEqual("scored", offline["status"], offline)
            self.assertEqual(live["models"], offline["models"])
            file.write_bytes(b"changed")
            self.assertEqual("withheld", self.start(confirm=True)["status"])
            file.write_bytes(b"test")
            self.write(self.first, 0.1)
            self.assertEqual("withheld", self.start(confirm=True)["status"])

    def test_consent_for_missing_sites_and_only_those_sites(self):
        self.assertEqual("bam_unavailable", self.start(confirm=True, bam=True)["status"])
        plan = dict(pair.rc.preflight(), bam_preparation={"available": True})
        with patch.object(pair.rc, "preflight", return_value=plan), patch.object(pair.rc, "_augment") as augment, \
                patch.object(pair.rc, "_missing", return_value={("1", 1)}) as missing:
            self.start(confirm=True)
            self.start(bam=True)
            missing.assert_not_called()
            augment.return_value = (self.vcf, "targeted_bam")
            self.assertEqual("scored", self.start(confirm=True, bam=True)["status"])
            self.assertEqual({("1", 1)}, augment.call_args.args[1])
            augment.return_value = (self.vcf, "vcf_only")
            self.assertFalse(self.start(confirm=True, bam=True)["ok"])
            plan["vcf"] = str(self.connected)
            self.assertTrue(self.start()["bam_required"])
            self.assertEqual("sites_required", self.start(confirm=True)["status"])

    def test_background_progress_cancellation_and_wrong_profile(self):
        ready, release = threading.Event(), threading.Event()
        def score(*args):
            ready.set()
            release.wait(5)
            pair.rc._check(args[-1])
        with patch.object(pair, "_score", side_effect=score):
            body = dict(primary=self.first, confirm=True, background=True)
            token = runs.dispatch(body)["job"]
            try:
                self.assertTrue(ready.wait(5))
                self.assertEqual("busy", runs.dispatch(body)["status"])
                self.assertEqual(2, runs.dispatch({"job": token})["total"])
                with patch.object(runs, "_scope", return_value="other"):
                    self.assertEqual("invalid", runs.dispatch({"job": token})["status"])
                runs.dispatch({"job": token, "stop": True})
            finally:
                release.set()
            for _ in range(500):
                result = runs.dispatch({"job": token})
                if result["status"] != "running":
                    break
                time.sleep(.01)
            self.assertEqual("stopped", result["status"])
            self.assertEqual("invalid", runs.dispatch({"job": token})["status"])
