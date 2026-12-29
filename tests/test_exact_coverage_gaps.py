"""The BED gap export names actual bases and includes unmeasured targets."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from scholion import coverage_gaps, limits


class GapIntervals(unittest.TestCase):
    def test_sparse_depth_covers_missing_positions_at_both_edges(self):
        lines = ["chr1\t3\t10\n", "chr1\t4\t20\n", "chr1\t6\t9\n", "chr1\t8\t10\n"]
        self.assertEqual(coverage_gaps._intervals(lines, "chr1", 1, 10, 10), [(0, 2), (4, 7), (8, 10)])
        self.assertEqual(coverage_gaps._intervals([], "chr1", 7, 9, 10), [(6, 9)])
        self.assertEqual(coverage_gaps._intervals(["chr1\t7\t10"], "chr1", 7, 7, 10), [])

    def test_duplicate_or_other_contig_depth_is_refused(self):
        for lines in (["chr1\t3\t10", "chr1\t3\t20"], ["chr2\t3\t10"], ["chr1\t4\t-1"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                coverage_gaps._intervals(lines, "chr1", 1, 10, 10)

    @unittest.skipUnless(shutil.which("samtools"), "real samtools is unavailable")
    def test_real_bam_exact_gaps_partial_export_and_panel_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bam = root / "synthetic.bam"
            sam = root / "synthetic.sam"
            seq = "A" * 4
            qual = "I" * 4
            records = ["@HD\tVN:1.6\tSO:coordinate", "@SQ\tSN:chr1\tLN:248956422"]
            records += [f"s{i}\t0\tchr1\t3\t60\t4M\t*\t0\t0\t{seq}\t{qual}" for i in range(10)]
            sam.write_text("\n".join(records) + "\n", encoding="utf-8")
            subprocess.run(["samtools", "view", "-b", "-o", str(bam), str(sam)], check=True, stdin=subprocess.DEVNULL)
            subprocess.run(["samtools", "index", str(bam)], check=True, stdin=subprocess.DEVNULL)
            region = {"chrom": "1", "start": 1, "end": 9, "assembly": "GRCh38"}
            with (patch.object(coverage_gaps, "_panels", return_value={"ACMG": {"A", "B"}, "PGX": {"C"}, "HLA": set()}),
                  patch.object(coverage_gaps.gene_region, "bam_path", return_value=bam),
                  patch.object(coverage_gaps.core, "patient_source_allowed", return_value=True),
                  patch.object(coverage_gaps.genome, "vcf_path", return_value=None),
                  patch.object(coverage_gaps, "_region", side_effect=lambda g, b: region if g == "A" else None)):
                result = limits.weak_regions_bed(["ACMG"], exact=True)
            self.assertTrue(result["ok"])
            self.assertFalse(result["complete"])
            self.assertEqual(result["genes"], ["A"])
            self.assertEqual(result["unmeasured"], {"B": "region_unavailable"})
            self.assertEqual([line for line in result["bed"].splitlines() if not line.startswith(("#", "track"))],
                             ["chr1\t0\t2\tA", "chr1\t6\t9\tA"])
            self.assertEqual(result["regions"], 2)
