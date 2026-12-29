"""One fixed outcome, two fresh scores and no change to the saved panel."""
import gzip
import json
import shutil
import unittest
from argparse import Namespace
from unittest.mock import Mock, patch

from scholion import cli, format as fmt, i18n, mcp_server, ouroboros_tools, pgs_compare, prs, server
from tests import test_pgs_recalculation_is_installed_and_atomic as fixture


class Comparison(unittest.TestCase):
    def setUp(self):
        fixture.Recalculation.setUp(self)
        self.connected = self.root / "genome.vcf"
        shutil.copyfile(self.vcf, self.connected)
        self.first = "PGS000001"
        self.other = "PGS000002"
        self.pin = dict(pgs_id=self.first, label="Synthetic", comparison={
            "primary": self.first, "trait_id": "EFO_1", "alternatives": [self.other]},
            alternatives=[dict(pgs_id=self.other, trait_id="EFO_1", populations=["EUR"])])
        self.client = Mock(wraps=fixture.Sidecar())
        self.client.reference_contract_verified = True
        for p in (patch.object(ouroboros_tools, "_PIN", None),
                  patch.object(prs, "_pinned_models", return_value={"synthetic": self.pin}),
                  patch.object(prs, "_MCP", return_value=self.client),
                  patch("scholion.genome.vcf_path", return_value=self.connected),
                  patch("scholion.genome.available", return_value={"ready": True, "input_profile": "whole_genome"})):
            p.start()
            self.addCleanup(p.stop)
        self.write(self.first, 0.2)
        self.write(self.other, -0.3)

    def write(self, pid, weight, trait="EFO:1"):
        path = self.model.parent / f"{pid}_hmPOS_GRCh38.txt.gz"
        with gzip.open(path, "wt", encoding="utf-8") as f:
            f.write(f"#pgs_id={pid}\n#HmPOS_build=GRCh38\n#genome_build=GRCh37\n#trait_efo={trait}\n"
                    "hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
                    f"1\t1\tG\tA\t{weight}\n1\t2\tG\tA\t0.8\n")

    def tearDown(self):
        self.assertEqual(self.original, self.path.read_bytes())

    def test_preview_and_no_implicit_consent(self):
        with patch.object(pgs_compare.rc, "_model_file") as fetch:
            for consent in [False, 1, "true"]:
                self.assertEqual("preview", pgs_compare.compare(self.first, confirm=consent)["status"])
            self.assertEqual("no_pair", pgs_compare.compare(self.first, alternative="PGS999999", confirm=True)["status"])
            fetch.assert_not_called()
        self.client.call.assert_not_called()

    def test_comparison_with_bam_reuses_index_if_no_calls_are_missing(self):
        plan = dict(pgs_compare.rc.preflight(), bam_preparation={"available": True})
        with patch.object(pgs_compare.rc, "preflight", return_value=plan), \
             patch.object(pgs_compare.rc, "ScoringVCF", wraps=prs.ScoringVCF) as build, \
             patch.object(pgs_compare.rc, "_augment") as augment:
            result = pgs_compare.compare(self.first, confirm=True, bam=True)
        self.assertEqual("compared", result["status"], result)
        self.assertEqual(1, build.call_count)
        augment.assert_not_called()

    def test_verified_primary_still_compares_without_replacing(self):
        progress = Mock()
        result = pgs_compare.compare(self.first, confirm=True, progress=progress)
        self.assertEqual("compared", result["status"], result)
        self.assertFalse(result["saved"])
        self.assertEqual([self.first, self.other], [r["pgs_id"] for r in result["models"]])
        self.assertLess(result["models"][1]["percentile"], 50)
        self.assertGreater(result["models"][0]["percentile"], 50)
        self.assertEqual(2, sum(r.args[0] == "compute_prs" for r in self.client.call.call_args_list))
        self.assertNotIn(str(self.root), json.dumps(result))
        self.assertNotIn("diagnostic", json.dumps(result))
        progress.assert_called_with(2, 2, self.other)

    def test_refusals_do_not_cross_outcomes_or_samples(self):
        self.write(self.other, 1, "EFO:2")
        result = pgs_compare.compare(self.first, confirm=True)
        self.assertEqual("incomplete", result["status"])
        self.assertIsNone(result["models"][1]["percentile"])
        with patch.object(prs, "resolve_superpopulation", return_value={"value": "EUR", "source": "default"}):
            self.assertEqual("population_unknown", pgs_compare.compare(self.first, confirm=True)["status"])
        self.assertEqual("stopped", pgs_compare.compare(self.first, confirm=True, stop=lambda: True)["status"])
        with patch("scholion.genome.vcf_path", return_value=self.vcf):
            self.assertEqual("sites_required", pgs_compare.compare(self.first, confirm=True)["status"])
        self.connected.write_text(self.connected.read_text(encoding="utf-8").replace("SYNTHETIC", "OTHER"),
                                  encoding="utf-8")
        self.assertEqual("sample_mismatch", pgs_compare.compare(self.first, confirm=True)["status"])

    def test_unidentified_model_is_rejected_before_scoring(self):
        path = self.model.parent / f"{self.other}_hmPOS_GRCh38.txt.gz"
        data = gzip.decompress(path.read_bytes()).split(b"\n", 1)[1]
        path.write_bytes(gzip.compress(data))
        result = pgs_compare.compare(self.first, confirm=True)
        self.assertEqual("incomplete", result["status"])
        self.assertIsNone(result["models"][1]["percentile"])
        self.assertEqual([self.first], [c.args[1]["pgs_id"] for c in self.client.call.call_args_list
                                        if c.args[0] == "compute_prs"])

    def test_changed_input_discards_both_results(self):
        def changed(index, count, pid):
            if index == 1:
                self.vcf.write_bytes(self.vcf.read_bytes() + b"\n")
        result = pgs_compare.compare(self.first, confirm=True, progress=changed)
        self.assertEqual("failed", result["status"])
        self.assertEqual([], result["models"])

    def test_interfaces_share_results(self):
        args = Namespace(compare=self.first, alternative=self.other, yes=True, recalculate=False, scoring_vcf=None)
        result, render = cli._cmd_prs(args)
        request = Mock(path="/api/prs/compare")
        request._read_body.return_value = dict(primary=self.first, alternative=self.other, confirm=True)
        request._deny.return_value = None
        request._wrong_view_profile.return_value = False
        request._json.side_effect = lambda value: value
        self.assertEqual(result, server.Handler._do_post(request))
        request._wrong_view_profile.return_value = True
        request._json.side_effect = lambda value, status: status
        self.assertEqual(409, server.Handler._do_post(request))
        kwargs = dict(compare=self.first, alternative=self.other, confirm=True)
        self.assertEqual(result, ouroboros_tools._h_prs.both(**kwargs)[1])
        self.assertEqual(render(result), mcp_server.call_tool("sch_prs", kwargs)["content"][0]["text"])
        self.assertNotIn("⟦", fmt.prs_report(result))

    def test_localised_preview_and_structured_consent(self):
        self.addCleanup(i18n.set_lang, i18n.lang())
        for lang in ("ru", "en"):
            i18n.set_lang(lang)
            out = mcp_server.call_tool("sch_prs", {"compare": self.first}, mcp_server.STRUCTURED_FROM)
            self.assertEqual("preview", out["structuredContent"]["status"])
            self.assertIn(i18n.t("prs.compare.preview"), out["content"][0]["text"])
            self.assertNotIn("⟦", out["content"][0]["text"])
        self.client.call.assert_not_called()

    def test_unavailable_reference_and_unsupported_group(self):
        with patch.object(prs, "resolve_superpopulation", return_value={"value": "AFR", "source": "stated"}):
            self.assertEqual("no_pair", pgs_compare.compare(self.first, confirm=True)["status"])
        self.client.call.assert_not_called()
        self.client.reference_contract_verified = False
        result = pgs_compare.compare(self.first, confirm=True)
        self.assertTrue(all(r["percentile"] is None and "reference_not_checked" in r["reasons"]
                            for r in result["models"]))
        self.assertEqual("incomplete", result["status"])

    def test_technical_failures_do_not_leak_a_percentile(self):
        self.client.call.side_effect = lambda name, args: {"pgs_id": "PGS999999", "percentile": 100}
        result = pgs_compare.compare(self.first, confirm=True)
        self.assertFalse(result["ok"])
        self.assertTrue(all(row["percentile"] is None for row in result["models"]))


