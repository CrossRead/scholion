"""Reviewed system memberships remain references, including with no personal call."""
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import core, system_gene_membership as memberships
from scholion.engine import system_panels
from scholion.format_system import _system_gene_row
from scholion.i18n import lang, set_lang


class SystemGeneMembership(unittest.TestCase):
    def test_existing_cardiac_membership_keeps_its_reviewed_source(self):
        gene = {'systems': ['cardio'], 'positions': {}, 'reason': 'reviewed',
                'sources': ['https://example.test']}
        with patch.object(core, '_read_knowledge', return_value={'genes': {'SYNTHETIC': gene}}), \
             patch('scholion.secondary_findings.cardiac_membership', return_value={'SYNTHETIC': []}):
            self.assertEqual(gene, memberships.catalogue()['genes']['SYNTHETIC'])

    def test_catalogue_links_resolve_to_the_exact_gene_and_system(self):
        domains = {entry['key'] for entry in system_panels.domains()}
        annotations = core._read_knowledge('thematic_variant_annotations.json')['variants']
        index = system_panels.genes_index()
        for gene, spec in memberships.catalogue()['genes'].items():
            with self.subTest(gene=gene):
                self.assertTrue(spec['sources'] and spec['reason'])
                self.assertTrue(set(spec['systems']) <= domains)
                self.assertTrue(set(spec['systems']) <= set(index[gene]))
                for rsid, systems in spec['positions'].items():
                    self.assertTrue(memberships.position_matches(gene, rsid, annotations))
                    if rsid in annotations:
                        self.assertEqual(annotations[rsid]['gene'], gene)
                    self.assertTrue(set(systems) <= set(spec['systems']))

    def test_every_membership_survives_without_a_genotype_in_both_languages(self):
        original = lang()
        self.addCleanup(set_lang, original)
        with patch.object(memberships.genome, 'available', return_value={'ready': False}), patch.object(
                core, 'profile_genotypes', return_value={}):
            for language in ('ru', 'en'):
                set_lang(language)
                book = memberships.catalogue()['genes']
                for system in {key for spec in book.values() for key in spec['systems']}:
                    gen = {'rows': [], 'finding_count': 0}
                    memberships.attach(system, gen)
                    expected = {(g, rs) for g, spec in book.items() if system in spec['systems']
                                for rs in ([k for k, systems in spec['positions'].items() if system in systems] or [''])}
                    actual = gen['membership_rows']
                    self.assertEqual(expected, {(r['gene'], r['rsid']) for r in actual})
                    self.assertEqual(len(actual), len(expected))
                    self.assertEqual([], gen['rows'])
                    self.assertEqual(0, gen['finding_count'])
                    for row in actual:
                        self.assertFalse((row.get('reading') or {}).get('read'))
                        spec = book[row['gene']]
                        evidence = spec.get('system_evidence', {}).get(system, spec)
                        self.assertIn(evidence['reason'], _system_gene_row(row, 'patient'))

    def test_variant_scope_and_existing_cards(self):
        row = {'gene':'APRT', 'rsid':'rs104894507', 'genotype':{'genotype':'AG'}}
        gen = {'positions':[row]}
        memberships.attach('renal', gen)
        self.assertIn('system_membership', row)
        self.assertEqual('AG', row['genotype']['genotype'])
        self.assertNotIn('APRT', [r['gene'] for r in gen['membership_rows']])
        book = memberships.catalogue()['genes']
        self.assertIn('gonads', book['CYP1B1']['systems'])
        self.assertNotIn('rs28936700', book['CYP1B1']['positions'])

    def test_system_context_uses_observed_markers_without_changing_score(self):
        domain = system_panels._domain('renal')
        measurements = {'phosphorus': {'key': 'phosphorus', 'value': 0.9,
                                       'date': '2026-10-01', 'series': []}}
        result = system_panels._labs_layer(domain, {'score': 75, 'total': 2}, measurements)
        self.assertEqual((75, 2), (result['score'], result['total']))
        self.assertEqual([measurements['phosphorus']], result['current_markers'])
        self.assertEqual([], system_panels._labs_layer(domain, {}, {})['current_markers'])
        self.assertEqual(result['current_markers'], system_panels._labs_layer(domain, None, measurements)['current_markers'])

    def test_exact_positions_and_reasons_remain_scoped(self):
        book = memberships.catalogue()['genes']
        for g, rs, system in [('GCKR', 'rs1260326', 'lipids'), ('TM6SF2', 'rs58542926', 'lipids'),
                              ('WNT16', 'rs2707466', 'musculoskeletal')]:
            self.assertIn(system, book[g]['positions'][rs])
            self.assertTrue(memberships.position_matches(g, rs, {}))
            self.assertFalse(memberships.position_matches('OTHER', rs, {}))
        for g, entry in book.items():
            if len(entry['systems']) > 1:
                evidence = entry['system_evidence']
                self.assertEqual(set(entry['systems']), set(evidence), g)
                self.assertEqual(len(evidence), len({e['reason'] for e in evidence.values()}), g)

    def test_conflicting_coordinates_cannot_supply_an_exact_position(self):
        locus = {"gene": "SYN", "chrom": "1", "pos": 10, "ref": "A", "alt": "C"}
        with patch.object(core, 'loci', return_value={"loci": {"rs1": locus}}):
            self.assertFalse(memberships.position_matches("SYN", "rs1", {"rs1": {**locus, "pos": 11}}))
            self.assertTrue(memberships.position_matches("SYN", "rs1", {"rs1": locus}))

    def test_reassigned_position_falls_back_to_its_gene_reference(self):
        with patch.object(memberships, 'catalogue_records', return_value={'rs104894507': {'gene': 'OTHER'}}):
            genetics = {}
            memberships.attach('renal', genetics)
        rows = [r for r in genetics['membership_rows'] if r['gene'] == 'APRT']
        self.assertEqual([(r['unit'], r['rsid']) for r in rows], [('gene', '')])
        self.assertNotIn('reading', rows[0])
