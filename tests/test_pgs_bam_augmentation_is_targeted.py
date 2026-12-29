"""Actual all-site calling replaces failed calls and touches only missing sites."""
from __future__ import annotations

from contextlib import closing
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

import support  # noqa: F401
from scholion import prs_recompute, sites
from scholion.pgs_scoring import ScoringVCF, dosage


class TargetedBAM(unittest.TestCase):
    @unittest.skipUnless(shutil.which('bcftools') and shutil.which('samtools'), 'optional native genome tools absent')
    def test_real_bam_fills_only_missing_sites_and_keeps_reference_homozygotes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            reference = root / 'reference.fa'
            reference.write_text('>1\n' + 'A' * 100 + '\n', encoding='utf-8')
            sam = root / 'synthetic.sam'
            sam.write_text('@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:1\tLN:100\n@RG\tID:SYNTHETIC\tSM:SYNTHETIC\n' + ''.join(
                f'read{i}\t0\t1\t1\t60\t50M\t*\t0\t0\t' + 'A' * 50 + '\t' + 'I' * 50 + '\tRG:Z:SYNTHETIC\n'
                for i in range(30)), encoding='utf-8')
            bam = root / 'synthetic.bam'
            for command in (['samtools', 'faidx', str(reference)],
                            ['samtools', 'view', '-b', '-o', str(bam), str(sam)],
                            ['samtools', 'index', str(bam)]):
                subprocess.run(command, check=True, capture_output=True, stdin=subprocess.DEVNULL)
            vcf = root / 'calls.vcf'
            vcf.write_text('##fileformat=VCFv4.2\n##reference=GRCh38\n##contig=<ID=1,length=100>\n'
                '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">\n'
                '##FORMAT=<ID=DP,Number=1,Type=Integer,Description="Depth">\n'
                '#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
                '1\t1\t.\tA\tG\t50\tPASS\t.\tGT:DP\t0/1:30\n'
                '1\t2\t.\tA\tG\t.\tPASS\t.\tGT:DP\t./.:0\n'
                '1\t90\t.\tA\tG\t50\tPASS\t.\tGT:DP\t0/1:30\n', encoding='utf-8')
            beds = []
            def run(commands):
                for argv in commands:
                    if '-R' in argv:
                        beds.append(Path(argv[argv.index('-R') + 1]).read_text(encoding='utf-8'))
                return prs_recompute._run_cancellable(commands, None)
            with mock.patch('scholion.gene_region.bam_path', return_value=bam), \
                 mock.patch('scholion.gene_region.reference_path', return_value=reference), \
                 mock.patch.dict(sites._CHR1, {100: 'GRCh38'}):
                output, preparation = prs_recompute._augment(vcf, {('1', 2), ('1', 90)}, 'GRCh38', None, None, run=run)
            self.assertEqual(['1\t1\t2\n1\t89\t90\n'], beds)
            self.assertEqual('targeted_bam', preparation)
            self.assertTrue(Path(str(output) + '.tbi').is_file())
            source = ScoringVCF(output)
            try:
                self.assertEqual(1, dosage('G', 'A', source.get('1', '1'))[0])
                self.assertEqual(0, dosage('G', 'A', source.get('1', '2'))[0])
                self.assertIsNone(dosage('G', 'A', source.get('1', '3'))[0])
                self.assertEqual(1, dosage('G', 'A', source.get('1', '90'))[0])
            finally:
                source.close()

    @unittest.skipUnless(shutil.which('bcftools') and shutil.which('samtools'), 'optional native genome tools absent')
    def test_parallel_chromosomes_match_serial_and_abort_together(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            reference = root / 'reference.fa'
            reference.write_text('>1\n' + 'A' * 100 + '\n>2\n' + 'C' * 100 + '\n', encoding='utf-8')
            sam = root / 'synthetic.sam'
            sam.write_text('@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:1\tLN:100\n@SQ\tSN:2\tLN:100\n'
                           '@RG\tID:SYNTHETIC\tSM:SYNTHETIC\n' + ''.join(
                f'read{chrom}-{i}\t0\t{chrom}\t1\t60\t50M\t*\t0\t0\t' + base * 50 + '\t' + 'I' * 50 + '\tRG:Z:SYNTHETIC\n'
                for chrom, base in [('1', 'A'), ('2', 'C')] for i in range(30)), encoding='utf-8')
            bam = root / 'synthetic.bam'
            for command in (['samtools', 'faidx', str(reference)], ['samtools', 'view', '-b', '-o', str(bam), str(sam)],
                            ['samtools', 'index', str(bam)]):
                subprocess.run(command, check=True, capture_output=True, stdin=subprocess.DEVNULL)
            vcf = root / 'calls.vcf'
            vcf.write_text('##fileformat=VCFv4.2\n##reference=GRCh38\n##contig=<ID=1,length=100>\n##contig=<ID=2,length=100>\n'
                           '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">\n'
                           '#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
                           '1\t2\t.\tA\tG\t50\tPASS\t.\tGT\t0/1\n'
                           '2\t2\t.\tC\tT\t50\tPASS\t.\tGT\t0/1\n', encoding='utf-8')
            targets = {('1', 10), ('2', 10)}
            with mock.patch('scholion.gene_region.bam_path', return_value=bam), \
                 mock.patch('scholion.gene_region.reference_path', return_value=reference), \
                 mock.patch.dict(sites._CHR1, {100: 'GRCh38'}), \
                 mock.patch('scholion.prs_recompute.os.cpu_count', return_value=8):
                serial, _ = prs_recompute._augment(vcf, targets, 'GRCh38', None, None,
                                                    run=lambda commands: prs_recompute._run_cancellable(commands, None))
                progress = []
                parallel, mode = prs_recompute._augment(vcf, targets, 'GRCh38',
                                                        lambda *row: progress.append(row), None)
                self.assertEqual(mode, 'targeted_bam')
                self.assertEqual([row[0] for row in progress], [0, 1, 2])
                with closing(ScoringVCF(serial)) as a, closing(ScoringVCF(parallel)) as b:
                    self.assertEqual(a.sample, b.sample)
                    coordinates = [(str(chrom), str(pos)) for chrom in (1, 2) for pos in (2, 10)]
                    for strict in (True, False):
                        self.assertEqual(a.get_many(coordinates, strict_quality=strict),
                                         b.get_many(coordinates, strict_quality=strict))
                # Compare all native VCF records as well, including quality and allele order.
                def records(path):
                    return subprocess.run(['bcftools', 'view', '-H', str(path)], check=True,
                                          capture_output=True, stdin=subprocess.DEVNULL).stdout
                self.assertEqual(records(serial), records(parallel))
                from scholion import container
                barrier = threading.Barrier(2)
                terminated = threading.Event()
                pinned = container.capture()['profile']
                before = sorted(parallel.parent.parent.glob('pgs-scoring-*'))
                def worker(commands, stop):
                    self.assertEqual(container.bound_path('profile'), Path(pinned))
                    bed = Path(commands[0][commands[0].index('-R') + 1])
                    barrier.wait(timeout=3)
                    if bed.stem == '1':
                        return {'rc': 1, 'stderr': 'synthetic native failure'}
                    while not stop():
                        time.sleep(.01)
                    terminated.set()
                    raise prs_recompute.Stopped()
                with mock.patch.object(prs_recompute, '_run_cancellable', side_effect=worker):
                    with self.assertRaisesRegex(ValueError, 'synthetic native failure'):
                        prs_recompute._augment(vcf, targets, 'GRCh38', None, None)
                self.assertTrue(terminated.is_set())
                self.assertEqual(sorted(parallel.parent.parent.glob('pgs-scoring-*')), before)
                self.assertFalse(list(parallel.parent.parent.glob('.pgs-sites-*')))

    @unittest.skipUnless(shutil.which('bcftools') and shutil.which('samtools'), 'optional native genome tools absent')
    def test_male_x_recalls_haploid_and_par_with_matching_sample(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            reference = root / 'reference.fa'
            reference.write_text('>1\n' + 'A' * 100 + '\n>X\n' + 'A' * 30000 + '\n', encoding='utf-8')
            sam = root / 'synthetic.sam'
            sam.write_text('@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:1\tLN:100\n@SQ\tSN:X\tLN:30000\n@RG\tID:SYNTHETIC\tSM:SYNTHETIC\n' + ''.join(
                f'read{pos}-{i}\t0\tX\t{pos}\t60\t50M\t*\t0\t0\t' + 'A' * 50 + '\t' + 'I' * 50 + '\tRG:Z:SYNTHETIC\n'
                for pos in (5000, 15000) for i in range(30)), encoding='utf-8')
            bam = root / 'synthetic.bam'
            for command in (['samtools', 'faidx', str(reference)], ['samtools', 'view', '-b', '-o', str(bam), str(sam)],
                            ['samtools', 'index', str(bam)]):
                subprocess.run(command, check=True, capture_output=True, stdin=subprocess.DEVNULL)
            vcf = root / 'calls.vcf'
            vcf.write_text('##fileformat=VCFv4.2\n##reference=GRCh38\n##contig=<ID=1,length=100>\n##contig=<ID=X,length=30000>\n'
                           '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">\n'
                           '##FORMAT=<ID=DP,Number=1,Type=Integer,Description="Depth">\n'
                           '#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
                           'X\t5000\t.\tA\tG\t50\tPASS\t.\tGT:DP\t0/0:30\n'
                           'X\t5001\t.\tA\tG\t50\tPASS\t.\tGT:DP\t0/1:30\n'
                           'X\t15000\t.\tA\tG\t.\tPASS\t.\tGT:DP\t./.:0\n', encoding='utf-8')
            with mock.patch('scholion.gene_region.bam_path', return_value=bam), \
                 mock.patch('scholion.gene_region.reference_path', return_value=reference), \
                 mock.patch('scholion.core.profile_sex', return_value='male'), \
                 mock.patch.dict(sites._CHR1, {100: 'GRCh38'}):
                output, preparation = prs_recompute._augment(vcf, {('X', 5000), ('X', 5001), ('X', 15000)}, 'GRCh38', None, None)
            self.assertEqual(preparation, 'targeted_bam')
            source = ScoringVCF(output)
            try:
                self.assertEqual(source.get('X', '5000', allow_haploid=True)[0][2], [0])
                self.assertEqual(source.get('X', '5001', allow_haploid=True)[0][2], [0, 1])
                self.assertEqual(source.get('X', '15000', allow_haploid=True)[0][2], [0, 0])
            finally:
                source.close()

    def test_cancel_terminates_running_local_child(self):
        stopped = threading.Event()
        timer = threading.Timer(0.2, stopped.set)
        start = time.monotonic()
        timer.start()
        try:
            with self.assertRaises(prs_recompute.Stopped):
                prs_recompute._run_cancellable([[sys.executable, '-c', 'import time; time.sleep(20)']], stopped.is_set)
        finally:
            timer.cancel()
        self.assertLess(time.monotonic() - start, 3)


if __name__ == '__main__':
    unittest.main()