class Panel(unittest.TestCase):
    def test_no_model_removed_and_comparisons_are_separately_reviewed(self):
        pins = prs._pinned_models()
        published = {
            'abdominal aortic aneurysm': ['PGS000753', 'PGS012563', 'PGS002054'],
            'systolic blood pressure': ['PGS000901'],
            'venous thromboembolism': ['PGS002235', 'PGS002772'],
            'hypertension': ['PGS004456'],
            'ischemic stroke': ['PGS000665'],
            'atrial fibrillation': ['PGS000035', 'PGS004905', 'PGS004292', 'PGS004293', 'PGS004294'],
            'peripheral arterial disease': ['PGS005158'],
            'heart failure': ['PGS001842'],
            'coronary artery disease': ['PGS000010', 'PGS000200', 'PGS000059', 'PGS004308'],
            'myocardial infarction': ['PGS004458', 'PGS018412'],
            'waist circumference': ['PGS000827', 'PGS001983'],
            'non-alcoholic fatty liver disease': ['PGS000655'],
            'urate measurement': ['PGS002010', 'PGS004007', 'PGS004131', 'PGS004019'],
            'fasting blood glucose': ['PGS000306'],
            'obesity': ['PGS001825'],
            'body mass index': ['PGS000034', 'PGS004104'],
            'gout': ['PGS001248', 'PGS002307', 'PGS004266', 'PGS004268'],
            'type 1 diabetes': ['PGS000023', 'PGS004132'],
            'glycated hemoglobin HbA1c': ['PGS000128', 'PGS002171'],
            'type 2 diabetes': ['PGS000031', 'PGS000033'],
            'total cholesterol': ['PGS000936', 'PGS002764'],
            'LDL cholesterol': ['PGS000061', 'PGS000065'],
            'lipoprotein A': ['PGS002101'],
            'HDL cholesterol': ['PGS002782'],
            'triglyceride measurement': ['PGS000063', 'PGS000066', 'PGS000312', 'PGS004916', 'PGS001979', 'PGS002197'],
            'chronic lymphocytic leukemia': ['PGS000646'],
            'basal cell carcinoma': ['PGS000445'],
            'prostate cancer': ['PGS001292'],
            'lung cancer': ['PGS001392'],
            'testicular germ cell cancer': ['PGS001806'],
            'colorectal cancer': ['PGS000376'],
            'pancreatic cancer': ['PGS000159'],
            'malignant melanoma': ['PGS003382', 'PGS003745'],
            'gastric cancer': ['PGS002299', 'PGS018480', 'PGS005161'],
            'bladder cancer': ['PGS003736'],
            'renal cell carcinoma': ['PGS000787', 'PGS004245', 'PGS000076'],
            'non-Hodgkin lymphoma': ['PGS003448'],
            'thyroid cancer': ['PGS018581'],
            'Parkinson disease': ['PGS000123'],
            'migraine': ['PGS004797', 'PGS001281', 'PGS001282'],
            'epilepsy': ['PGS002760'],
            'Alzheimer disease': ['PGS000025'],
            'systemic lupus erythematosus': ['PGS000328', 'PGS000803'],
            'celiac disease': ['PGS000040', 'PGS004930', 'PGS001856', 'PGS002067'],
            'atopic dermatitis': ['PGS001773'],
            'psoriasis': ['PGS001871'],
            'Graves disease': ['PGS005264'],
            'ulcerative colitis': ['PGS001855'],
            'hypothyroidism': ['PGS005270'],
            'ankylosing spondylitis': ['PGS001876'],
            'Crohn disease': ['PGS004254', 'PGS001331', 'PGS001330'],
            'multiple sclerosis': ['PGS000809', 'PGS004699', 'PGS001270'],
            'rheumatoid arthritis': ['PGS000195'],
            'FEV1': ['PGS000210'],
            'chronic obstructive pulmonary disease': ['PGS001334', 'PGS012564', 'PGS001332'],
            'asthma': ['PGS000799', 'PGS000037'],
            'osteoarthritis': ['PGS001882'],
            'osteoporosis': ['PGS001273', 'PGS001883'],
            'bone mineral density': ['PGS001038', 'PGS001955'],
            'age-related macular degeneration': ['PGS002269', 'PGS001834'],
            'cataract': ['PGS001837'],
            'age-related hearing impairment': ['PGS000763'],
            'myopia': ['PGS003564', 'PGS001994'],
            'glaucoma': ['PGS001322', 'PGS001836', 'PGS001321'],
            'chronic kidney disease': ['PGS000859', 'PGS004112'],
            'diverticular disease': ['PGS000996'],
            'gallstones': ['PGS001861'],
            'major depressive disorder': ['PGS000139'],
            'insomnia': ['PGS001932'],
            'alcohol consumption': ['PGS000203', 'PGS002826', 'PGS003376'],
            'longevity': ['PGS000906'],
            'lipoprotein(a) measurement': ['PGS000667', 'PGS001963', 'PGS002181'],
            'obstructive sleep apnea': ['PGS005220'],
        }
        for term, (primary, *reserves) in published.items():
            self.assertEqual(primary, pins[term]["pgs_id"])
            self.assertTrue(set(reserves) <= {r["pgs_id"] for r in pins[term].get("alternatives", [])})
        gastric = pins["gastric cancer"]
        self.assertEqual({}, prs.alternative_models(gastric, "EUR", replacements_only=True))
        for pin in pins.values():
            if pin.get("comparison"):
                self.assertEqual(pin["comparison"]["alternatives"], pgs_compare.pairs(pin, "EUR"))
                self.assertEqual([], pgs_compare.pairs(pin, "unknown"))
                self.assertEqual([], pgs_compare.pairs(dict(pin, pgs_id="PGS999999"), "EUR"))
        self.assertTrue(pgs_compare.pairs(pins["coronary artery disease"], "EUR"))
        self.assertFalse(pgs_compare.pairs(pins["myocardial infarction"], "EUR"))
        self.assertNotIn("⟦", i18n.t("prs.compare.preview"))


