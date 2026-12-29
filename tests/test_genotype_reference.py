"""A genotype key explains sequence letters without inventing normality."""
from __future__ import annotations

import copy
import json
import shutil
import unittest
from unittest import mock

import support  # noqa: F401
import gene_card_support
from scholion import core, i18n
from scholion.genotype_reference import describe, finding, from_reading, lines
from scholion.panel_reference import attach_finding_biology, genome_context, reference_lines


class ReferenceExamples(unittest.TestCase):
    def test_exact_known_frame_is_reused_and_nonliteral_readings_are_refused(self):
        known = describe('rs268')
        frame = known['frames'][0]
        row = {'rsid': 'rs268', 'chrom': '8', 'pos': '100',
               'ref': frame['reference'], 'alt': frame['alternatives'][0]}
        self.assertEqual(known, finding(row, frame['assembly'].split(' / ')[0], known))
        reading = {'source': 'vcf', 'confidence': 'called', 'variant_identity': {
            'assembly': 'GRCh38', 'chrom': '8', 'pos': 100, 'ref': 'A', 'alternatives': ('G',)}}
        self.assertEqual({}, from_reading('rs268', reading))

    def test_clinical_finding_uncurated_alleles_use_the_same_reference_key(self):
        from scholion import finding_context
        row = {'gene': 'SYNTHETIC', 'rsid': 'rs999999999999', 'chrom': '2', 'pos': '100',
               'ref': 'G', 'alt': 'A', 'genotype': '0/1', 'clnsig': 'Pathogenic'}
        original = {'status': 'verified', 'raw_genotype': '1|2', 'alleles': ['T', 'A'],
                    'source_reading': {'reference': 'G', 'alternatives': ['T', 'A'],
                                       'depth': 37, 'genotype_quality': 99}}
        with mock.patch.object(finding_context, '_source_calls', return_value={
                finding_context._finding_key(row): original}):
            finding_context.attach([row], personal_vcf='synthetic.vcf')
        attach_finding_biology([row], 'GRCh38')
        nested = row['gene_contexts'][0]
        guide = nested['reference_context']['genotype_reference']
        self.assertEqual(guide['frames'][0]['reference'], 'G')
        self.assertEqual(guide['frames'][0]['alternatives'], ['T', 'A'])
        self.assertEqual(len(guide['frames'][0]['rows']), 6)
        self.assertEqual(guide['study_examples'], [])
        self.assertTrue(guide['record_url'].endswith(row['rsid']))
        self.assertIn('G/G', ' '.join(reference_lines(nested)))
        self.assertEqual(37, row['personal_context']['source_reading']['depth'])
        self.assertEqual('TA', row['display_genotype'])
        if shutil.which('node'):
            script = gene_card_support.javascript()+'const row='+json.dumps(row)+';'
            script += 'const messages='+json.dumps(i18n.CATALOGUES)+';'
            script += r'''
const assert=require('node:assert/strict');
const esc=x=>String(x??''),levelChip=String,geneticBriefHtml=()=>'';
for(const lang of ['en','ru']){
 const t=(key,args={})=>Object.entries(args).reduce((s,[k,v])=>s.replaceAll('{'+k+'}',v),messages[lang][key]||key);
 const options={t,escape:esc,grade:String};
 for(const register of ['patient','clinician']){
   const component=ScholionGeneCards.create({...options,register:()=>register,formatDate:esc,passport:()=>'',authorNote:()=>'',clinicalBasis:()=>''});
   const merged={...row,...row.gene_contexts[0],personal_context:row.personal_context};
   const model=ScholionGeneCards.project(merged,options);
   assert.equal(model.depth,37);
   assert.equal(model.genotypeQuality,99);
   assert.equal(model.genotype,'TA');
   const panel=component.render(merged), clinical=component.findings(row);
   for(const html of [panel,clinical]){
      assert.ok(html.includes('data-genotype-reference>'));
      assert.ok(html.includes('G/G')&&html.includes('G/T')&&html.includes('T/A')&&html.includes('A/A'));
      assert.ok(html.includes('37')&&html.includes('99'));
      assert.ok(html.includes(row.rsid));
   }
 }
}
'''
            result = gene_card_support.run(script, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_resolved_non_catalogue_locus_can_describe_its_own_frame(self):
        reading = {'source': 'vcf', 'confidence': 'called', 'genotype': 'GA',
                   'variant_identity': {'assembly': 'GRCh38', 'chrom': '2', 'pos': 100,
                                        'ref': 'G', 'alternatives': ['A']}}
        self.assertEqual('G/A', from_reading('rs999999999999', reading)['frames'][0]['rows'][1]['genotype'])
        self.assertEqual({}, from_reading('rs999999999999', {**reading, 'conflict': True}))
        self.assertEqual({}, from_reading('rs999999999999', {**reading, 'confidence': 'assumed_ref'}))
        from scholion.personal_meaning import attach
        row = attach({'gene': 'SYNTHETIC', 'rsid': 'rs999999999999', 'reading': reading,
                      'reference_context': {'gene_function': 'Synthetic'}})
        self.assertTrue(row['reference_context']['genotype_reference']['frames'])

    def test_legacy_map_requires_verified_current_sample_original_call(self):
        import gzip
        import tempfile
        from pathlib import Path
        from scholion import genome, finding_context
        from scholion.genotype_reference import attach_mapped_longevity_readings
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            connected = folder / 'calls.vcf.gz'
            connected.touch()
            prepared = folder / 'longevity_sites.vcf.gz'
            with gzip.open(prepared, 'wt', encoding='utf-8') as stream:
                stream.write('#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYN\n')
                stream.write('2\t100\t.\tG\tA\t50\tPASS\t.\tGT:DP\t0/1:37\n')
            (folder/'longevity_rsmap.json').write_text(json.dumps({'2:100':'rs123'}), encoding='utf-8')
            rows = [{'rsid':'rs123', 'genotype':'GA', 'reference_context':{}}]
            witness = {'status':'verified','raw_genotype':'0/1','alleles':['G','A'],
                       'source_reading':{'reference':'G','alternatives':['A'],'depth':37,'genotype_quality':99}}
            with mock.patch.object(genome,'vcf_path',return_value=connected), \
                 mock.patch.object(genome,'_index_usable',return_value=True), \
                 mock.patch.object(genome,'assembly_of',return_value='GRCh38'), \
                 mock.patch.object(genome,'samples_of',return_value=['SYN']), \
                 mock.patch.object(genome,'sample_index',return_value=0), \
                 mock.patch.object(finding_context,'_source_calls',return_value={('2','100','G','A'):witness}), \
                 mock.patch.object(core,'patient_source_allowed',return_value=True):
                attach_mapped_longevity_readings(rows)
                self.assertEqual(rows[0]['reference_context']['genotype_reference']['frames'][0]['reference'],'G')
                self.assertEqual(rows[0]['depth'],37)
                wrong = [{'rsid':'rs123','genotype':'AA','reference_context':{}}]
                attach_mapped_longevity_readings(wrong)
                self.assertEqual({}, wrong[0]['reference_context'])
                foreign = [{'rsid':'rs123','genotype':'GA','reference_context':{}}]
                with mock.patch.object(genome,'samples_of',side_effect=[['SYN'],['OTHER']]):
                    attach_mapped_longevity_readings(foreign)
                self.assertEqual({}, foreign[0]['reference_context'])

    def test_recorded_variant_frame_is_independent_of_personal_reading(self):
        row = {'chrom': '2', 'pos': 100, 'ref': 'GA', 'alt': 'G', 'genotype': '0/1'}
        guide = finding(row, 'GRCh38')
        self.assertEqual([item['genotype'] for item in guide['frames'][0]['rows']], ['GA/GA', 'GA/G', 'G/G'])
        self.assertEqual([], guide['study_examples'])
        self.assertEqual({}, finding(row, None))
        self.assertEqual({}, finding({**row, 'alt': '<DEL>'}, 'GRCh38'))

    def test_reversed_reference_changes_the_examples_not_their_clinical_rank(self):
        for ref, alt in [('C', 'G'), ('G', 'C')]:
            with mock.patch.object(core, 'loci', return_value={'loci': {
                    'rs123': {'gene': 'SYNTHETIC', 'pos': 100, 'ref': ref, 'alt': alt}}}):
                guide = describe('rs123', 'SYNTHETIC')
            rows = guide['frames'][0]['rows']
            self.assertEqual([(r['genotype'], r['kind']) for r in rows], [
                (ref+'/'+ref, 'reference_homozygous'),
                (ref+'/'+alt, 'heterozygous'), (alt+'/'+alt, 'alternative_homozygous')])
            self.assertEqual(guide['scope'], 'sequence_reference_not_personal_reading')
            self.assertEqual(guide['study_examples'], [])
            self.assertNotIn('effect', rows[-1])
            self.assertIsNone(guide['frames'][0]['checked_on'])

    def test_explicit_build_mapping_can_reverse_which_allele_is_reference(self):
        locus = {'pos': 100, 'pos_grch37': 90, 'ref': 'A', 'alt': 'G',
                 'assembly_alleles': {'GRCh37': {'ref': 'G', 'alt': 'A', 'position': 90,
                                      'source': 'https://example.org/synthetic-record'}}}
        with mock.patch.object(core, 'loci', return_value={'loci': {'rs123': locus}}):
            guide = describe('rs123')
        self.assertEqual([f['rows'][0]['genotype'] for f in guide['frames']], ['A/A', 'G/G'])
        locus['assembly_alleles']['GRCh37']['position'] = 91
        with mock.patch.object(core, 'loci', return_value={'loci': {'rs123': locus}}):
            self.assertEqual(len(describe('rs123')['frames']), 1)

    def test_multiallelic_position_keeps_two_different_alternatives_heterozygous(self):
        guide = describe('rs4588', 'GC')
        for frame in guide['frames']:
            self.assertEqual(len(frame['rows']), 10)
            self.assertEqual(next(r['kind'] for r in frame['rows'] if r['genotype']=='A/C'), 'heterozygous')
            self.assertEqual(frame['reference'], 'G')
            self.assertTrue(frame['source'])
            self.assertTrue(frame['checked_on'])

    def test_unknown_and_non_snp_inputs_cannot_invent_an_allele_key(self):
        self.assertEqual(describe(''), {})
        self.assertEqual(describe('rs999999999999'), {})
        for ref, alt in [('A', 'AT'), ('A', 'A'), ('N', 'G')]:
            with mock.patch.object(core, 'loci', return_value={'loci': {
                    'rs123': {'pos': 100, 'ref': ref, 'alt': alt}}}):
                self.assertEqual(describe('rs123'), {})

    def test_bad_sequence_passport_never_falls_back_to_catalogue_letters(self):
        locus = copy.deepcopy(core.loci()['loci']['rs4588'])
        for frame in locus['allele_identity']['builds'].values():
            frame['sequence_reference'] = 'T'
        with mock.patch.object(core, 'loci', return_value={'loci': {'rs4588': locus}}):
            self.assertEqual(describe('rs4588', 'GC'), {})

    def test_changed_source_withholds_study_comparisons_but_keeps_sequence_key(self):
        locus = copy.deepcopy(core.loci()['loci']['rs13217795'])
        locus['note'] = 'Synthetic changed witness'
        with mock.patch.object(core, 'loci', return_value={'loci': {'rs13217795': locus}}), \
             mock.patch('scholion.knowledge_provenance.record', return_value={'record_digest': 'changed'}):
            guide = describe('rs13217795', 'FOXO3')
        self.assertTrue(guide['frames'])
        self.assertEqual(guide['study_examples'], [])

    def test_study_descriptions_are_conditional_and_keep_sources_and_limits(self):
        guide = describe('rs13217795', 'FOXO3')
        self.assertTrue(guide['study_examples'])
        self.assertTrue(guide['study_sources'])
        self.assertTrue(guide['study_limitations'])
        self.assertTrue(guide['study_notice'])
        self.assertEqual({r['genotype'] for r in guide['study_examples']}, {'CC', 'CT', 'TT'})
        self.assertFalse(describe('rs13217795', 'OTHER')['study_examples'])

    def test_reference_context_and_text_share_the_key_without_a_personal_reading(self):
        for language in ('en', 'ru'):
            with mock.patch.dict('os.environ', {'SCHOLION_LANG': language}):
                row = genome_context('SLCO1B1', 'rs4149056')
                guide = row['reference_context']['genotype_reference']
                self.assertEqual(guide['frames'][0]['rows'][0]['genotype'], 'T/T')
                self.assertNotIn('genotype', row)
                output = '\n'.join(reference_lines(row))
                self.assertIn(guide['title'], output)
                self.assertIn('C/C', output)
                self.assertNotIn(guide['notice'], output)
                self.assertEqual(lines({}), [])

    @unittest.skipUnless(shutil.which('node'), 'requires the actual shared component')
    def test_both_languages_and_registers_keep_examples_apart_from_unread_personal_data(self):
        for language in ('en', 'ru'):
            with mock.patch.dict('os.environ', {'SCHOLION_LANG': language}):
                row = genome_context('FOXO3', 'rs13217795')
            row['reading'] = {'confidence': 'assumed_ref', 'genotype': 'CC'}
            row['read'] = False
            script = 'const cards=require('+json.dumps(str(support.SRC/'scholion/web/gene-cards.js'))+');\n'
            script += 'const row='+json.dumps(row)+';const messages='+json.dumps(i18n.CATALOGUES[language])+';\n'
            script += r'''
const assert=require('node:assert/strict');
const escape=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const t=(k,a={})=>Object.entries(a).reduce((s,[key,v])=>s.replaceAll('{'+key+'}',v),messages[k]||k);
for(const register of ['patient','clinician']) {
  const component=cards.create({t,escape,grade:escape,formatDate:escape,register:()=>register,passport:()=>'',authorNote:()=>'',clinicalBasis:()=>''});
  const before=JSON.stringify(row);const html=component.render(row);
  assert.ok(html.includes('data-genotype-reference'));
  assert.ok(html.includes('C/C')&&html.includes('C/T')&&html.includes('T/T'));
  assert.ok(!html.includes(row.reference_context.genotype_reference.notice));
  assert.ok(!html.includes(row.reference_context.genotype_reference.ploidy_notice));
  assert.ok(!html.includes('gene-card-genotype">CC<'));
  assert.equal(cards.project(row).genotype,'');
  assert.equal(JSON.stringify(row),before);
  const gene=component.render({gene:'SYNTHETIC',reference_context:row.reference_context});
  assert.ok(!gene.includes('data-genotype-reference'));
}
'''
            result = gene_card_support.run(script, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
