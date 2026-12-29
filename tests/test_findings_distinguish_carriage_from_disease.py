"""A classification is about a variant; personal meaning needs inheritance."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import gene_card_support
from scholion import finding_context as context, genome, i18n
from scholion.format_genome import clinvar_report


def hit(gt='0/1', gene='GENE', pos='100', **extra):
    return {**dict(gene=gene, chrom='2', pos=pos, ref='G', alt='A', genotype=gt,
                   clnsig='Pathogenic', clndn='Disease', rsid='rsSynthetic'), **extra}


def assertion(mode='AR', classification='Definitive', disease='Disease'):
    return dict(moi_code=mode, classification=classification, disease=disease)


class FindingMeaning(unittest.TestCase):
    def setUp(self):
        self.addCleanup(i18n.set_lang, i18n.lang())
        i18n.set_lang('en')

    def annotate(self, rows, assertions=None):
        with mock.patch.object(context, '_reference', return_value={
                'GENE': assertions if assertions is not None else [assertion()]}):
            return context.attach(rows)

    def test_one_recessive_copy_is_carriage_without_a_diagnosis(self):
        for gt in ('0/1', '1/0', '0|1', '1|0'):
            rows = [hit(gt)]; self.annotate(rows)
            p = rows[0]['personal_context']
            self.assertEqual('carrier_context', p['status'])
            self.assertEqual('heterozygous', p['zygosity'])
            self.assertFalse(p['diagnosis_established'])
            self.assertEqual(1, p['alternative_copies'])

    def test_scalar_and_indel_calls_expose_literal_reading_without_changing_legacy_gt(self):
        for raw, ref, alt, expected in (('0/1', 'G', 'A', 'GA'),
                                         ('1|0', 'G', 'A', 'AG'),
                                         ('0/0', 'G', 'A', 'GG'),
                                         ('1', 'G', 'A', 'A'),
                                         ('0/1', 'G', 'GA', 'G/GA'),
                                         ('0/2', 'G', 'A', ''),
                                         ('./1', 'G', 'A', ''),
                                         ('0/1', 'G', '<DEL>', '')):
            with self.subTest(raw=raw, ref=ref, alt=alt):
                rows = [hit(raw, ref=ref, alt=alt)]
                self.annotate(rows)
                row = rows[0]
                self.assertEqual(raw, row['genotype'])
                self.assertEqual(expected, row['display_genotype'])
                self.assertEqual(expected, row['personal_context']['display_genotype'])
                self.assertEqual(raw, row['personal_context']['raw_genotype'])
                self.assertNotEqual(raw, context.display_call(row))

    def test_original_multiallelic_calls_are_not_replaced_by_split_ref_indices(self):
        from unittest.mock import patch
        rows = [hit('0/1', ref='G', alt='A')]
        context._source_calls_indexed.cache_clear()
        self.addCleanup(context._source_calls_indexed.cache_clear)
        vcf_row = ['2', '100', '.', 'G', 'T,A', '50', 'PASS', '.', 'GT:DP', '1|2:30', '0/0:30']
        with patch.object(genome, 'sample_index', return_value=0), \
             patch.object(genome, '_vcf_stamp', return_value=('same-file',)), \
             patch.object(genome, 'contig_name', side_effect=lambda path, chrom: chrom), \
             patch.object(genome, '_have_bcftools', return_value=False), \
             patch.object(genome, '_query_region', return_value=[vcf_row]), \
             patch.object(context, '_reference', return_value={'GENE': [assertion()]}):
            context.attach(rows, personal_vcf='synthetic.vcf')
        result = rows[0]['personal_context']
        self.assertEqual('TA', result['display_genotype'])
        self.assertEqual('1|2', result['raw_genotype'])
        self.assertEqual(1, result['alternative_copies'])
        self.assertEqual('verified', result['allele_display_status'])
        self.assertEqual('0/1', rows[0]['genotype'])
        self.assertIn('TA', clinvar_report({'status': 'ok', 'count': 1, 'hits': rows}))
        self.assertNotIn('0/1', clinvar_report({'status': 'ok', 'count': 1, 'hits': rows}))

        # A second conflicting source call must not be rendered as letters.
        context._source_calls_indexed.cache_clear()
        with patch.object(genome, 'sample_index', return_value=0), \
             patch.object(genome, '_vcf_stamp', return_value=('changed-file',)), \
             patch.object(genome, 'contig_name', side_effect=lambda path, chrom: chrom), \
             patch.object(genome, '_have_bcftools', return_value=False), \
             patch.object(genome, '_query_region', return_value=[vcf_row, [*vcf_row[:9], '0/2:30']]), \
             patch.object(context, '_reference', return_value={'GENE': [assertion()]}):
            context.attach(rows, personal_vcf='synthetic.vcf')
        self.assertEqual('', rows[0]['display_genotype'])
        self.assertEqual('unresolved', rows[0]['personal_context']['allele_display_status'])

    def test_indexed_source_matches_exact_sample_and_fails_closed(self):
        context._source_calls_indexed.cache_clear()
        self.addCleanup(context._source_calls_indexed.cache_clear)
        good = ['2', '100', '.', 'G', 'T,A', '50', 'PASS', '.', 'GT:DP:GQ:FT',
                '0/0:30:60:PASS', '1|2:31:70:PASS']
        rejected_filter = [*good[:6], 'FAIL', *good[7:]]
        rejected_sample = [*good[:10], '1|2:31:70:FAIL']
        elsewhere = ['2', '101', *good[2:]]
        raw = '\n'.join('\t'.join(row) for row in
                        [good, rejected_filter, rejected_sample, elsewhere, ['invalid']])
        bad_position = hit(pos='invalid')
        row = hit()
        with mock.patch.object(genome, 'sample_index', return_value=1) as column, \
             mock.patch.object(genome, '_vcf_stamp', return_value=('revision-a',)) as stamp, \
             mock.patch.object(genome, 'contig_name', side_effect=lambda path, chrom: chrom), \
             mock.patch.object(genome, '_have_bcftools', return_value=True), \
             mock.patch.object(genome, '_index_usable', return_value=True), \
             mock.patch.object(genome, 'engine_pin', return_value='bcftools'), \
             mock.patch.object(context.subprocess, 'run', return_value=mock.Mock(returncode=0, stdout=raw)) as reader, \
             mock.patch.object(context, '_reference', return_value={'GENE': [assertion()]}):
            context.attach([row, bad_position], personal_vcf='synthetic-indexed.vcf')
            result = row['personal_context']
            self.assertEqual(('TA', '1|2', 1), (result['display_genotype'], result['raw_genotype'], result['alternative_copies']))
            self.assertEqual(70, result['source_reading']['genotype_quality'])
            self.assertTrue(any('70' in line for line in context.lines(row)))
            self.assertIn('2:100-100', reader.call_args.args[0])
            self.assertEqual({}, context._source_calls([bad_position], 'synthetic-indexed.vcf'))

            # A positive call cannot survive an input revision or an unsuccessful reader.
            stamp.return_value = ('revision-b',)
            reader.return_value = mock.Mock(returncode=1, stdout=raw)
            self.assertEqual({}, context._source_calls([row], 'synthetic-indexed.vcf'))
            reader.side_effect = OSError('unavailable')
            self.assertEqual({}, context._source_calls([row], 'synthetic-indexed.vcf'))
            reader.side_effect = None
            reader.return_value = mock.Mock(returncode=0, stdout=raw)
            stamp.side_effect = [('revision-c',), ('changed-during-read',)]
            self.assertEqual({}, context._source_calls([row], 'synthetic-indexed.vcf'))
            stamp.side_effect = None
            column.return_value = None
            self.assertEqual({}, context._source_calls([row], 'synthetic-indexed.vcf'))

    def test_mismatch_in_original_copy_count_and_condition_scope_stays_explicit(self):
        called = {'status': 'verified', 'raw_genotype': '0/1', 'alleles': ['G', 'A'],
                  'source_reading': {'reference': 'G', 'alternatives': ['A']}}
        row = hit('', zygosity='hom')
        reading = context._reading(row, called)
        self.assertFalse(reading['allele_identity_supported'])
        self.assertEqual('', reading['display_genotype'])
        self.assertNotIn('source_reading', reading)
        self.assertEqual('AG', context.display_call({'genotype': 'A/G'}))
        catalogue = {'_meta': {'version': 'synthetic', 'source': 'https://example.test'},
                     'genes': {'GENE': {'conditions': [{'omim': '123456', 'phenotype': 'Disease', 'inheritance': 'AR'}]}}}
        row = hit(scope_condition='123456', report_rule='biallelic', inheritance='AR')
        self.assertEqual(['AR'], context._inheritance(row, {}, catalogue)['modes'])
        with mock.patch('scholion.variant_annotations.needs_source_review', return_value=True):
            context.attach([row], catalogue)
        self.assertEqual('reference_review', row['personal_context']['status'])

    def test_nested_gene_context_never_promotes_the_original_vcf_index(self):
        from scholion import panel_reference
        from scholion import personal_meaning
        row = hit('0/1', gene='SNUPN', rsid='rs123', depth=40)
        with mock.patch.object(context, '_source_calls', return_value={
                context._finding_key(row): {'status': 'verified', 'raw_genotype': '0/1', 'alleles': ['G', 'A']}}):
            context.attach([row], personal_vcf='synthetic.vcf')
        with mock.patch.object(panel_reference, '_matches_catalogue_allele', return_value=True), \
             mock.patch.object(personal_meaning, 'attach') as attach:
            panel_reference.attach_finding_biology([row], 'GRCh38')
        item = row['gene_contexts'][0]
        self.assertEqual('GA', item['genotype'])
        self.assertEqual('0/1', item['raw_genotype'])
        self.assertEqual('GA', item['reading']['genotype'])
        self.assertEqual('0/1', item['reading']['raw_genotype'])
        self.assertEqual('GA', attach.call_args.args[0]['reading']['genotype'])
        self.assertEqual('0/1', row['genotype'])

    def test_two_rows_are_not_assumed_to_be_in_trans_even_when_each_is_phased(self):
        for other in ('0/1', '0|1', '1/1'):
            rows = [hit(), hit(other, pos='200')]; self.annotate(rows)
            self.assertEqual('phase_unresolved', rows[0]['personal_context']['status'])
        rows = [hit(), {**hit(), 'chrom': 'chr2'}]
        self.annotate(rows)
        self.assertEqual('carrier_context', rows[0]['personal_context']['status'])

    def test_filtered_rows_do_not_supply_a_second_allele(self):
        rows = [hit(), hit(pos='200', filter='LowQual')]; self.annotate(rows)
        self.assertEqual('carrier_context', rows[0]['personal_context']['status'])
        self.assertEqual('reading_unresolved', rows[1]['personal_context']['status'])

    def test_homozygous_dominant_x_linked_and_incomplete_calls_are_separate(self):
        for gt, mode, expected in [('1/1', 'AR', 'recessive_review'),
                ('0/1', 'AD', 'dominant_review'), ('0/1', 'XL', 'x_linked_review'),
                ('1', 'XL', 'x_linked_review'), ('1', 'AR', 'reading_unresolved'),
                ('0/.', 'AR', 'reading_unresolved'), ('0/0', 'AR', 'reading_unresolved'),
                ('0/2', 'AR', 'reading_unresolved'), ('1/2', 'AR', 'reading_unresolved')]:
            with self.subTest(gt=gt, mode=mode):
                rows = [hit(gt)]; self.annotate(rows, [assertion(mode)])
                self.assertEqual(expected, rows[0]['personal_context']['status'])

    def test_condition_matching_does_not_borrow_another_diseases_inheritance(self):
        refs = [assertion('AR'), assertion('AD', disease='Other disease')]
        rows = [hit()]; self.annotate(rows, refs)
        self.assertEqual('carrier_context', rows[0]['personal_context']['status'])
        self.assertEqual('condition', rows[0]['personal_context']['inheritance']['scope'])
        rows = [hit()]; rows[0]['clndn'] = 'GENE-related_disorder'
        self.annotate(rows, refs)
        self.assertEqual('inheritance_mixed', rows[0]['personal_context']['status'])

    def test_missing_or_only_weak_evidence_never_invents_carriage(self):
        for refs in ([], [assertion(classification='Limited')],
                     [assertion(classification='Disputed')]):
            rows = [hit()]; self.annotate(rows, refs)
            self.assertEqual('inheritance_unknown', rows[0]['personal_context']['status'])
        rows = [hit()]; self.annotate(rows, [assertion(), assertion('AD', 'Supportive')])
        self.assertEqual('inheritance_mixed', rows[0]['personal_context']['status'])
        for classification in ('Disputed', 'Disputed Evidence', 'Refuted', 'Refuted Evidence'):
            rows = [hit()]; self.annotate(rows, [assertion(), assertion('AD', classification)])
            self.assertEqual('carrier_context', rows[0]['personal_context']['status'])
        rows = [hit(gene='GENE|OTHER')]; self.annotate(rows)
        self.assertEqual('inheritance_unknown', rows[0]['personal_context']['status'])

    def test_drug_risk_protective_and_conflicting_labels_do_not_become_monogenic_findings(self):
        for sig in ('drug_response', 'risk_factor', 'protective', 'association',
                    'Uncertain_significance', 'Conflicting_classifications_of_pathogenicity'):
            rows = [{**hit(), 'clnsig': sig}]; self.annotate(rows)
            self.assertEqual('classification_only', rows[0]['personal_context']['status'])
            text = context.lines(rows[0])
            self.assertEqual(2, len(text))
            self.assertIn(rows[0]['personal_context']['inclusion_reason'], text)
            self.assertIn('GA', text[1])
            self.assertNotIn('0/1', text[1])
            self.assertNotIn(rows[0]['personal_context']['summary'], text)
        rows = [{**hit(), 'clnsig': 'External classification', 'tier': 'unknown_source_category'}]
        self.annotate(rows)
        self.assertEqual(i18n.t('finding.reason.uncertain'), rows[0]['personal_context']['inclusion_reason'])
        self.assertNotIn('⟦', rows[0]['personal_context']['inclusion_reason'])

    def test_verified_acmg_zygosity_is_used_without_inventing_a_raw_genotype(self):
        row = {**hit(), 'genotype': '', 'zygosity': 'het', 'reportable': 'carrier_only'}
        cat = {'genes': {'GENE': {'inheritance': 'AR', 'phenotype': 'Disease'}}}
        context.attach([row], cat)
        self.assertEqual('carrier_context', row['personal_context']['status'])
        self.assertEqual('', row['personal_context']['genotype'])
        row['reportable'] = 'needs_variant_class'; context.attach([row], cat)
        self.assertEqual('variant_class_review', row['personal_context']['status'])

    def test_one_reading_reuses_clinvar_snapshot_without_sharing_profiles_or_mutable_rows(self):
        from scholion import core
        report = {'status': 'ok', 'count': 1, 'hits': [hit()]}
        with mock.patch.object(genome, '_clinvar_hits_unmemoized', return_value=report) as fetch, \
             mock.patch.object(genome, 'vcf_path', return_value=Path('synthetic.vcf')), \
             mock.patch.object(core, 'profile_dir', return_value=Path('profile-one')):
            with core.reading_session():
                first = genome.clinvar_hits(limit=None)
                first['hits'][0]['gene'] = 'MUTATED'
                second = genome.clinvar_hits(limit=None)
                self.assertEqual('GENE', second['hits'][0]['gene'])
                self.assertEqual(1, fetch.call_count)
                with mock.patch.object(core, 'profile_dir', return_value=Path('profile-two')):
                    genome.clinvar_hits(limit=None)
                self.assertEqual(2, fetch.call_count)
            genome.clinvar_hits(limit=None)
            self.assertEqual(3, fetch.call_count)

    def test_all_findings_option_retains_rows_across_core_cli_and_tool(self):
        from scholion import cli, engine, ouroboros_tools
        report = {'status': 'ok', 'count': 2, 'hits': [hit(), hit(pos='200')]}
        with mock.patch('scholion.engine.genomics._array_only_input', return_value=None), \
             mock.patch('scholion.engine.genomics._input_boundary', return_value=None), \
             mock.patch('scholion.engine.genomics._penetrance_block', return_value={}), \
             mock.patch.object(genome, 'clinvar_normalisation', return_value={'left_aligned': True}), \
             mock.patch.object(genome, 'clinvar_hits', return_value=report) as fetch:
            out = engine.clinvar_findings(0)
            self.assertEqual(2, len(out['hits']))
            fetch.assert_called_with(limit=None)
            parsed = cli.build_parser().parse_args(['clinvar', '--limit', '0'])
            result, _ = cli._cmd_clinvar(parsed)
            self.assertEqual(2, len(result['hits']))
            fetch.assert_called_with(limit=None)
            _, structured = ouroboros_tools._h_clinvar.both(limit=0)
            self.assertEqual(2, len(structured['hits']))
            fetch.assert_called_with(limit=None)

    def test_pagination_cannot_hide_the_second_allele_from_the_context(self):
        with tempfile.TemporaryDirectory() as folder:
            fields = list(hit())
            rows = [hit(), hit(pos='200')]
            Path(folder, 'clinvar_hits.tsv').write_text('\t'.join(fields)+'\n'+
                '\n'.join('\t'.join(str(r[k]) for k in fields) for r in rows)+'\n', encoding='utf-8')
            with mock.patch.object(genome.core, 'genome_bases', return_value=[Path(folder)]), \
                    mock.patch.object(genome, '_clinvar_local_gene_map', return_value={}), \
                    mock.patch.object(context, '_reference', return_value={'GENE': [assertion()]}):
                result = genome.clinvar_hits(limit=1)
            self.assertEqual(2, result['count'])
            self.assertEqual(1, len(result['hits']))
            self.assertEqual({'phase_unresolved': 2}, result['personal_context_counts'])
            self.assertEqual('phase_unresolved', result['hits'][0]['personal_context']['status'])
            basis = result['hits'][0]['finding_trace']
            self.assertEqual(basis['result'], 'phase_unresolved')
            self.assertEqual(basis['line'], 2)
            self.assertFalse(basis['table_digest_checked'])
            self.assertIsNone(basis['reference_version'])

    def test_both_languages_keep_the_same_facts_and_no_untranslated_keys(self):
        for language in ('ru', 'en'):
            i18n.set_lang(language); rows = [hit()]; self.annotate(rows)
            text = clinvar_report({'status': 'ok', 'count': 1, 'hits': rows})
            self.assertIn(i18n.t('finding.zygosity.heterozygous'), text)
            self.assertIn(i18n.t('finding.mode.AR'), text)
            self.assertIn(rows[0]['personal_context']['summary'], text)
            self.assertNotIn('⟦', text)
            self.assertNotIn('🔴', text)

    def test_clinvar_prioritizes_supported_homozygotes_within_tiers_before_limit(self):
        expert = 'reviewed_by_expert_panel'
        single = 'criteria_provided,_single_submitter'
        rows = [
            hit('0/1', rsid='rsHet', review=expert),
            hit('2/2', rsid='rsUnknownAlt', review=single),
            hit('1/1', rsid='rsFiltered', review=single, filter='LowQual'),
            hit('1|1', rsid='rsHomSingle', review=single),
            hit('1/1', rsid='rsHomExpert', review=expert),
            hit('1/1', rsid='rsRisk', review=expert, clnsig='risk_factor'),
        ]
        fields = [*rows[0], 'filter']
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, 'clinvar_hits.tsv').write_text('\t'.join(fields) + '\n' +
                '\n'.join('\t'.join(r.get(k, 'PASS') for k in fields) for r in rows) + '\n',
                encoding='utf-8')
            with mock.patch.object(genome.core, 'genome_bases', return_value=[Path(folder)]), \
                    mock.patch.object(genome, '_clinvar_local_gene_map', return_value={}), \
                    mock.patch.object(context, '_reference', return_value={'GENE': [assertion()]}):
                result = genome.clinvar_hits(limit=4)
        self.assertEqual(6, result['count'])
        self.assertEqual(['rsHomExpert', 'rsHet', 'rsHomSingle', 'rsUnknownAlt'],
                         [h['rsid'] for h in result['hits']])

    def test_xg_phenotype_is_reference_context_for_the_documented_allele_only(self):
        from scholion.panel_reference import attach_finding_biology

        descriptions = []
        for language in ('ru', 'en'):
            i18n.set_lang(language)
            matching = {**hit('1/1', gene=''), 'rsid': 'rs311103', 'ref': 'G', 'alt': 'C'}
            other = {**matching, 'alt': 'A'}
            context.attach([matching, other])
            attach_finding_biology([matching, other])
            self.assertEqual('XG', matching['gene_contexts'][0]['gene'])
            function = matching['gene_contexts'][0]['reference_context']['gene_function']
            self.assertIsInstance(function, str)
            self.assertTrue(function.strip())
            descriptions.append(function)
            self.assertIn('Xg(a−)', matching['clinvar_phenotype']['phenotype'])
            self.assertFalse(matching['personal_context']['diagnosis_established'])
            self.assertEqual('inheritance_unknown', matching['personal_context']['status'])
            self.assertNotIn('clinvar_phenotype', other)
            self.assertEqual([], other['gene_contexts'])
        self.assertNotEqual(*descriptions)

    def test_curated_clinvar_loci_fill_display_context_without_assigning_inheritance(self):
        from scholion.panel_reference import attach_finding_biology

        for rsid, ref, alt, gene in (
                ('rs11185644', 'T', 'C', 'RXRA'),
                ('rs6548238', 'T', 'C', 'TMEM18'),
                ('rs7138803', 'G', 'A', 'FAIM2'),
                ('rs7675998', 'A', 'G', 'NAF1'),
                ('rs7711080', 'T', 'G', None)):
            with self.subTest(rsid=rsid):
                row = {**hit(gene=''), 'rsid': rsid, 'ref': ref, 'alt': alt, 'clnsig': 'association'}
                context.attach([row])
                before = dict(row['personal_context'])
                attach_finding_biology([row])
                self.assertEqual([gene] if gene else [], [c['gene'] for c in row['gene_contexts']])
                self.assertEqual('', row['gene'])
                self.assertEqual(before, row['personal_context'])
                self.assertTrue(row['clinvar_phenotype']['study'].startswith('https://'))

    def test_drug_lookup_keeps_the_context_from_the_full_findings_list(self):
        from scholion.engine.pgx import clinvar_for_drug
        from scholion.format_primitives import _clinvar_block
        from scholion.panel_reference import attach_finding_biology
        rows = [hit(gene='SNUPN', tier='pathogenic'), hit(gene='SNUPN', tier='pathogenic', alt='T')]
        context.attach(rows); attach_finding_biology(rows, 'GRCh38')
        with mock.patch.object(genome, 'clinvar_hits', return_value={'status': 'ok', 'hits': rows}) as lookup, \
                mock.patch('scholion.engine.pgx._rsids_for_genes', return_value={'rsSynthetic': 'SNUPN'}):
            result = clinvar_for_drug('Synthetic drug', {'genes': [{'gene': 'SNUPN'}]})
        lookup.assert_called_once_with(limit=None)
        self.assertEqual(len(result['hits']), 2)
        self.assertEqual([r['genotype_reference'] for r in rows], [r['genotype_reference'] for r in result['hits']])
        self.assertEqual(rows[0]['personal_context'], result['hits'][0]['personal_context'])
        text = _clinvar_block(result)
        self.assertIn(rows[0]['personal_context']['summary'], text)
        self.assertIn(i18n.t('finding.mode.AR'), text)
        self.assertNotIn('🔴', text)
        biology = rows[0]['gene_contexts'][0]['reference_context']['gene_function']
        self.assertLess(text.index(biology), text.index(rows[0]['personal_context']['summary']))

    @unittest.skipUnless(shutil.which('node'), 'Node is required for real renderer probes')
    def test_findings_and_clinvar_render_the_engine_context_without_red_carrier_badges(self):
        page = gene_card_support.source()
        functions = []
        for name in ('geneticPreviewHtml', 'geneticBriefHtml', 'genomeGeneTable', 'genomeFindings', 'renderClinvar', 'renderACMG', 'rxCard'):
            start = page.index('function '+name+'(')
            functions.append(page[start:page.index('\n}', start)+2])
        for language in ('en', 'ru'):
            i18n.set_lang(language); rows = [hit(gene='SNUPN', tier='pathogenic', stars=2)]
            with mock.patch.object(context, '_reference', return_value={'SNUPN': [assertion()]}):
                context.attach(rows)
            from scholion.panel_reference import attach_finding_biology
            attach_finding_biology(rows)
            cv = dict(status='ok', count=1, hits=rows, counts={}, actionable=1)
            xg = {**hit('1/1', gene='', tier='pathogenic', stars=0),
                  'rsid': 'rs311103', 'ref': 'G', 'alt': 'C',
                  'review': 'no_assertion_criteria_provided'}
            context.attach([xg]); attach_finding_biology([xg])
            payload = {'cv': cv, 'xg': xg, 'messages': i18n.CATALOGUES[language]}
            script = """