@unittest.skipUnless(shutil.which("node"), "requires Node for the page adapter")
class Page(unittest.TestCase):
    def test_preview_select_confirm_and_stale_view(self):
        import subprocess
        import support
        page = (support.SRC / "scholion/web/index.html").read_text(encoding="utf-8")
        start = page.index("async function comparePrs(button)")
        helpers = page[page.index("async function pgsRequest("):page.index("async function catalogPrs(")]
        render = page.index("function renderPgsCatalog(")
        end = page.index("\n}\n", page.index("function renderPRS(d)")) + 2
        script = helpers + page[page.index("function prsEvidence("):page.index("function prsApplicability(")] + page[render:end] + page[start:page.index("\n}\n", start) + 2]
        script += """
const assert=require('node:assert/strict'),t=x=>x,esc=x=>x,prsPercentile=x=>'P'+x;
const prsApplicability=()=>'',prsModelDetails=()=>'';
const badge=(cls,text)=>`<span class="${cls}">${text}</span>`;
const html=renderPRS({available:true,stats:{},high:[],categories:[{traits:[{label:'test',pgs_id:'PGS000001',compare_primary:'PGS000001',reliable:true,percentile:50}]}]});
assert.ok(html.includes('data-prs-pair="PGS000001"'));
const trait={label:'Synthetic',pgs_id:'PGS000002',reliable:true,percentile:3,evidence:'research',evidence_label:'Research',history_note:'P91 (PGS000001)',model_selection_note:'Use PGS000002'};

const changed=renderPRS({available:true,stats:{},high:[trait],categories:[{traits:[trait]}]});
assert.equal((changed.match(/data-pgs-tier="research"/g)||[]).length,2);
const first=prsTraitCard(trait,true,'EUR');
assert.equal(changed.split(first).length,3,'both sections must render the identical card');
const readyOnly=renderPRS({available:true,stats:{},high:[],categories:[{traits:[{label:'RAW UNAVAILABLE'}]}],
 patient_view:{stats:{total:1,calculated_models:1},high:[],categories:[{traits:[trait]}]}});
assert(readyOnly.includes('Synthetic')&&!readyOnly.includes('RAW UNAVAILABLE'));
const lookup=renderPgsCatalog();
assert(lookup.includes('data-pgs-search') && !lookup.includes('data-pgs-audit') && !lookup.includes('data-pgs-action="browse"'));
const curated=renderPRS({available:true,catalogue:{total:7037},stats:{},high:[],categories:[{traits:[
  trait,{...trait,label:'Awaiting reads',reliable:false,percentile:null}]}]});
assert(!curated.includes('7037'));
assert(!curated.includes('Awaiting reads'));
assert(!curated.includes('data-prs-unavailable'));
const withheld=prsTraitCard({...trait,percentile:null,reliable:false,model_agreement:{
    withheld_label:'Scores disagree',models:[{pgs_id:'PGS000002',percentile:3},{pgs_id:'PGS000001',percentile:98}]}
},false,'EUR');
for(const text of ['Scores disagree','P3','P98'])assert(withheld.includes(text));
assert(/P3/.test(withheld.split('<details')[0])&&/P98/.test(withheld.split('<details')[0]));
assert(!withheld.includes('b-warning'));
assert(prsTraitCard({label:'Missing'},false,'EUR').includes('web.prs.not_selected'));
assert(prsTraitCard({label:'Pending',pgs_id:'PGS000001'},false,'EUR').includes('web.prs.unavailable'));
for(const label of ['prs.change.now','prs.change.before','prs.change.why','P91 (PGS000001)','Use PGS000002'])assert(changed.includes(label));
const visible=first.split('<details')[0];
assert(visible.includes('Synthetic') && visible.includes('P3') && visible.includes('PGS000002'));
assert(!visible.includes('Use PGS000002') && !visible.includes('P91'));
assert(!visible.includes('data-pgs-tier="research"'));
assert(first.split('<details')[1].includes('data-pgs-tier="research"'));
assert.equal((changed.match(/data-pgs-evidence-note/g)||[]).length,1);
const mixed=prsTraitCard({...trait,model_range:{available:2,min:3,max:5,label:'P3–5',count_label:'2 models',exclusion_label:'One model lacks genome readings',models:[
    {pgs_id:'PGS000002',evidence:'research',evidence_label:'Research',role:'main',percentile:3},
    {pgs_id:'PGS000003',evidence:'supportive',evidence_label:'Supportive',role:'main',percentile:5}
]}},false,'EUR');
const mixedVisible=mixed.split('<details')[0];
assert(mixedVisible.includes('data-pgs-tier="research"') && mixedVisible.includes('data-pgs-tier="supportive"'));
assert(mixed.includes('data-pgs-science'));
assert(mixedVisible.includes('One model lacks genome readings'));
assert(prsTraitCard({label:'Unknown',pgs_id:'PGS000004'},false,'EUR').includes('data-pgs-tier="unknown"'));

const archived=renderPRS({available:true,stats:{},high:[],categories:[{traits:[
    {...trait,panel_paused:true,patient_models:[],paused_models:[{pgs_id:'PGS000002',note:'source mismatch'}]}]}]});
assert(!archived.includes('Synthetic'));
assert(!archived.includes('source mismatch'));
assert.equal(prsDecision({}),'');

const calls=[], nodes=[],document={createElement:()=>({dataset:{},textContent:'',append(){},add(){},setAttribute(){}})};
function Option(v){this.value=v;}
const target={append(...items){nodes.push(...items);}},openButton={};
const box={dataset:{prsPair:'PGS000001'},querySelector:q=>q==='select'?{value:'PGS000003'}:q==='[data-prs-open]'?openButton:target};
const button=run=>({closest:()=>box,hasAttribute:()=>run});
let active=true;
const viewLifecycle={current:()=>active};
const viewPost=()=>async(url,body)=>{
  assert.equal(url,'/api/prs/compare');calls.push(body);
  return body.confirm?{status:'compared',models:[{pgs_id:'PGS000003',reliable:false,message:'withheld',percentile:99}]}
                     :{status:'preview',options:['PGS000002','PGS000003'],primary:body.primary};
};
(async()=>{
  await comparePrs(button(false));
  assert.deepEqual(calls[0],{primary:'PGS000001',confirm:false});
  assert.ok(nodes.some(n=>n.dataset?.prsRun===''));
  await comparePrs(button(true));
  assert.deepEqual(calls[1],{primary:'PGS000001',confirm:true,alternative:'PGS000003',background:true,bam:false,remember:false});
  assert.ok(nodes.some(n=>n.textContent.includes('withheld')));
  assert.ok(nodes.every(n=>!n.textContent.includes('P99')));
  const size=nodes.length;active=false;await comparePrs(button(true));
  assert.equal(nodes.length,size);
})().catch(err=>{console.error(err);process.exit(1);});
"""
        run = subprocess.run(["node", "-e", script], timeout=60, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, encoding="utf-8")
        self.assertEqual(0, run.returncode, run.stderr)
