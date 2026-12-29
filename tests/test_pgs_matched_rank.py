"""Different users with equal coverage can have different calibrated ranks."""
from argparse import Namespace
import copy
import gzip
import hashlib
import os
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import Mock, patch

import support  # noqa: F401
from scholion import pgs_matched_rank as rank, pgs_matched_reference as ref
from scholion import prs, prs_recompute
from scholion.pgs_scoring import ScoringVCF


class MatchedRank(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        # A downloaded public model has the same ID but different bytes.
        # Exercise the real cache and stale-model checks in a private directory.
        cache_env = patch.dict(os.environ, PRS_MCP_CACHE_DIR=str(self.root))
        cache_env.start()
        self.addCleanup(cache_env.stop)
        self.model = prs._model_path(ref.MODEL, "GRCh38")
        self.model.parent.mkdir()
        text = ("#pgs_id=PGS000319\n#HmPOS_build=GRCh38\n"
                "hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\tis_recessive\n"
                + "".join(f"1\t{i}\tC\tA\t1\tfalse\n" for i in range(1, 101)))
        self.model.write_bytes(gzip.compress(text.encode()))
        groups = bytes(i % 5 for i in range(ref.N))
        rng = random.Random(4813)
        doses = bytes(sum(rng.random() < j / ref.N for _ in range(2))
                      for i in range(100) for j in range(ref.N))
        matrix = groups + doses
        self.patch(ref, "MODEL_HASH", hashlib.sha256(self.model.read_bytes()).hexdigest())
        self.patch(ref, "ROWS", 100)
        self.patch(ref, "MATRIX_HASH", hashlib.sha256(matrix).hexdigest())
        cache = self.root / "matched-references"
        cache.mkdir()
        (cache / (ref.MODEL + "-eur-male-v1.bin")).write_bytes(matrix)
        self.patch(rank.core, "ancestry", lambda: {"value": "EUR", "source": "stated"})
        self.patch(rank.core, "profile_sex", lambda: "male")
        self.patch(rank, "_incomplete_reviewed_reading", lambda row, group: True)

    def patch(self, obj, key, value):
        p = patch.object(obj, key, value)
        p.start()
        self.addCleanup(p.stop)

    def run_profile(self, excluded, alternate):
        vcf = self.root / "synthetic.vcf"
        vcf.write_text("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tsample\n"
                       + "".join(f"1\t{i}\t.\tA\tC\t.\tPASS\t.\tGT\t"
                                 + ("1/1" if i <= alternate else "0/0") + "\n"
                                 for i in range(1, 101) if i not in excluded), encoding="utf-8")
        source = ScoringVCF(vcf)
        try:
            row = source.score(self.model, "GRCh38", expected_id=ref.MODEL)
        finally:
            source.close()
        row.update(pgs_id=ref.MODEL, term="all-cause mortality (male)")
        row["matched_research"] = rank.compute(row, "EUR", self.model, self.root)
        return row

    def test_mask_is_measured_per_profile_and_result_is_research_only(self):
        first = self.run_profile({2, 4}, 40)
        second = self.run_profile({3, 5}, 65)
        self.assertEqual(second["scoring_validation"]["missing_model_rows"], [3, 5])
        self.assertNotEqual(first["matched_research"]["binding"], second["matched_research"]["binding"])
        a = rank.displayed(copy.deepcopy(first), "EUR", False)
        b = rank.displayed(copy.deepcopy(second), "EUR", False)
        self.assertLess(a["rank"], b["rank"])
        self.assertEqual(a["rows"], 98)
        self.assertNotIn("percentile", first)
        other = self.run_profile({3, 5}, 40)
        other["matched_research"] = first["matched_research"]
        self.assertIsNone(rank.displayed(other, "EUR", False))
        for group, stale in [("AFR", False), ("EUR", True)]:
            self.assertIsNone(rank.displayed(copy.deepcopy(first), group, stale))
        with patch.object(rank.container, "identity", return_value={"profile": "synthetic-two"}):
            self.assertIsNone(rank.displayed(copy.deepcopy(first), "EUR", False))
        with patch.object(rank.core, "profile_sex", return_value="female"):
            self.assertIsNone(rank.displayed(copy.deepcopy(first), "EUR", False))

    def test_insufficient_full_and_unstable_readings_do_not_show_partial_rank(self):
        for missing in [set(), set(range(1, 10))]:
            self.assertIsNone(self.run_profile(missing, 40)["matched_research"])
        full = list(range(233))
        unstable = rank.assess(full, list(reversed(full)), [i % 5 for i in full], 90)
        self.assertFalse(unstable["stable"])
        self.assertNotIn("rank", unstable)
        near_threshold = self.run_profile({2, 4}, 20)
        self.assertEqual(rank.displayed(near_threshold, "EUR", False), {"reason": "unstable"})

    def test_missing_reference_is_retryable_and_never_uses_an_old_rank(self):
        with patch.object(ref, "load", side_effect=OSError("offline")):
            row = self.run_profile({2, 4}, 40)
        self.assertTrue(rank.needs_recalculation(row, "EUR"))
        self.assertEqual(rank.displayed(row, "EUR", False), {"reason": "reference_unavailable"})

    def test_changed_cached_model_invalidates_the_matched_result(self):
        row = self.run_profile({2, 4}, 40)
        data = {"_meta": {"superpopulation": "EUR"}, "traits": [row]}
        self.assertNotIn(row["term"], prs_recompute.recalculation_status(data).get("stale_terms", []))
        self.model.write_bytes(gzip.compress(b"different scoring rows"))
        status = prs_recompute.recalculation_status(data)
        self.assertEqual("model_changed", status["reason"])
        self.assertIn(row["term"], status["stale_terms"])

    def test_confirmed_and_withheld_research_rank_through_each_door(self):
        from scholion import cli, core, mcp_server, ouroboros_tools, server
        for alternate, stable in [(40, True), (20, False)]:
            row = self.run_profile({2, 4}, alternate)
            data = {"_meta": {"superpopulation": "EUR"}, "traits": [row]}
            with patch.object(core, "prs_results", return_value=data), patch.object(ouroboros_tools, "_PIN", None):
                report, render = cli._cmd_prs(Namespace())
                request = Mock(path="/api/prs")
                request._deny.return_value = None
                request._wrong_view_profile.return_value = False
                request._lang.return_value = "en"
                request._json.side_effect = lambda value: value
                web = server.Handler._do_get(request)
                plugin = ouroboros_tools._h_prs.both()[1]
                tool = mcp_server.call_tool("sch_prs", {}, mcp_server.STRUCTURED_FROM)
                self.assertFalse(tool["isError"], tool["content"])
                for result in (report, web, plugin, tool["structuredContent"]):
                    personal = next(t for t in result["research_traits"] if t["pgs_id"] == ref.MODEL)
                    estimate = personal["matched_estimate"]
                    self.assertEqual(stable, "rank" in estimate)
                    self.assertIsNone(personal.get("percentile"))
                    self.assertFalse(any(t.get("pgs_id") == ref.MODEL for t in result["high"]))
                    message = estimate["label"] if stable else estimate["note"]
                    expected = self.assertIn if stable else self.assertNotIn
                    expected(message, render(report))
                    expected(message, tool["content"][0]["text"])
                    self.assertEqual(stable, any(t["pgs_id"] == ref.MODEL for t in result["patient_view"]["research_traits"]))


class PublicReference(unittest.TestCase):
    def test_build_from_pinned_archive_and_reuse_without_network(self):
        import json
        import shutil
        import tarfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plink = root / "1000G_EUR_Phase3_plink"
            plink.mkdir()
            prefix = "1000G.EUR.QC.1"
            (plink / (prefix + ".fam")).write_text(
                "0 a 0 0 1 -9\n0 b 0 0 2 -9\n0 c 0 0 1 -9\n", encoding="utf-8")
            (plink / (prefix + ".bim")).write_text("1 rs1 0 100 C A\n", encoding="utf-8")
            # A1 dosage 2, 1, 0 in a, b, c. Only a and c are reference men.
            (plink / (prefix + ".bed")).write_bytes(b"\x6c\x1b\x01\x38")
            archive = root / "archive.tgz"
            with tarfile.open(archive, "w:gz") as t:
                t.add(plink, arcname=plink.name)
            panel = root / "panel"
            panel.write_text("sample\tpop\tsuper_pop\tgender\n"
                             "a\tCEU\tEUR\tmale\nb\tFIN\tEUR\tfemale\nc\tGBR\tEUR\tmale\n",
                             encoding="utf-8")
            expected = bytes([0, 2, 2, 0, 0, 2, 1, 2])
            rows = [{"chr_name": "1", "rsID": rs, "chr_position": pos, "effect_allele": effect,
                     "hm_inferOtherAllele": "A"} for rs, pos, effect in
                    [("rs1", "100", "C"), ("rs1", "100", "A"), ("rs1052053", "200", "C")]]

            def public_download(url, dest, limit):
                if url in (ref.ARCHIVE, ref.PANEL):
                    shutil.copyfile(archive if url == ref.ARCHIVE else panel, dest)
                elif "/variation/human/rs1052053?" in url:
                    doc = {"genotypes": [{"sample": "1000GENOMES:phase_3:" + name, "genotype": gt}
                                         for name, gt in [("a", "C|A"), ("c", "C|C")]]}
                    dest.write_text(json.dumps(doc), encoding="utf-8")
                else:
                    self.fail("Unexpected reference request")
            cache = root / "cache"
            with patch.object(ref, "N", 2), patch.object(ref, "ROWS", 3), \
                    patch.object(ref, "EXTRAS", ("rs1052053",)), \
                    patch.object(ref, "MATRIX_HASH", hashlib.sha256(expected).hexdigest()), \
                    patch.object(ref, "ARCHIVE_HASH", hashlib.sha256(archive.read_bytes()).hexdigest()), \
                    patch.object(ref, "_download", side_effect=public_download) as download:
                self.assertEqual(expected, ref.load(cache, rows))
                self.assertEqual(3, download.call_count)
                download.reset_mock()
                self.assertEqual(expected, ref.load(cache, rows))
                download.assert_not_called()
                with patch.object(ref, "MATRIX_HASH", "0" * 64):
                    with self.assertRaisesRegex(ValueError, "changed"):
                        ref.load(cache, rows)