const fs=require('fs'),{cv,xg,messages}=JSON.parse(fs.readFileSync(0,'utf8'));
const esc=x=>String(x??'').replaceAll('<','&lt;').replaceAll('"','&quot;');
const t=(k,a={})=>Object.entries(a).reduce((s,[k,v])=>s.replaceAll('{'+k+'}',v),messages[k]||k);
const badge=(c,x)=>`<span class="${c}">${x}</span>`,isRsid=()=>true,clnsigText=x=>x,diseaseText=x=>x;
const prsPercentile=()=>'',DISPLAY_MODE='patient',levelChip=x=>`<span>${x||''}</span>`;
const mechanismHtml=()=>'',passportHtml=()=>'',authorNoteHtml=()=>'',clinicalBasisHTML=()=>'';
const SEV={unknown:{cls:'b-unknown',key:'common.unknown'}},rxFold=(a,b,c)=>c||'';
const flagsHTML=()=>'',doseHTML=()=>'',ctxCount=()=>0,contextHtml=()=>'';
"""+'\n'.join(functions)+"""
console.log(JSON.stringify([geneFindingCards(xg),genomeFindings(cv,null,null,null),renderClinvar(cv),renderACMG({status:'ok',carriers:cv.hits}),rxCard({status:'ok',drug:'Synthetic drug',clinvar:cv}),renderClinvar({...cv,count:2})]));
"""
            script = gene_card_support.javascript() + script
            result = gene_card_support.run(script, input=json.dumps(payload),
                                    text=True, capture_output=True, timeout=20)
            self.assertEqual(0, result.returncode, result.stderr)
            xg_html, *findings_html = json.loads(result.stdout)
            visible = xg_html.split('data-gene-annotations')[0]
            self.assertIn('data-gene="XG"', visible)
            self.assertIn(xg['clinvar_phenotype']['phenotype'], visible)
            self.assertIn(i18n.t('web.gene_card.review_stars', n=0), visible)
            self.assertIn(xg['clinvar_phenotype']['source'], xg_html)
            self.assertNotIn('no_assertion_criteria_provided', xg_html)
            self.assertIn('data-clinvar-show-all', findings_html.pop())
            for html in findings_html:
                self.assertIn(rows[0]['personal_context']['summary'], html)
                self.assertIn(i18n.t('finding.zygosity.heterozygous'), html)
                self.assertNotIn('b-critical', html)
                biology = rows[0]['gene_contexts'][0]['reference_context']['gene_function']
                self.assertIn(biology, html)
                self.assertLess(html.index(biology), html.index(rows[0]['personal_context']['inclusion_reason']))
                self.assertLess(html.index(rows[0]['personal_context']['inclusion_reason']), html.index(rows[0]['personal_context']['summary']))
                self.assertEqual(1, html.count(rows[0]['personal_context']['summary']))
                primary = html.split('data-gene-description>')[1].split('</div></div>')[0]
                self.assertNotIn(rows[0]['personal_context']['inclusion_reason'], primary)
                self.assertIn(i18n.t('web.gene_card.meaning.carrier_context'), primary)

    def test_inheritance_snapshot_is_public_and_retains_all_source_witnesses(self):
        book = context.core._read_knowledge('gencc_inheritance.json')
        self.assertEqual(len(book['genes']), book['_meta']['gene_count'])
        self.assertEqual(book['_meta']['source_rows'], sum(
            len(a['submission_ids']) for g in book['genes'].values() for a in g['submissions']))
        self.assertEqual('CC0', book['_meta']['license'].split()[0])
        refs = context._reference()
        for gene in ('CYP27A1', 'PIGQ', 'MLPH', 'SNUPN', 'IRF2BPL'):
            self.assertTrue(refs.get(gene), gene)

    def test_other_inheritance_and_missing_context_stay_explicit(self):
        for mode in ('Mitochondrial', 'Unknown', 'Y-linked inheritance'):
            rows = [hit('1')]; self.annotate(rows, [assertion(mode)])
            self.assertNotEqual('carrier_context', rows[0]['personal_context']['status'])
            self.assertNotIn('⟦', rows[0]['personal_context']['inheritance_label'])
        self.assertEqual([], context.lines({}))
        rows = [hit(alt='A,T')]; self.annotate(rows)
        self.assertEqual('reading_unresolved', rows[0]['personal_context']['status'])

    def test_biology_is_shared_for_coordinate_only_multigene_and_exact_locus_rows(self):
        from scholion.panel_reference import attach_finding_biology
        rows = [hit(gene='SNUPN', rsid='rs.'), hit(gene='IRF2BPL|SNUPN|SNUPN'),
                hit(gene=None, rsid='rs429358'), hit(gene='—')]
        original = [{key: row[key] for key in ('gene', 'rsid', 'genotype', 'pos')} for row in rows]
        attach_finding_biology(rows)
        self.assertEqual(original, [{key: row[key] for key in original[0]} for row in rows])
        first = rows[0]['gene_contexts'][0]
        self.assertEqual('', first['rsid'])
        self.assertEqual('not_curated', first['reference_context']['variant_status'])
        self.assertEqual('E', first['level'])
        self.assertIn('Snurportin', first['reference_context']['gene_function'])
        self.assertEqual(['IRF2BPL', 'SNUPN'], [c['gene'] for c in rows[1]['gene_contexts']])
        self.assertEqual('APOE', rows[2]['gene_contexts'][0]['gene'])
        self.assertEqual([], rows[3]['gene_contexts'])

    def test_regulatory_regions_and_noncoding_transcripts_do_not_become_protein_genes(self):
        from scholion.panel_reference import genome_context, reference_lines
        for language in ('en', 'ru'):
            i18n.set_lang(language)
            region = genome_context('LOC110366355', 'rsSynthetic')
            self.assertEqual('genomic_annotation', region['reference_context']['gene_source_scope'])
            self.assertEqual('regulatory_region', region['reference_context']['function_status'])
            self.assertEqual(i18n.t('reference.region', text=region['reference_context']['gene_function']),
                             reference_lines(region)[0])
            transcript = genome_context('DPYD-AS1', 'rsSynthetic')
            self.assertEqual('noncoding_identity', transcript['reference_context']['function_status'])
            self.assertEqual('E', transcript['level'])
            self.assertNotIn('0/1', transcript['reference_context']['gene_function'])
            alias = genome_context('LOC105374344')
            self.assertEqual('RNF212-DT', alias['reference_context']['canonical_symbol'])

    def test_existing_catalogues_supply_only_an_absent_snapshot_entry(self):
        books = {'gencc_inheritance.json': {'genes': {'GENE': {'submissions': [assertion()]}}},
                 'gencc_gene_disease.json': {'systems': {'x': {'genes': {
                     'GENE': {'submissions': [assertion('AD')]},
                     'OTHER': {'submissions': [assertion('AD')]}}}}},
                 'gencc_panel_assertions.json': {'genes': {'THIRD': {'submissions': [assertion('XL')]}}}}
        with mock.patch.object(context.core, '_read_knowledge', side_effect=lambda n: books[n]):
            refs = context._reference()
        self.assertEqual('AR', refs['GENE'][0]['moi_code'])
        self.assertEqual('AD', refs['OTHER'][0]['moi_code'])
        self.assertEqual('XL', refs['THIRD'][0]['moi_code'])
