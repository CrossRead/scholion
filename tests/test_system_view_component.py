"""The shared system presentation owns composition and preserves supplied facts."""
import json
import shutil
import unittest
from pathlib import Path

import gene_card_support
import support
from scholion import i18n

WEB = support.SRC / 'scholion/web'


class SystemPresentation(unittest.TestCase):
    def test_shared_boundary_and_style_ownership(self):
        page = (WEB / 'index.html').read_text(encoding='utf-8')
        self.assertEqual(1, page.count('ScholionSystemViews.create('))
        for name in ('systemCardHtml', 'attentionItemHTML', 'visitInsightHTML',
                     'visitReportSystem', 'medItem', 'controlsHtml', 'treatmentHtml'):
            self.assertIn(f'function {name}(...args){{\n  return systemViews.{name}(...args);\n}}', page)
        self.assertIn('href="/system-views.css"', page)
        self.assertIn('src="/system-views.js"', page)
        self.assertIn('systemViews.mitochondrialVariantTableHtml(variants)', page)
        self.assertIn('systemViews.mitochondrialOverviewHtml(r)', page)
        css = (WEB / 'system-views.css').read_text(encoding='utf-8')
        for selector in ('.attention-item{', '.insight-chart{', '.system-medications-table{'):
            self.assertIn(selector, css)
            self.assertNotIn(selector, page)
        self.assertNotRegex(css, r'https?://|@import|#[0-9a-fA-F]{3,8}\b')

    @unittest.skipUnless(shutil.which('node'), 'Node required for presentation behavior')
    def test_supplied_states_are_escaped_immutable_and_selection_is_live(self):
        fixtures = Path(__file__).parent / 'browser'
        script = 'const assert=require("node:assert/strict");\n'
        script += 'const ScholionGeneCards=require(' + json.dumps(str(WEB / 'gene-cards.js')) + ');\n'
        script += 'const ScholionSystemViews=require(' + json.dumps(str(WEB / 'system-views.js')) + ');\n'
        script += 'const ScholionSystemCases=require(' + json.dumps(str(fixtures / 'gallery-system-cases.js')) + ');\n'
        script += 'const messages=' + json.dumps({k: i18n.CATALOGUES[k] for k in ('en', 'ru')}) + ';\n'
        script += r'''
let language='en',selected=false;
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const t=(k,a={})=>Object.entries(a).reduce((s,[key,v])=>s.replaceAll('{'+key+'}',v),messages[language][k]||k);
'''
        script += (fixtures / 'gallery-systems.js').read_text(encoding='utf-8')
        script += r'''
const freeze=o=>{if(o&&typeof o==='object'){Object.values(o).forEach(freeze);Object.freeze(o);}return o;};
freeze(ScholionSystemCases);const before=JSON.stringify(ScholionSystemCases);
const component=ScholionSystemViews.create({...systemGalleryServices(),language:()=>language,selected:()=>selected});
for(language of ['en','ru'])for(selected of [false,true]){
 const partial=component.comparisonHTML({before_dates:['2026-04-01','2026-05-01'],before_range:[4,6],delta:2});
 assert.ok(partial.includes(esc(t('insight.delta')+': 2')));
 assert.ok(!partial.includes('2026-04-01'));
 for(const c of ScholionSystemCases.cases){
  const html=component[c.method](...c.args);
  assert.equal(typeof html,'string',c.id);assert.ok(!html.includes('<script>unsafe'),c.id);
  if(c.id==='medicine-stopped'){assert.ok(html.includes('b-unknown'));assert.ok(!html.includes('href="#system/'));}
  if(c.id==='attention'){
   assert.equal(html.includes(' checked>'),selected);
   assert.ok(html.startsWith('<details'));assert.ok(html.includes('data-visit-item="system:lipids"'));
   assert.ok(html.includes('5.5'));assert.ok(html.includes('4.4'));assert.ok(html.includes('mmol/L'));
  }
  if(c.id==='system'){
   for(const on_demand of [false,true]){
    const summary=component.systemCardHtml({...c.args[0],on_demand,
      verdict_line:'Panel summary <one>',unread_line:'Coverage summary'});
    const lastLayer=on_demand?t('system.layer.on_demand_genetics'):t('web.system.next_h');
    assert.ok(summary.indexOf(lastLayer)<summary.indexOf('data-system-genetic-summary'));
    assert.equal(summary.split('Panel summary &lt;one&gt;').length,2);
    assert.equal(summary.split('Coverage summary').length,2);
   }
   assert.ok(!html.includes('data-system-genetic-summary'));
  }
 }
}
for(language of ['en','ru']){
 const variant={position:1169,ref:'G',alt:'A',fraction:.2,depth:100,forward_alt:10,reverse_alt:10,label:'Supported'};
 const table=component.mitochondrialVariantTableHtml([variant]);
 assert.ok(table.includes('1169'));assert.ok(table.includes(language==='ru'?'20,00':'20.00'));
 assert.ok(component.mitochondrialOverviewHtml({overview:{total:1,supported:1,uncertain:0,clinical_review:0,curated_context:0},haplogroup:{name:'H',status:'classified'}}).includes('H'));
 const c=ScholionSystemCases.cases.find(c=>c.id==='system');
 const html=component.systemCardHtml({...c.args[0],mitochondrial_context:{
   status:'available',current:false,message:'Saved',variants:[{}],haplogroup:{name:'H'},
   pathways:[{title:'Exact allele',gene:'MT-TL1',variant:{position:3243,ref:'A',alt:'G',fraction:.2},
     summary:'Reference',clinical_context_text:'Normal findings',observations:[],sources:['https://example.org/','javascript:bad'],
     medications:[{name:'<script>unsafe'}]}],limitations:[]}});
 assert.ok(html.includes('data-genome-pane="mito"'));
 assert.ok(html.includes('Normal findings'));assert.ok(html.includes('https://example.org/'));
 assert.ok(!html.includes('javascript:bad'));assert.ok(!html.includes('<script>unsafe'));
}
assert.equal(JSON.stringify(ScholionSystemCases),before);
assert.equal(component.controlsHtml([]),'');assert.equal(component.treatmentHtml(null),'');
'''
        result = gene_card_support.run(script, capture_output=True, text=True, timeout=30)
        self.assertEqual(0, result.returncode, result.stderr)
