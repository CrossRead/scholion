"""Run the page's actual mount/cache functions with deliberately reordered replies."""
from __future__ import annotations

import json
import shutil
import subprocess
import unittest

import support

# These check correctness, not process-startup latency on hosted Windows runners.
NODE_TIMEOUT = 60

LIFECYCLE = ('const ScholionViewLifecycle=require(' + json.dumps(str(support.SRC / 'scholion/web/view-lifecycle.js')) + ');\n')
OWNER = LIFECYCLE + r"""
const viewLifecycle=ScholionViewLifecycle.create({context:()=>({profile:'synthetic'})});
const beginView=key=>viewLifecycle.begin(visible,key);
const refreshProfileAnswers=async()=>false;
let _profileSwitchPending=false;
"""



@unittest.skipUnless(shutil.which("node"), "needs node for the page's JavaScript")
class TestLateResponses(unittest.TestCase):
    def test_today_first_paint_does_not_wait_for_context_and_late_context_cannot_replace_visit(self):
        page = (support.ROOT / "src/scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("async function viewOverview(root){")
        function = page[start:page.index("\n}\n", start) + 2]
        script = r"""
const assert=require('node:assert/strict');
let DISPLAY_MODE='patient', overviewRead=0, attentionPeriod=365, finishContext, goalPaints=0;
const nodes={};
const $=id=>nodes[id]??=( {innerHTML:'',textContent:'',querySelectorAll:()=>[],setAttribute:()=>{},removeAttribute:()=>{}} );
const root={isConnected:true,className:'',innerHTML:'',querySelectorAll:()=>[],classList:{contains:name=>root.className===name}};
const api=url=>url.startsWith('/api/overview')?new Promise(resolve=>finishContext=resolve):Promise.resolve({domains:[],phenotype:[]});
const t=x=>x, esc=x=>x, pageHead=()=>'',firstTabLabel=()=>'',bodySVG=()=>'',radarSVG=()=>'',responseForm=()=>'';
const wireSystems=()=>{},renderGoal=()=>goalPaints++,lazyOverviewBlock=()=>{},bindTabLinks=()=>{},plural=()=>'';
let visits=0;const viewVisitSheet=async()=>{visits++;};
const viewPost=()=>()=>Promise.resolve({});
const attentionHTML=()=> 'LATE INSIGHTS',visitSelection=new Set();let visitSelectionTouched=false;
""" + function + r"""
(async()=>{
  await viewOverview(root);
  assert.ok(root.innerHTML.includes('today-person-map'));
  assert.equal(goalPaints,1,'annual measurements are displayed without waiting for context');
  assert.equal(typeof $('#visit-sheet-open').onclick,'function','navigation is immediately usable');
  root.className='visit-sheet';root.innerHTML='VISIT';
  finishContext({attention:{summary:[]},medications_count:0,genome_gaps:[]});
  await new Promise(setImmediate);
  assert.equal(root.innerHTML,'VISIT');
  assert.equal($('#today-insights').innerHTML,'');
  assert.equal(goalPaints,1);
  DISPLAY_MODE='clinician';await viewOverview(root);assert.equal(visits,1);
  assert.equal(goalPaints,1,'visit mode opens its distinct brief');
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result = subprocess.run([shutil.which("node"), "-e", script], text=True, capture_output=True,
                                stdin=subprocess.DEVNULL, timeout=NODE_TIMEOUT)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_printing_opens_provenance_and_restores_the_readers_expansions(self):
        page = (support.ROOT / "src/scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("let intakePrintOpened=[];")
        functions = page[start:page.index("async function viewSystem", start)]
        script = r"""
const assert=require('node:assert/strict');
const handlers={},window={addEventListener:(name,fn)=>handlers[name]=fn};
const rows=[{open:true},{open:false},{open:false}];
let regionExpansions=0;
const document={querySelectorAll:selector=>{
  if(selector==='#view [data-panel-region]')return [{dispatchEvent:e=>{assert.equal(e.type,'scholion:expand');regionExpansions++;}}];
  assert.equal(selector,'#view .gene-card details:not([open]), #view details[data-intake-detail]:not([open]), #view [data-genetic-context]:not([open]), #view [data-clinical-checks]:not([open]), #view [data-index-provenance]:not([open]), #view [data-thematic-gene] details:not([open]), #view [data-thematic-gene]:not([open]), #view.visit-sheet[data-full-print] [data-insight-detail]:not([open]), #view.visit-sheet[data-full-print] .visit-support:not([open])');
  return rows.filter(r=>!r.open);
}};
""" + functions + r"""
for(let i=0;i<2;i++){
  handlers.beforeprint();assert.deepEqual(rows.map(r=>r.open),[true,true,true]);
  handlers.afterprint();assert.deepEqual(rows.map(r=>r.open),[true,false,false]);
}
assert.equal(regionExpansions,2,'region contents are available before printing');
"""
        result = subprocess.run([shutil.which("node"), "-e", script], text=True, capture_output=True,
                                stdin=subprocess.DEVNULL, timeout=NODE_TIMEOUT)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_late_system_cannot_reopen_a_reference_or_patient_list(self):
        page = (support.ROOT / "src/scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("async function viewSystem(key, register){")
        function = page[start:page.index("\n}\n", start) + 2]
        script = r"""
const assert=require('node:assert/strict');
let visible,resolveRead,opened=0,DISPLAY_MODE='patient';
const setDisplayMode=mode=>{DISPLAY_MODE=mode;};
function node(){return {innerHTML:'',isConnected:true,cloneNode:()=>node(),
  replaceWith(next){this.isConnected=false;visible=next;}};}
const $=()=>visible,showLoader=()=>{},api=()=>new Promise(resolve=>{resolveRead=resolve;});
const viewPanel=()=>{opened++;visible.innerHTML='OLD LIST';};
""" + OWNER + function + r"""
(async()=>{
  for(const kind of ['reference_only','patient_readings']){
    visible=node();
    const old=visible,pending=viewSystem('author_list','clinician');
    assert.notEqual(old,visible,'a subview must own a fresh node');
    await new Promise(setImmediate);
    visible.replaceWith(node());visible.innerHTML='NEW SCREEN';
    resolveRead({status:'ok',[kind]:true});await pending;
    assert.equal(opened,0);assert.equal(visible.innerHTML,'NEW SCREEN');
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result = subprocess.run([shutil.which("node"), "-e", script], text=True, capture_output=True,
                                stdin=subprocess.DEVNULL, timeout=NODE_TIMEOUT)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_panel_subviews_also_own_their_nodes(self):
        page = (support.ROOT / "src/scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("async function viewPanel(key,reading=null,focusGene=null){")
        function = page[start:page.index("\n}\n", start) + 2]
        script = r"""
const assert=require('node:assert/strict');
let visible;const replies=[];
function node(){return {innerHTML:'',isConnected:true,cloneNode:()=>node(),
  replaceWith(next){this.isConnected=false;visible=next;}};}
const $=()=>visible,showLoader=()=>{},api=()=>new Promise(resolve=>replies.push(resolve));
const t=(key,args)=>args.key,errorHtml=x=>x;
""" + OWNER + function + r"""
(async()=>{
  visible=node();const a=viewPanel('FIRST'),first=visible;await new Promise(setImmediate);
  const b=viewPanel('SECOND');assert.notEqual(first,visible);await new Promise(setImmediate);
  replies[1]({status:'unknown_system',systems:[]});await b;
  replies[0]({status:'unknown_system',systems:[]});await a;
  assert.equal(visible.innerHTML,'SECOND');
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result = subprocess.run([shutil.which("node"), "-e", script], text=True, capture_output=True,
                                stdin=subprocess.DEVNULL, timeout=NODE_TIMEOUT)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_old_success_and_error_cannot_replace_a_new_render(self):
        page = (support.ROOT / "src/scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("function mount(i,ping=null){")
        function = page[start:page.index("\n}\n", start) + 2]
        mark_start = page.index("function markCurrentTab(i){")
        function = page[mark_start:page.index("\n}\n", mark_start) + 2] + '\n' + function
        script = r"""
const assert=require('node:assert/strict');
let current=0, visible;
function node(){return {innerHTML:'',isConnected:true,cloneNode:()=>node(),
  replaceWith(next){this.isConnected=false;visible=next;}};}
const $=()=>visible,document={querySelectorAll:()=>[]};
const showLoader=()=>{},errorHtml=x=>x,t=x=>x;
let first,second,fail=false;
const TABS=[['a',v=>new Promise((resolve,reject)=>{first=()=>{
  if(fail)reject(Error('old failure'));else {v.innerHTML='A';resolve();}
};})],['b',v=>new Promise(resolve=>{second=()=>{v.innerHTML='B';resolve();};})]];
""" + OWNER + function + r"""
(async()=>{
  for(fail of [false,true]){
    visible=node();
    const a=mount(0);await new Promise(setImmediate);
    const b=mount(1);await new Promise(setImmediate);second();await b;first();await a;
    assert.equal(current,1);assert.equal(visible.innerHTML,'B');
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result = subprocess.run([shutil.which("node"), "-e", script], text=True, capture_output=True, stdin=subprocess.DEVNULL)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_old_read_cannot_refill_cache_after_a_write(self):
        page = (support.ROOT / "src/scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("const _apiCache=new Map();")
        functions = page[start:page.index("let _loaderTimer", start)]
        script = r"""
const assert=require('node:assert/strict');
const API='',withLang=x=>x,t=x=>x,_net={started:0,done:0};
let resolveRead;
const fetch=()=>new Promise(resolve=>{resolveRead=resolve;});
""" + LIFECYCLE + "let _profileIdentity=null,_sources=null,_systems=null;\n" + functions + r"""
(async()=>{
  const pending=api('/api/labs');forgetAnswers();
  resolveRead({ok:true,json:async()=>({value:'old'})});await pending;
  assert.equal(_apiCache.size,0);
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result = subprocess.run([shutil.which("node"), "-e", script], text=True, capture_output=True, stdin=subprocess.DEVNULL)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_external_import_invalidates_answers_without_discarding_unchanged_cache(self):
        page=(support.ROOT / 'src/scholion/web/index.html').read_text(encoding='utf-8')
        start=page.index('let _profileRevision=null,')
        code=page[start:page.index('function mount(i,ping=null){',start)]
        script=r"""
const assert=require('node:assert/strict');
let _answerEpoch=0,_sources='sources',_systems='systems',cleared=0,revision='first',reply;
const api=async()=>({profile_revision:revision});
const forgetAnswers=()=>{_answerEpoch++;cleared++;_sources=null;_systems=null;};
"""+code+r"""
(async()=>{
 assert.equal(await refreshProfileAnswers(),false);
 assert.equal(await refreshProfileAnswers(),false);assert.equal(cleared,0);
 revision='imported';assert.equal(await refreshProfileAnswers(),true);
 assert.equal(cleared,1);assert.equal(_sources,null);assert.equal(_systems,null);
 assert.equal(await refreshProfileAnswers(),false);assert.equal(cleared,1);
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result=subprocess.run([shutil.which('node'),'-e',script],text=True,capture_output=True,stdin=subprocess.DEVNULL,timeout=NODE_TIMEOUT)
        self.assertEqual(0,result.returncode,result.stderr)

    def test_genome_focus_keeps_reading_until_explicit_refresh_and_never_keeps_another_profile(self):
        page = (support.ROOT / 'src/scholion/web/index.html').read_text(encoding='utf-8')
        start = page.index('let _visibleProfileRefreshPending=false;')
        code = page[start:page.index("window.addEventListener('focus',refreshVisibleProfile);", start)]
        script = r"""
const assert=require('node:assert/strict');
let changed=false,_profileSwitchPending=false,_profileIdentity='first',current=0,mounts=0,selected=0,scrolls=0;
const TABS=[['web.tab.genome'],['web.tab.labs']];
const refreshProfileAnswers=async()=>{const value=changed;changed=false;return value;};
let notice=null;
const tab={dataset:{pane:'long'},click:()=>selected++};
const root={querySelector:key=>key==='[data-profile-refresh]'?notice:tab,
  querySelectorAll:()=>[tab],prepend:value=>{notice=value;}};
const $=()=>root,t=x=>x,esc=x=>x;
const viewLifecycle={current:node=>node===root};
const window={scrollY:340,scrollTo:()=>scrolls++};
const document={querySelector:()=>null,createElement:()=>{
  const button={};return {dataset:{},setAttribute:()=>{},querySelector:()=>button};}};
const mount=async()=>{mounts++;notice=null;};
""" + code + r"""
(async()=>{
 await refreshVisibleProfile();assert.equal(mounts,0);assert.equal(notice,null);
 changed=true;await refreshVisibleProfile();assert.equal(mounts,0);assert.ok(notice);
 const first=notice;await refreshVisibleProfile();assert.equal(notice,first);
 changed=true;await refreshVisibleProfile();assert.equal(notice,first);
 await notice.querySelector('button').onclick();assert.equal(mounts,1);assert.equal(selected,1);assert.equal(scrolls,1);
 changed=true;await refreshVisibleProfile();const old=notice;
 changed=true;_profileSwitchPending=true;_profileIdentity='second';await refreshVisibleProfile();
 assert.equal(mounts,2);assert.equal(notice,null);
 await old.querySelector('button').onclick();assert.equal(mounts,2);
 _profileSwitchPending=false;current=1;changed=true;await refreshVisibleProfile();assert.equal(mounts,3);
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
        result = subprocess.run([shutil.which('node'), '-e', script], text=True,
                                capture_output=True, stdin=subprocess.DEVNULL, timeout=NODE_TIMEOUT)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('window.ScholionHost.refresh=refreshVisibleProfile;', page)
