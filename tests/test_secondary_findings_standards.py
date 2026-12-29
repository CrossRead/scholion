"""Versioned reporting, independent profile selection and exact condition scope."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import support  # noqa: F401
from scholion import acmg_scan, core, secondary_findings as sf
from test_the_acmg_screen_can_be_run_from_the_package import vcf, personal_row, clinvar_row, table_rows


class SecondaryStandards(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.profile = self.base / 'first'
        self.profile.mkdir()
        self.patch = mock.patch.dict(os.environ, {'SCHOLION_PROFILE_DIR': str(self.profile)})
        self.patch.start()
        self.addCleanup(self.patch.stop)

    @unittest.skipUnless(shutil.which("node"), "requires JavaScript")
    def test_web_selection_reloads_in_place_twice(self):
        page = (support.SRC / "scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("  const acmgBox=$('#acmg-result',root);")
        end = page.index("  const tabs=", start)
        script = r"""
const assert=require('node:assert/strict');
const root={},box={innerHTML:'initial'},classes={innerHTML:''};
const initial={},loading={},apply={},select={},status={};
let selected='acmg',screenRevision=0,refreshes=0;
const $=(s,node)=>{
 if(s==='#acmg-result')return box;
 if(s==='[data-screen-classes]')return classes;
 if(s==='[data-acmg-load]')return box.innerHTML==='initial'?initial:null;
 if(s==='[data-acmg-loading]')return loading;
 if(s==='[data-secondary-apply]')return apply;
 if(s==='[data-secondary-standard]')return select;
 if(s==='[data-secondary-status]')return status;
 return null;
};
const t=key=>key,esc=String,openRecompute=()=>{},showLoader=()=>{};
const viewLifecycle={current:()=>true};
const renderACMG=r=>'rendered:'+r.selection.active;
const renderScreen=r=>r.standard,bindScreen=()=>refreshes++;
const api=async path=>path==='/api/acmg'?{selection:{active:selected}}:{standard:selected};
const post=async(path,body)=>{
 assert.equal(path,'/api/secondary-standard');assert.equal(body.confirm,true);
 selected=body.standard;return {ok:true,changed:true};
};
""" + page[start:end] + r"""
(async()=>{
 await initial.onclick();
 assert.equal(box.innerHTML,'rendered:acmg');
 assert.equal($('[data-acmg-load]',box),null);
 for(const standard of ['romg','acmg']){
  select.value=standard;await apply.onclick();
  assert.equal(box.innerHTML,'rendered:'+standard);
  assert.equal(classes.innerHTML,standard);
 }
 assert.equal(refreshes,2);
})().catch(error=>{console.error(error);process.exitCode=1;});
"""
        result = subprocess.run(["node", "-e", script], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_exact_lists(self):
        options = sf.selection()['available']
        self.assertEqual([(sf.DEFAULT, 84), (sf.ROMG, 69)], [(s['id'], s['gene_count']) for s in options])
        self.assertEqual(84, len(sf.catalogue(sf.DEFAULT)['genes']))
        self.assertEqual(69, len(sf.catalogue(sf.ROMG)['genes']))
        self.assertEqual(80, sum(len(g['conditions']) for g in sf.catalogue(sf.ROMG)['genes'].values()))
        self.assertIn('ABCD1', sf.catalogue(sf.DEFAULT)['genes'])
        self.assertIn('CFTR', sf.catalogue(sf.ROMG)['genes'])
        self.assertTrue(all(v['condition_omim'] for v in sf.catalogue(sf.DEFAULT)['genes'].values()))

    def test_selection_is_profile_local(self):
        self.assertEqual(sf.DEFAULT, sf.active_id())
        self.assertTrue(sf.choose(sf.ROMG)['changed'])
        self.assertEqual(sf.ROMG, sf.active_id())
        other = self.base / 'other'
        other.mkdir()
        with mock.patch.dict(os.environ, {'SCHOLION_PROFILE_DIR': str(other)}):
            self.assertEqual(sf.DEFAULT, sf.active_id())
        self.assertEqual(sf.ROMG, sf.active_id())
        self.assertFalse(sf.choose('unknown')['ok'])
        self.assertEqual(sf.ROMG, sf.active_id())

    def test_cli_without_a_choice_is_read_only(self):
        self.assertEqual(sf.DEFAULT, support.run_json(["secondary-standard"], profile_dir=self.profile)["active"])
        self.assertFalse((self.profile / sf.SELECTION_FILE).exists())
        self.assertTrue(sf.choose(sf.ROMG)["changed"])
        saved = (self.profile / sf.SELECTION_FILE).read_bytes()
        self.assertEqual(sf.ROMG, support.run_json(["secondary-standard"], profile_dir=self.profile)["active"])
        self.assertEqual(saved, (self.profile / sf.SELECTION_FILE).read_bytes())

    def test_rule_withholds_ambiguous_and_wrong_condition(self):
        book = sf.catalogue(sf.ROMG)['genes']['DSP']
        row = {'clndisdb': 'MedGen:C1,OMIM:607450', 'clnsig': 'Likely_pathogenic'}
        self.assertEqual('classification_review', sf.romg_scope(row, book)[0])
        row['clnsig'] = 'Pathogenic'
        self.assertEqual(('any', '607450', 'AD'), sf.romg_scope(row, book))
        row['clndisdb'] += '|OMIM:123456'
        self.assertEqual('condition_review', sf.romg_scope(row, book)[0])
        a = sf.catalogue(sf.DEFAULT)['genes']['ABCD1']
        self.assertEqual(('xlinked_multiallele', '300100'), sf.acmg_scope({'clndisdb': 'OMIM:300100'}, a))
        self.assertEqual('condition_review', sf.acmg_scope({'clndisdb': 'OMIM:000001'}, a)[0])
        self.assertEqual('condition_review', sf.acmg_scope({}, a)[0])

    def test_two_standards_keep_their_own_tables(self):
        with mock.patch.object(core, 'genome_bases', return_value=[self.base]):
            me = vcf(self.base/'person.vcf.gz', 'GRCh38', [personal_row('17', 12345, 'C', 'G')])
            cvrow = clinvar_row('17', 12345, 'C', 'G', 'DSP', sig='Likely_pathogenic')
            cvrow[-1] += ';CLNDISDB=OMIM:607450'
            cv = vcf(self.base/'clinvar.vcf.gz', 'GRCh38', [cvrow], sample=False)
            a = acmg_scan.scan(str(me), str(cv), str(self.base))
            self.assertEqual('ok', a['status'])
            self.assertEqual('yes', table_rows(a)[0]['reportable'])
            self.assertTrue(sf.choose(sf.ROMG)['ok'])
            r = acmg_scan.scan(str(me), str(cv), str(self.base))
            self.assertEqual('ok', r['status'])
            self.assertEqual('needs_variant_class', table_rows(r)[0]['reportable'])
            self.assertNotEqual(a['table'], r['table'])
            self.assertEqual(sf.DEFAULT, acmg_scan.read_meta(a['table'])['standard'])
            self.assertEqual(sf.ROMG, acmg_scan.read_meta(r['table'])['standard'])
            self.assertEqual('yes', table_rows(a)[0]['reportable'])

    def test_abcd1_single_het_is_held(self):
        def hit(zygosity):
            return {'gene':'ABCD1','passed':True,'zygosity':zygosity,'report_rule':'xlinked_multiallele'}
        one = hit('het')
        acmg_scan._decide([one])
        self.assertEqual('carrier_only',one['reportable'])
        rows = [hit('het'),hit('het')]
        acmg_scan._decide(rows)
        self.assertEqual(['needs_phase']*2,[r['reportable'] for r in rows])
        hemi = hit('hemi')
        acmg_scan._decide([hemi])
        self.assertEqual('yes', hemi['reportable'])
