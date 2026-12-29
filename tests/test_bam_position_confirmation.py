"""A local SNP confirmation must retain identity and refuse unsafe evidence."""
from __future__ import annotations

from contextlib import ExitStack, nullcontext
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import support  # noqa: F401
from scholion import core, fastalite, gene_region, genome, sites


class TestBamPositionConfirmation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.bam = self.root / "synthetic.bam"
        self.bam.write_bytes(b"synthetic alignment witness")
        Path(str(self.bam) + ".bai").write_bytes(b"synthetic index witness")
        self.loc = {"chrom": "1", "pos": 100, "ref": "A", "alt": "G"}
        self.build = {"assembly": "GRCh38", "prefix": "", "contigs": {"1": 248956422}}
        self.fasta = mock.Mock(index={"1": (248956422,)})
        self.fasta.fetch.return_value = "A"
        self.calls = []
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(mock.patch.object(sites, "requirements", return_value={
            "vcf": "synthetic.vcf", "bam": str(self.bam), "reference": "synthetic.fa",
            "bcftools": "synthetic-bcftools"}))
        self.alignment = stack.enter_context(mock.patch.object(sites, "alignment_build", return_value=self.build))
        stack.enter_context(mock.patch.object(fastalite, "Fasta", return_value=self.fasta))
        self.sample = stack.enter_context(mock.patch.object(genome, "sample_index", return_value=0))
        stack.enter_context(mock.patch.object(genome, "samples_of", return_value=["SYNTHETIC"]))

    def read(self, gt="0/1", fmt="GT:DP:GQ", sample="SYNTHETIC", ref="A", alt="G",
             values="0/1:30:60", status="PASS", position=100, mutate=False, empty=False):
        values = gt + values[values.index(":"):]
        body = "" if empty else f"1\t{position}\t.\t{ref}\t{alt}\t60\t{status}\t.\t{fmt}\t{values}\n"
        output = (f"#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t{sample}\n" + body).encode()
        def run(argv, **kwargs):
            self.calls.append(argv)
            if mutate and argv[1] == "call":
                self.bam.write_bytes(b"changed alignment")
            return subprocess.CompletedProcess(argv, 0, stdout=output if argv[1] == "call" else b"pileup")
        with mock.patch.object(sites.subprocess, "run", side_effect=run):
            return sites.verify_position(self.loc, "GRCh38", self.bam)

    def test_called_and_reference_genotypes_keep_quality_and_identity_without_writing(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        result = self.read(gt="0|1")
        self.assertEqual((result["genotype"], result["phased"], result["depth"]), ("AG", True, 30))
        self.assertEqual(result["variant_identity"], {"assembly": "GRCh38", "chrom": "1", "pos": 100, "ref": "A", "alt": "G"})
        reference = self.read(gt="0/0", fmt="GT:DP:PL", values="0/0:31:0,40,80")
        self.assertEqual((reference["genotype"], reference["confidence"], reference["likelihood_gap_phred"]), ("AA", "confirmed_ref", 40))
        self.assertIn("--keep-unseen-allele", self.calls[-1])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_low_depth_quality_filter_and_ambiguous_reference_are_refused(self):
        for kw in ({"values": "0/1:9:60"}, {"values": "0/1:30:19"}, {"status": "LowQual"},
                   {"gt": "0/0", "fmt": "GT:DP:PL", "values": "0/0:31:0,5,20"},
                   {"gt": "0/0", "fmt": "GT:DP:PL", "values": "0/0:31:."}):
            with self.subTest(kw=kw):
                self.assertEqual(self.read(**kw), {"reason": "low_quality"})

    def test_other_allele_partial_call_wrong_position_and_sample_are_not_confirmations(self):
        for kw in ({"alt": "C"}, {"gt": "./1"}, {"gt": "2/2"}, {"ref": "T"},
                   {"position": 101}, {"empty": True}):
            with self.subTest(kw=kw):
                self.assertEqual(self.read(**kw), {"reason": "no_call"})
        self.assertEqual(self.read(sample="OTHER"), {"reason": "sample_mismatch"})
        self.sample.return_value = None
        self.assertEqual(self.read(), {"reason": "sample_mismatch"})

    def test_reference_and_assembly_mismatches_do_not_start_the_caller(self):
        self.fasta.fetch.return_value = "C"
        self.assertEqual(self.read(), {"reason": "reference_mismatch"})
        self.assertFalse(self.calls)
        self.build["assembly"] = "GRCh37"
        self.assertEqual(self.read(), {"reason": "build_mismatch"})
        self.assertFalse(self.calls)

    def test_input_changes_failures_and_unsupported_loci_cannot_produce_a_reading(self):
        self.assertEqual(self.read(mutate=True), {"reason": "read_failed"})
        self.alignment.side_effect = OSError("unreadable synthetic input")
        self.assertEqual(self.read(), {"reason": "read_failed"})
        self.loc["chrom"] = "X"
        self.assertEqual(self.read(), {"reason": "unsupported_locus"})
        Path(str(self.bam) + ".bai").unlink()
        self.assertEqual(self.read(), {"reason": "no_index"})

    def test_addressed_cache_reuses_only_the_same_verified_sample_and_input(self):
        reference = self.root / "reference.fa"
        reference.write_bytes(b">1\nA\n")
        Path(str(reference) + ".fai").write_bytes(b"synthetic reference index")
        index = Path(str(self.bam) + ".bai")
        sites._position_reads.clear()
        self.addCleanup(sites._position_reads.clear)
        with mock.patch.object(gene_region, "reference_path", return_value=reference), \
             mock.patch.object(sites, "_reference_binding", return_value={"sample": "FIRST"}) as binding, \
             mock.patch.object(sites, "verify_position", return_value={"genotype": "AG", "depth": 30}) as verify:
            first = sites.cached_verify_position(self.loc, "GRCh38", self.bam)
            first["genotype"] = "TT"
            self.assertEqual("AG", sites.cached_verify_position(self.loc, "GRCh38", self.bam)["genotype"])
            self.assertEqual(1, verify.call_count)

            binding.return_value = {"sample": "SECOND"}
            sites.cached_verify_position(self.loc, "GRCh38", self.bam)
            sites.cached_verify_position({**self.loc, "chrom": "2"}, "GRCh38", self.bam)
            index.write_bytes(b"revised alignment index")
            sites.cached_verify_position(self.loc, "GRCh38", self.bam)
            self.assertEqual(4, verify.call_count)

            verify.return_value = {"reason": "low_quality"}
            uncalled = {**self.loc, "pos": 101}
            for _ in range(2):
                self.assertEqual({"reason": "low_quality"}, sites.cached_verify_position(uncalled, "GRCh38", self.bam))
            self.assertEqual(6, verify.call_count)

            binding.return_value = {}
            sites.cached_verify_position(self.loc, "GRCh38", self.bam)
            binding.side_effect = OSError("unavailable source")
            sites.cached_verify_position(self.loc, "GRCh38", self.bam)
            self.assertEqual(8, verify.call_count)

    def test_persisted_reference_is_private_and_bound_to_unchanged_sources(self):
        loc = {**self.loc, "rsid": "rs100"}
        value = self.read(gt="0/0", fmt="GT:DP:PL", values="0/0:31:0,40,80")
        source = value["source_identity"]
        binding = {"assembly": "GRCh38", "sample": "SYNTHETIC",
                   "bam": {k: source[k] for k in ("path_key", "size", "mtime_ns", "ctime_ns")},
                   "vcf": {"path_key": "synthetic"}}
        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(core, "profile_dir", return_value=self.root))
            stack.enter_context(mock.patch.object(core, "profile_write_lock", side_effect=nullcontext))
            stack.enter_context(mock.patch.object(gene_region, "bam_path", return_value=self.bam))
            stack.enter_context(mock.patch.object(genome, "available", return_value={"ready": True}))
            stack.enter_context(mock.patch.object(genome, "resolve_rsid", return_value=loc))
            stack.enter_context(mock.patch.object(genome, "genotype_from_vcf", return_value=None))
            stack.enter_context(mock.patch.object(genome, "_sites_vcfs", return_value=[]))
            bound = stack.enter_context(mock.patch.object(sites, "_reference_binding", return_value=binding))
            verify = stack.enter_context(mock.patch.object(sites, "verify_position", return_value=value))
            self.assertTrue(sites.save_verified_references(["rs100"])["ok"])
            path = self.root / sites.CONFIRMED_REFERENCES
            before = path.read_bytes()
            if sites.os.name != "nt":
                self.assertEqual(path.stat().st_mode & 0o077, 0)
            row = genome._ref_evidence(loc)
            self.assertEqual((row["genotype"], row["source"], row["depth"]), ("AA", "bam", 31))
            verify.return_value = {"reason": "low_quality"}
            self.assertFalse(sites.save_verified_references(["rs100"])["ok"])
            self.assertEqual(path.read_bytes(), before)
            bound.return_value = {**binding, "sample": "DIFFERENT"}
            self.assertIsNone(genome._ref_evidence(loc))
