"""Conservative Y marker placement from a real synthetic indexed alignment."""
from collections import Counter
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scholion import y_lineage as y


class TestYLineage(unittest.TestCase):
    def test_placement_requires_supported_terminal_and_no_contradiction(self):
        paths = {"A": ("A",), "A1": ("A", "A1"), "A2": ("A", "A2"), "broken": None}
        def place(derived, ancestral=None):
            return y._placement(paths, {"derived": Counter(derived), "ancestral": Counter(ancestral or {})})
        self.assertEqual("A1", place({"A": 2, "A1": 2})['name'])
        self.assertEqual("insufficient_coverage", place({"A1": 2})['status'])
        self.assertEqual("partial", place({"A": 3, "A1": 2, "A2": 2})['status'])
        self.assertEqual("ambiguous", place({"A": 2, "A1": 2}, {"A": 1})['status'])
        self.assertEqual("unlinked_markers", place({"broken": 1, "A1": 2})['status'])

    def test_conflict_diagnostics_do_not_turn_candidate_into_confirmed_lineage(self):
        paths = {"A": ("A",), "B": ("A", "B"), "C": ("A", "C")}
        state = {"derived": Counter({"A": 3, "B": 10, "C": 2}), "ancestral": Counter({"A": 1})}
        placement = y._placement(paths, state)
        self.assertEqual("ambiguous", placement["status"])
        self.assertIsNone(placement["name"])
        candidates = y._branch_diagnostics(paths, state)
        self.assertEqual(["B", "C"], [candidate["name"] for candidate in candidates])
        self.assertEqual(13, candidates[0]["supporting"])
        self.assertEqual(1, candidates[0]["ancestral_conflicts"])
        self.assertEqual(2, candidates[0]["derived_elsewhere"])
        quality = {"markers": 20, "derived": 15, "ancestral": 1,
                   "uncertain": 1, "not_read": 2, "reference_mismatch": 1}
        legacy = y._explanation({"placement": placement, "quality": quality}, True)
        self.assertEqual([], legacy["candidates"])
        current = y._explanation({"placement": placement, "quality": quality,
                                 "branch_diagnostics": candidates}, True)
        self.assertEqual(16, current["read"])
        self.assertEqual(candidates, current["candidates"])
        self.assertNotEqual(legacy["action"], current["action"])

    def test_real_bam_reading_build_marker_orientation_and_unread(self):
        try:
            import pysam
        except ImportError:
            self.skipTest("genome extra unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fasta = root / "genome.fa"
            reference = "A" * 1000
            fasta.write_text(">chr1\n" + reference + "\n>chrY\n" + reference + "\n", encoding="ascii")
            pysam.faidx(str(fasta))
            bam = root / "synthetic.bam"
            header = {"HD": {"VN": "1.6", "SO": "coordinate"}, "SQ": [
                {"SN": "chr1", "LN": 1000},
                {"SN": "chrY", "LN": 1000, "M5": hashlib.md5(reference.encode()).hexdigest()}],
                "RG": [{"ID": "synthetic", "SM": "synthetic"}]}
            with pysam.AlignmentFile(str(bam), "wb", header=header) as out:
                for i in range(20):
                    read = pysam.AlignedSegment()
                    read.query_name = f"synthetic-{i}"
                    read.flag = 16 if i % 2 else 0
                    read.reference_id = 1
                    read.reference_start = 0
                    read.mapping_quality = 60
                    letters = list("A" * 100)
                    for pos in (10, 20, 30, 40):
                        letters[pos-1] = 'G'
                    read.query_sequence = ''.join(letters)
                    read.query_qualities = pysam.qualitystring_to_array("I" * 100)
                    read.cigarstring = "100M"
                    out.write(read)
            pysam.index(str(bam))
            markers = {10: ("A", "G", "A"), 20: ("A", "G", "A"), 30: ("A", "G", "B"),
                       40: ("A", "G", "B"), 50: ("A", "G", "C"), 1000: ("A", "G", "D"),
                       60: ("C", "G", "E")}
            with (mock.patch.object(y, 'ASSEMBLY', {'GRCh38': (1000, 1000, 'unused')}),
                  mock.patch.object(y, '_progress')):
                build, contig, sequence, verification, _ = y._reference(bam, fasta)
                self.assertEqual(("GRCh38", "chrY", "md5"), (build, contig, verification))
                states, quality = y._observations(bam, fasta, contig, sequence, markers)
            self.assertEqual({'A': 2, 'B': 2}, states['derived'])
            self.assertEqual({'C': 1}, states['ancestral'])
            self.assertEqual(1, quality['not_read'])
            self.assertEqual(1, quality['reference_mismatch'])
            self.assertEqual('B', y._placement({'A': ('A',), 'B': ('A', 'B')}, states)['name'])
            # Real file tables and the full transactional save/reopen path.
            table = root / 'markers.tsv'
            tree = root / 'yFull.13.complete.tree'
            tree.write_text('id,parent\nA,ybyra\nB,A\nC,A\nD,A\nE,A\n', encoding='utf-8')
            rows = ['position\tanc\tder\tid\tparent']
            for pos, (ancestral, derived, node) in markers.items():
                rows.append(f'{pos}\t{ancestral}\t{derived}\t{node}\t'+('ybyra' if node=='A' else 'A'))
            table.write_text('\n'.join(rows)+'\n', encoding='utf-8')
            files = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (tree, table)}
            profile = root / 'profile'
            profile.mkdir()
            env = {'SCHOLION_REPO_DIR': str(root), 'SCHOLION_PROFILE_DIR': str(profile), 'SCHOLION_OFFLINE': '1'}
            inp = ('ready', bam, Path(str(bam)+'.bai'), fasta)
            with (mock.patch.dict(os.environ, env), mock.patch.object(y, 'ASSEMBLY', {'GRCh38': (1000, 1000, table.name)}),
                  mock.patch.object(y, 'NON_PAR', {'GRCh38': (1, 1000)}), mock.patch.object(y, 'FILES', files),
                  mock.patch.object(y, '_folder', return_value=root), mock.patch.object(y, '_inputs', return_value=inp)):
                preview = y.report()
                self.assertEqual('ready', preview['status'])
                self.assertFalse((profile / y.RESULT).exists())
                saved = y.analyze(True)
                self.assertEqual('analyzed', saved['status'], saved)
                self.assertTrue(saved['current'])
                self.assertEqual('B', saved['result']['placement']['name'])
                self.assertEqual(saved['result'], y.report()['result'])
                self.assertEqual('B', y.summary()['name'])


    def test_no_fetch_or_save_without_boolean_consent(self):
        with mock.patch.object(y, 'report', return_value={'status': 'ready'}) as read, mock.patch.object(y, 'prepare') as download:
            output = y.analyze('true', prepare_data=True)
            self.assertEqual({'status': 'ready'}, output)
            read.assert_called_once()
            download.assert_not_called()
