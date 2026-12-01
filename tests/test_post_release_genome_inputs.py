"""Public regressions for PGS preparation and indexed CRAM, using synthetic inputs."""
from pathlib import Path
import gzip
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import support  # noqa: F401
from scholion import bamlite, coverage, cram, gene_region, genome, pgs_results, population_preparation, prs_recompute, sites, store
from scholion.pgs_scoring import ScoringVCF


class GenomicInputs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_cram_refusals_are_explicit(self):
        with patch.object(cram.shutil, "which", return_value=None), patch.dict("sys.modules", {"pysam": None}):
            self.assertFalse(cram.available())
            with self.assertRaisesRegex(ValueError, "samtools"):
                cram.reference_lengths(self.root / "missing.cram")
        with patch.object(cram, "_run", return_value="@HD\tVN:1.6\n"):
            with self.assertRaisesRegex(ValueError, "CRAM"):
                cram.reference_lengths(self.root / "empty.cram")
        with patch.object(cram.shutil, "which", return_value="samtools"), patch.object(
                cram.subprocess, "run", return_value=Mock(returncode=1)):
            with self.assertRaisesRegex(ValueError, "CRAM"):
                cram.reference_lengths(self.root / "bad.cram")
        ref, cr = self.root / "sample.fa", self.root / "sample.cram"
        Path(str(ref) + ".fai").touch()
        cr.with_suffix(".crai").touch()
        with patch.object(cram, "_run", return_value="chr1\t90\t1\n"):
            with self.assertRaisesRegex(ValueError, "CRAM"):
                cram.depth(cr, "chr1", 1, 10, 20, ref)

        profile = self.root / "profile"
        profile.mkdir()
        with (patch.dict(os.environ, {"SCHOLION_PROFILE_DIR": str(profile)}),
              patch.object(gene_region, "reference_path", return_value=None)):
            cr.touch()
            self.assertFalse(store.set_genome_bam(str(cr), prepare_population=False)["ok"])
            self.assertFalse((profile / "sources.json").exists())
            self.assertFalse(store.connect_genome(bam=str(cr), reference=str(ref))["ok"])
            self.assertFalse((profile / "sources.json").exists())

    def test_connecting_multiple_inputs_is_atomic_and_checks_patient_ownership(self):
        profile = self.root / "profile"
        profile.mkdir()
        cr, ref = self.root / "sample.cram", self.root / "sample.fa"
        cr.touch()
        ref.touch()
        Path(str(ref) + ".fai").touch()
        config = profile / "sources.json"
        config.write_text('{"genome_reference":"previous.fa"}', encoding="utf-8")
        original = config.read_bytes()
        with (patch.dict(os.environ, {"SCHOLION_PROFILE_DIR": str(profile)}),
              patch.object(population_preparation, "prepare", return_value={"status": "prepared"}) as prepare,
              patch.object(cram, "available", return_value=True) as decoder,
              patch.object(cram, "reference_lengths", return_value={"chr1": 100}) as header):
            def connect(**kwargs):
                return store.connect_genome(bam=str(cr), reference=str(ref), **kwargs)
            with patch.object(store.core, "patient_source_allowed", side_effect=lambda key, fp: key != "genome_bam"):
                self.assertEqual(connect()["reason"], "source_claimed_by_another_patient")
                header.assert_not_called()
            self.assertEqual(config.read_bytes(), original)
            decoder.return_value = False
            self.assertIn("samtools", connect()["error"])
            decoder.return_value = True
            header.side_effect = ValueError("invalid header")
            self.assertIn("CRAM", connect()["error"])
            header.side_effect = None
            self.assertFalse(connect(path=str(self.root / "absent.vcf.gz"))["ok"])
            self.assertEqual(config.read_bytes(), original)
            prepare.assert_not_called()
            result = connect()
            self.assertTrue(result["ok"], result)
            self.assertEqual(json.loads(config.read_bytes())["genome_bam"], str(cr))
            self.assertEqual(json.loads(config.read_bytes())["genome_reference"], str(ref))
            prepare.assert_called_once_with()
            self.assertFalse(store.connect_genome(bam=str(cr), reference="  ")["ok"])
            self.assertEqual(json.loads(config.read_bytes())["genome_reference"], str(ref))
        store.core.reset_cache()

    def test_invalid_model_identities_are_reported_together(self):
        traits = [{"term": "absent", "status": "ok", "chosen": {}},
                  {"term": "mismatch", "status": "ok_fallback", "fallback": {"result": {"pgs_id": "PGS000001"}}},
                  {"term": "unverified", "status": "ok", "chosen": {"pgs_id": "PGS000002"}}]
        pins = {trait["term"]: {"pgs_id": "PGS000002"} for trait in traits}
        raw = {"ok": True, "traits": traits}
        with self.assertRaisesRegex(ValueError, "absent: missing score ID; mismatch: score ID differs.*unverified: unverified"):
            pgs_results.merge(raw, {}, pins)

    def test_partial_trait_and_alt_contig_do_not_discard_another_trait(self):
        vcf = self.root / "synthetic.vcf"
        vcf.write_text("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE\n"
                       "1\t10\t.\tG\tA\t.\tPASS\t.\tGT\t0/1\n"
                       "1\t12\t.\tA\tT\t.\tPASS\t.\tGT\t0/0\n", encoding="utf-8")
        model = self.root / "model.txt"
        header = "#HmPOS_build=GRCh38\n#pgs_id=PGS999999\nhm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
        rows = "1\t10\tA\tG\t0.1\n7_KI270803v1_alt\t20\tA\tG\t0.2\n"
        model.write_text(header + rows, encoding="utf-8")
        reader = ScoringVCF(vcf)
        self.addCleanup(reader.close)
        good = reader.score(model, "GRCh38")
        self.assertEqual((good["variants_matched"], good["variants_total"]), (1, 2))
        self.assertEqual(good["scoring_validation"]["counts"]["non_primary_contig"], 1)
        self.assertEqual(prs_recompute._missing(vcf, [model], "GRCh38", None), set())
        model.write_text(header + rows + "1\t12\tT\tA\t0.5\n", encoding="utf-8")
        partial = reader.score(model, "GRCh38")
        def trait(term, result):
            return {"term": term, "status": "ok", "chosen": {"pgs_id": "PGS999999", **result}}
        raw = {"ok": True, "traits": [trait("partial", partial), trait("good", good)]}
        pins = {term: {"pgs_id": "PGS999999"} for term in ("partial", "good")}
        saved = pgs_results.merge(raw, {}, pins)
        diagnostic, checked = saved["traits"]
        self.assertFalse(diagnostic["reliable"])
        self.assertIsNone(diagnostic["percentile"])
        self.assertIn("allele_orientation_unresolved", diagnostic["calibration"]["reasons"])
        self.assertTrue(checked["scoring_validation"]["checked"])
        partial["scoring_validation"]["counts"]["unsupported_weight"] = 1
        with self.assertRaisesRegex(ValueError, "partial: unverified"):
            pgs_results.merge(raw, {}, pins)
        model.write_text(header + rows + "1\tbad\tT\tA\t0.5\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "PGS999999: invalid model coordinate 1:bad"):
            prs_recompute._missing(vcf, [model], "GRCh38", None)

    @unittest.skipUnless(shutil.which("samtools"), "samtools creates the synthetic BAM and CRAM")
    def test_cram_and_bam_have_the_same_gene_depth_and_header(self):
        fa, sam, bam, cr = [self.root / ("sample." + ext) for ext in ("fa", "sam", "bam", "cram")]
        fa.write_text(">chr1\n" + "A"*100 + "\n", encoding="utf-8")
        sam.write_text("@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:chr1\tLN:100\n@RG\tID:S\tSM:SAMPLE\n"
                       "r1\t0\tchr1\t5\t60\t4M1D4M\t*\t0\t0\tAAAAAAAA\tIIIIIIII\n"
                       "r2\t0\tchr1\t5\t2\t8M\t*\t0\t0\tAAAAAAAA\tIIIIIIII\n"
                       + "".join(f"x{i}\t0\tchr1\t21\t60\t50M\t*\t0\t0\t" + "A"*50 + "\t" + "I"*50
                                 + "\tRG:Z:S\n" for i in range(36)), encoding="utf-8")
        for args in [["faidx", fa], ["view", "-b", "-o", bam, sam], ["index", bam],
                     ["view", "-C", "-T", fa, "-o", cr, bam], ["index", cr]]:
            subprocess.run(["samtools", *args], check=True, capture_output=True, stdin=subprocess.DEVNULL)
        self.assertEqual(bamlite.references(cr), bamlite.references(bam))
        self.assertEqual(bamlite.reference_lengths(cr), {"chr1": 100})
        expected = bamlite.depth(bam, "1", 3, 17)
        self.assertEqual(sum(expected), 8)
        self.assertEqual(bamlite.depth(cr, "1", 3, 17, reference=fa), expected)
        self.assertEqual(coverage._depth(str(cr), "chr1:3-17", 15, reference=str(fa)),
                         coverage._depth(str(bam), "chr1:3-17", 15))
        req = {"bam": str(cr), "reference": str(fa), "samtools": "samtools", "clinvar": "synthetic",
               "bcftools": "bcftools", "vcf": "synthetic"}
        self.assertIsNone(sites.refusal(req))
        self.assertIsNone(coverage.refusal(req))
        self.assertEqual(coverage.refusal({**req, "reference": None}), "no_reference")
        with self.assertRaises(ValueError):
            bamlite.depth(cr, "1", 3, 17)
        try:
            import pysam  # noqa: F401
        except ImportError:
            pass
        else:
            with patch.object(cram.shutil, "which", return_value=None):
                self.assertEqual(bamlite.depth(cr, "1", 3, 17, reference=fa), expected)
        if shutil.which("bcftools"):
            self.check_genotyping(bam, cr, fa)
        Path(str(cr) + ".crai").unlink()
        self.assertEqual(sites.refusal(req), "no_index")
        with self.assertRaises(ValueError):
            bamlite.depth(cr, "1", 3, 17, reference=fa)


    def check_genotyping(self, bam, cr, fa):
        vcf = self.root / "input.vcf.gz"
        with gzip.open(vcf, "wt", encoding="utf-8") as out:
            out.write("##fileformat=VCFv4.2\n##reference=GRCh38\n"
                      "##contig=<ID=chr1,length=100>\n"
                      "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE\n")
        loc = {"chrom": "1", "pos": 45, "ref": "A", "alt": "G"}
        results = []
        for path in [bam, cr]:
            with (patch.object(genome, "vcf_path", return_value=vcf),
                  patch.object(gene_region, "bam_path", return_value=path),
                  patch.object(gene_region, "reference_path", return_value=fa),
                  patch.dict(sites._CHR1, {100: "GRCh38"}),
                  patch.object(population_preparation, "resolve_positions", return_value={"chr1:45": "rs123"})):
                value = sites.verify_position(loc, "GRCh38", path)
                self.assertEqual(value.get("confidence"), "confirmed_ref", value)
                self.assertEqual(gene_region._coverage("1", 40, 50, [], "GRCh38")["gene"]["mean"], 36)
                prep = population_preparation.genotype(vcf)
                self.assertEqual(prep["status"], "prepared", prep)
                with gzip.open(self.root / "longevity_sites.vcf.gz", "rt", encoding="utf-8") as data:
                    records = [line.strip() for line in data if not line.startswith("#")]
                self.assertEqual(len(records), 1)
                results.append((value["genotype"], value["depth"], records))
        self.assertEqual(results[0], results[1])
