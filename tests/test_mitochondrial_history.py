"""History compares exact, supported alleles between compatible specimens."""
import unittest
from scholion import mitochondrial_history as h


def result(witness, collection='2025-11', material='blood', fraction=.08):
    marked = [witness, 'index']
    return {'source': marked, 'sample': h.sample(marked, {}, material, collection),
            'method': {'revision': 1}, 'reference': 'NC_012920.1', 'reference_verification': 'md5',
            'alignment_assembly': 'GRCh38', 'created_at': '2026-12-01',
            'variants': [{'status': 'supported', 'position': 1169, 'ref': 'G', 'alt': 'A',
                          'depth': 200, 'forward_alt': 9, 'reverse_alt': 7, 'fraction': fraction}]}


class MitochondrialHistory(unittest.TestCase):
    def test_passport_date_precision_and_previous_sample(self):
        initial = result('alignment A')
        passport = h.passport(initial)
        self.assertEqual(('blood', '2025-11', 'month', '2026-12-01'), tuple(passport[k] for k in (
            'material', 'collection_date', 'date_precision', 'processed_at')))
        self.assertEqual(h.sample(['alignment A', 'new index'], initial)['id'], passport['id'])
        self.assertIsNone(h.sample(['alignment B', 'idx'], initial)['collection_date'])
        with self.assertRaises(ValueError):
            h.sample(['alignment B'], {}, 'wrong', '2025-11')
        with self.assertRaises(ValueError):
            h.sample(['alignment B'], {}, 'blood', '2025-02-30')

    def test_distinct_samples_and_exact_variant_only(self):
        first, last = result('A'), result('B', '2026-01-01', fraction=.12)
        current = h.transition(first, last)
        self.assertEqual(2, len(h.history(current)))
        self.assertEqual('comparable', h.comparisons(current)[0]['status'])
        self.assertEqual(.08, h.comparisons(current)[0]['read_fractions'][0]['previous_fraction'])
        self.assertEqual('no_comparable_alleles', h.comparison(first, {**last, 'variants': []})['reasons'][0])
        self.assertIn('material_differs', h.comparison(first, result('B', '2026-01-01', 'saliva'))['reasons'])
        self.assertIn('same_sample', h.comparison(first, result('A', '2026-01-01'))['reasons'])
        self.assertIn('method_differs', h.comparison(first, {**last, 'method': {'version': 2}})['reasons'])
        self.assertEqual(1, len(h.transition(current, {**last, 'created_at': '2026-12-05'})['history']))
