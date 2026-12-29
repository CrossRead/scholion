"""The preparation cache reuses only completed, exactly bound local work."""
from contextlib import closing
from pathlib import Path
import hashlib
import zlib
import os
import tempfile
import unittest
from unittest import mock

import support  # noqa: F401
from scholion import pgs_preparation_cache, prs_recompute


class PreparationCheckpoints(unittest.TestCase):
    def test_identical_input_reuses_completed_model_and_changes_invalidate_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            vcf = root / "synthetic.vcf"
            vcf.write_text("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE\n"
                           "1\t10\t.\tG\tA\t.\tPASS\t.\tGT\t0/1\n", encoding="utf-8")
            model = root / "PGS999999_GRCh38.txt"
            header = "#HmPOS_build=GRCh38\n#pgs_id=PGS999999\nhm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
            model.write_text(header + "1\t10\tA\tG\t0.1\n1\t20\tA\tG\t0.2\n", encoding="utf-8")
            cache = root / ".pgs-preparation.sqlite"
            def missing():
                return prs_recompute._missing(vcf, [model], "GRCh38", None, checkpoint_path=cache)
            self.assertEqual({("1", 20)}, missing())
            with mock.patch.object(prs_recompute, "_model_rows", side_effect=AssertionError("completed scan repeated")), \
                 mock.patch.object(prs_recompute, "ScoringVCF", side_effect=AssertionError("completed input re-indexed")):
                self.assertEqual({("1", 20)}, missing())
            model.write_text(header + "1\t10\tA\tG\t0.1\n1\t30\tA\tG\t0.2\n", encoding="utf-8")
            self.assertEqual({("1", 30)}, missing())
            with vcf.open("a", encoding="utf-8") as stream:
                stream.write("1\t30\t.\tG\tA\t.\tPASS\t.\tGT\t0/0\n")
            self.assertEqual(set(), missing())

    def test_moving_identical_genome_is_reusable_but_replacing_it_is_not(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = root / "first.vcf"; second = root / "second.vcf"
            first.write_bytes(b"original")
            witness = prs_recompute._connected_witness(first)
            first.rename(second)
            self.assertFalse(prs_recompute._connected_changed(second, witness))
            old_time = second.stat().st_mtime_ns
            second.write_bytes(b"modified")
            os.utime(second, ns=(old_time, old_time))
            self.assertTrue(prs_recompute._connected_changed(second, witness))
            witness = prs_recompute._connected_witness(second)
            second.write_bytes(b"original")
            os.utime(second, ns=(old_time, old_time))
            self.assertTrue(prs_recompute._connected_changed(second, witness))
            legacy = {"path": str(first), "stat": witness["stat"]}
            self.assertTrue(prs_recompute._connected_changed(second, legacy))

    def test_small_genome_is_reverified_even_when_file_identity_cannot_detect_edit(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic.vcf"
            path.write_bytes(b"original")
            identity = prs_recompute._file_identity(path)
            with (
                mock.patch.object(prs_recompute, "_file_identity", return_value=identity),
                mock.patch.object(prs_recompute, "_stamp", return_value={
                    "size": identity[2], "mtime_ns": identity[3]}),
            ):
                witness = prs_recompute._connected_witness(path)
                self.assertFalse(prs_recompute._connected_changed(path, witness))
                path.write_bytes(b"modified")
                self.assertTrue(prs_recompute._connected_changed(path, witness))
                current = prs_recompute._connected_witness(path)
                self.assertNotEqual(witness["sha256"], current["sha256"])

    def test_corrupt_checkpoint_is_a_cache_miss(self):
        with tempfile.TemporaryDirectory() as folder, closing(
                pgs_preparation_cache.MissingPositions(Path(folder) / "checkpoints.sqlite", "input")) as cache:
            cache.put("model", {("1", 10)})
            self.assertEqual({("1", 10)}, cache.get("model"))
            cache.db.execute("UPDATE positions SET sha='invalid'")
            cache.db.commit()
            self.assertIsNone(cache.get("model"))

    def test_unavailable_checkpoint_never_prevents_a_fresh_scan(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path in (root, root / "missing" / "cache.sqlite"):
                with self.subTest(path=path.name):
                    with closing(pgs_preparation_cache.MissingPositions(path, "input")) as cache:
                        self.assertIsNone(cache.db)
                        cache.put("model", set())
                        self.assertIsNone(cache.get("model"))

    def test_invalid_rows_or_excessive_payload_are_never_reused(self):
        with tempfile.TemporaryDirectory() as folder, closing(
                pgs_preparation_cache.MissingPositions(Path(folder) / "cache.sqlite", "input")) as cache:
            with mock.patch.object(pgs_preparation_cache, "_MAX_PAYLOAD", 4):
                cache.put("model", {("1", 10)})
            self.assertIsNone(cache.get("model"))
            for payload in (b'{}', b'[["1",0]]', b'[["1",true]]', b'[["1",1],["1",1]]', b'invalid'):
                with self.subTest(payload=payload):
                    cache.db.execute("INSERT OR REPLACE INTO positions VALUES (?,?,?,?)",
                                     ("input", "model", zlib.compress(payload), hashlib.sha256(payload).hexdigest()))
                    cache.db.commit()
                    self.assertIsNone(cache.get("model"))

    def test_failed_write_rolls_back_or_disables_cache(self):
        with tempfile.TemporaryDirectory() as folder, closing(
                pgs_preparation_cache.MissingPositions(Path(folder) / "cache.sqlite", "input")) as cache:
            cache.db.execute("PRAGMA query_only=ON")
            cache.put("model", {("1", 10)})
            self.assertIsNone(cache.get("model"))
            cache.db.close()
            cache.put("model", {("1", 10)})
            self.assertIsNone(cache.db)
            self.assertIsNone(cache.get("model"))

    def test_complete_old_score_skips_missing_scan_only_for_exact_same_input(self):
        from scholion.pgs_scoring import ScoringVCF
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            vcf = root / "synthetic.vcf"
            vcf.write_text("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE\n"
                           "1\t10\t.\tG\tA\t.\tPASS\t.\tGT\t0/1\n", encoding="utf-8")
            model = root / "PGS999999_GRCh38.txt"
            header = "#HmPOS_build=GRCh38\n#pgs_id=PGS999999\nhm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
            model.write_text(header + "1\t10\tA\tG\t0.1\n", encoding="utf-8")
            with closing(ScoringVCF(vcf)) as source:
                row = source.score(model, "GRCh38", expected_id="PGS999999")
                self.assertEqual(row["variants_total"], row["variants_matched"])
            cache = root / "checkpoints.sqlite"
            def prepare():
                return prs_recompute._missing(vcf,[model],"GRCh38",None,checkpoint_path=cache,
                                               saved_scores={"PGS999999":row})
            with mock.patch.object(prs_recompute,"ScoringVCF",side_effect=AssertionError("complete proven model scanned")), \
                 mock.patch.object(prs_recompute,"_model_rows",side_effect=AssertionError("model parsed again")):
                self.assertEqual(set(),prepare())
            model.write_text(header+"1\t10\tA\tG\t0.1\n1\t20\tA\tG\t0.2\n",encoding="utf-8")
            self.assertEqual({("1",20)},prepare())
            model.write_text(header+"1\t10\tA\tG\t0.1\n",encoding="utf-8")
            vcf.write_text(vcf.read_text(encoding="utf-8").replace("0/1","./."),encoding="utf-8")
            self.assertEqual({("1",10)},prepare())

    def test_lazy_identity_creates_index_only_for_a_new_score(self):
        with tempfile.TemporaryDirectory() as folder, closing(prs_recompute._ScoringRun(None, None)) as run:
            vcf=Path(folder)/"input.vcf"
            vcf.write_text("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE\n"
                           "1\t3\t.\tG\tA\t.\tPASS\t.\tGT\t0/1\n",encoding="utf-8")
            with mock.patch.object(prs_recompute,"ScoringVCF",side_effect=AssertionError("unnecessary index")):
                identity=run.lazy(vcf)
                self.assertEqual("SAMPLE",identity.sample)
                self.assertEqual(hashlib.sha256(vcf.read_bytes()).hexdigest(),identity.sha256)
            self.assertIsNone(run.source)
            self.assertEqual([0,1],identity.get("1","3")[0][2])
            first=run.source
            self.assertIsNotNone(first)
            self.assertEqual([0,1],identity.get("1","3")[0][2])
            self.assertIs(first,run.source)


class PreparedSnapshotCheckpoints(unittest.TestCase):
    def test_prepared_snapshot_is_bound_to_patient_sources_models_and_index(self):
        import gzip
        from scholion import core, genome, gene_region
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            profile = root / "profile"
            profile.mkdir()
            self.addCleanup(support.pin_profile(profile))
            source = root / "base.vcf"
            header = ("##fileformat=VCFv4.2\n##reference=GRCh38\n"
                      "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE\n")
            source.write_text(header + "1\t10\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n", encoding="utf-8")
            temporary = root / "prepared.vcf.gz"
            with gzip.open(temporary, "wt", encoding="utf-8") as stream:
                stream.write(source.read_text(encoding="utf-8") + "1\t20\t.\tG\tA\t50\tPASS\t.\tGT\t0/0\n")
            directory = root / ("pgs-scoring-" + hashlib.sha256(temporary.read_bytes()).hexdigest())
            directory.mkdir()
            target = directory / "scoring_sites.recomputed.vcf.gz"
            temporary.rename(target)
            index = Path(str(target) + ".tbi")
            index.write_bytes(b"synthetic index")
            bam, reference, tool = (root / name for name in ("align.bam", "ref.fa", "bcftools"))
            for path in (bam, Path(str(bam) + ".bai"), reference, Path(str(reference) + ".fai"), tool):
                path.write_bytes(b"synthetic input")
            models = {"algorithm": "test", "models": ["model-checksum"]}
            with mock.patch.object(genome, "vcf_path", return_value=source), \
                 mock.patch.object(genome, "sites_directory", return_value=root), \
                 mock.patch.object(gene_region, "bam_path", return_value=bam), \
                 mock.patch.object(gene_region, "reference_path", return_value=reference), \
                 mock.patch.object(prs_recompute.shutil, "which", return_value=str(tool)), \
                 mock.patch.object(genome, "assembly_evidence", return_value={"assembly": "GRCh38"}), \
                 mock.patch.object(genome, "matching_site_sample", return_value=True):
                def inputs(base=source):
                    return prs_recompute._preparation_sources(source, base, "GRCh38")
                original = inputs()
                self.assertTrue(prs_recompute._save_preparation(original, models, target, 1))
                self.assertEqual((target, 1), prs_recompute._resume_preparation(inputs(), models))
                self.assertEqual((target, 1), prs_recompute._resume_preparation(inputs(target), models))
                self.assertIsNone(prs_recompute._resume_preparation(inputs(), dict(models, models=["changed"])))
                self.assertIsNone(prs_recompute._resume_preparation(dict(inputs(), profile="other"), models))
                with mock.patch.object(core, "patient_source_allowed", return_value=False):
                    self.assertIsNone(prs_recompute._resume_preparation(inputs(), models))
                index.write_bytes(b"changed index")
                self.assertIsNone(prs_recompute._resume_preparation(inputs(), models))
                index.write_bytes(b"synthetic index")
                self.assertTrue(prs_recompute._save_preparation(inputs(), models, target, 1))
                bam.write_bytes(b"changed alignment")
                self.assertIsNone(prs_recompute._resume_preparation(inputs(), models))
