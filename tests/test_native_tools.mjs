import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { dispatch, runCore, verifyProtocol, afterWrite, writeBlockMessage } from '../adapters/kilo/morphe-native.mjs';

// A real Python subprocess with synthetic responses; not a CORE or Kilo integration test.
function fixture(t, mode = 'implementation') {
  const root = mkdtempSync(join(tmpdir(), 'morphe-native-'));
  t.after(() => rmSync(root, {recursive: true, force: true}));
  const directory = join(root, 'project');
  const coreDir = join(directory, '.agents/skills/morphe-alpha/core');
  mkdirSync(coreDir, {recursive: true});
  const script = join(coreDir, 'workflow.py');
  writeFileSync(script, `import sys, json
command = sys.argv[1]
mode = '${mode}'
if mode != 'implementation' and command not in ('status','packet'):
    print('MORPHE_GATE_BLOCKED: MORPHE_CAPABILITY_BLOCKED: '+command+' is not authorized in '+mode,file=sys.stderr); sys.exit(1)
if command == 'status':
    print(json.dumps({'state': 'planned' if __import__('os').path.exists('planned') else 'prepared','bound':True,'capability_mode':mode,'run_dir':'/synthetic/run','candidate_ids':['PAT-001','PAT-005'],'declared_files':['index.html','style.css'],'blockers':[], 'completion_allowed':False}))
elif command == 'plan':
    data = json.load(sys.stdin)
    assert sorted(data['pattern_decisions']) == ['PAT-001','PAT-005']
    assert data['pattern_decisions']['PAT-001']['use'] is True
    print(json.dumps({'state':'planned','bound':True,'capability_mode':mode,'run_dir':'/synthetic/run','blockers':[]}))
elif command == 'packet':
    assert sys.argv[2:] == ['--part','patterns','--section','hero']
    print(json.dumps({'part':'patterns','data':{'status':'matches_found'},'bound':True,'capability_mode':mode,'run_dir':'/synthetic/run'}))
elif command == 'check':
    print(json.dumps({'state':'repair_required','blockers':['static_qa_failed'],'bound':True,'capability_mode':mode,'run_dir':'/synthetic/run'})); sys.exit(1)
elif command == 'finish':
    print('MORPHE_GATE_BLOCKED: Finish requires fresh review',file=sys.stderr); sys.exit(1)
else:
    print('unexpected command',file=sys.stderr); sys.exit(2)
`);
  return { directory, invoke: (command, args, data) => runCore(directory, command, args, data) };
}

const plan = {
  direction:'Editorial',layout:'Bounded',media:'One image',typography:'System serif',components:'Labeled controls',responsive:'Stack',content:'Supplied text',
  pattern_decisions:[{id:'PAT-001',use:true,reason:'Context fit'},{id:'PAT-005',use:false,reason:'Different composition'}],
};

test('status points to actual native plan and exact candidates', t => {
  const {invoke} = fixture(t);
  const result = dispatch(invoke, 'status', {});
  assert.equal(result.ok,true);
  assert.equal(result.next_action,'morphe_plan_template');
  assert.deepEqual(result.data.candidate_ids,['PAT-001','PAT-005']);
});
test('template leaves creative choices empty and includes only retrieved IDs', t => {
  const {invoke} = fixture(t);
  const result = dispatch(invoke,'plan_template',{});
  assert.equal(result.ok,true);
  assert.deepEqual(result.template.pattern_decisions,[{id:'PAT-001',use:null,reason:''},{id:'PAT-005',use:null,reason:''}]);
  assert.equal(result.template.direction,'');
});
test('native plan maps typed decisions into actual JSON stdin', t => {
  const {invoke} = fixture(t);
  assert.equal(dispatch(invoke,'plan',plan).data.state,'planned');
});
test('duplicate decisions are rejected before invocation', t => {
  const {invoke} = fixture(t);
  const result = dispatch(invoke,'plan',{...plan,pattern_decisions:[plan.pattern_decisions[0],plan.pattern_decisions[0]]});
  assert.equal(result.ok,false);
  assert.match(result.error,/duplicate/i);
});
test('retrieval uses fixed command and section flags', t => {
  const {invoke} = fixture(t);
  assert.equal(dispatch(invoke,'retrieve',{part:'patterns',section:'hero'}).data.data.status,'matches_found');
});
test('failed QA preserves structured findings and cannot look successful', t => {
  const {invoke} = fixture(t);
  const result = dispatch(invoke,'check',{});
  assert.equal(result.ok,false);
  assert.equal(result.exit_code,1);
  assert.deepEqual(result.data.blockers,['static_qa_failed']);
  assert.equal(result.next_action,'repair_then_morphe_check');
});
test('failed finish carries exact gate error', t => {
  const {invoke} = fixture(t);
  const result = dispatch(invoke,'finish',{});
  assert.equal(result.ok,false);
  assert.match(result.error,/Finish requires fresh review/);
});
test('completion verifier rejects unfinished, stale and wrong-run results', () => {
  const status = {ok:true,data:{bound:true,capability_mode:'implementation',run_dir:'/synthetic/run',state:'planned',blockers:[],completion_allowed:false}};
  assert.equal(verifyProtocol(status,'/synthetic/run').protocol_complete,false);
  status.data.state='candidate_pending_external_review';
  assert.equal(verifyProtocol(status,'/synthetic/other').protocol_complete,false);
  assert.equal(verifyProtocol({...status,ok:false},'/synthetic/run').protocol_complete,false);
  status.data.qa={status:'no_static_errors'};
  status.data.review_evidence='self_reported';
  const verdict=verifyProtocol(status,'/synthetic/run');
  assert.equal(verdict.protocol_complete,true);
  assert.equal(verdict.completion_allowed,false);
});
test('unknown operations and unexpected arguments cannot dispatch arbitrary commands', t => {
  const {invoke} = fixture(t);
  assert.equal(dispatch(invoke,'prepare',{}).ok,false);
  assert.equal(dispatch(invoke,'status',{run_dir:'/tmp/other'}).ok,false);
  assert.equal(dispatch(invoke,'retrieve',{part:'patterns',section:'--run-dir'}).ok,false);
});

test('automatic check waits until planned deliverables exist', t => {
  const {directory,invoke} = fixture(t);
  writeFileSync(join(directory,'planned'),'');
  writeFileSync(join(directory,'index.html'),'<main>Demo</main>');
  assert.equal(afterWrite(directory,invoke),null);
  writeFileSync(join(directory,'style.css'),'main {}');
  assert.equal(afterWrite(directory,invoke).data.state,'repair_required');
});

test('restricted mode never recommends plan in status or template', t => {
  for (const mode of ['read-only','guard-test']) {
    const {invoke} = fixture(t,mode);
    assert.equal(dispatch(invoke,'status',{}).next_action,'report_and_stop');
    const result = dispatch(invoke,'plan_template',{});
    assert.equal(result.ok,true);
    assert.equal(result.next_action,'report_and_stop');
    assert.equal(result.template.pattern_decisions.length,2);
  }
});
test('native mutation refusal is terminal for the operation', t => {
  const {invoke} = fixture(t,'guard-test');
  for (const [action,args] of [['plan',plan],['check',{}],['finish',{}]]) {
    const result = dispatch(invoke,action,args);
    assert.equal(result.ok,false);
    assert.match(result.error,/MORPHE_CAPABILITY_BLOCKED/);
    assert.equal(result.next_action,'report_and_stop');
  }
});
test('write denial never instructs agent to change authorization', () => {
  const error = new Error('MORPHE_GATE_BLOCKED: MORPHE_CAPABILITY_BLOCKED: authorize-write is not authorized in guard-test');
  assert.match(writeBlockMessage(error),/stop/i);
  assert.doesNotMatch(writeBlockMessage(error),/morphe_plan/);
  assert.doesNotMatch(writeBlockMessage(new Error('PLAN must succeed before write/edit')),/morphe_plan/);
});
test('restricted mode cannot satisfy implementation completion verifier', () => {
  const status={ok:true,data:{bound:true,capability_mode:'guard-test',run_dir:'/synthetic/run',state:'candidate_pending_external_review',blockers:[],qa:{status:'no_static_errors'},review_evidence:'self_reported',completion_allowed:false}};
  assert.equal(verifyProtocol(status,'/synthetic/run').protocol_complete,false);
});

test('typed technical commitments and claims reach CORE without transformation', () => {
  const evidence=[{file:'style.css',feature:'css-grid'}];
  const calls=[];
  const invoke=(command,args,data)=>{calls.push({command,data});return {ok:true};};
  assert.equal(dispatch(invoke,'plan',{...plan,technical_commitments:evidence}).ok,true);
  assert.deepEqual(calls[0].data.technical_commitments,evidence);
  const review={composition:'Grid',content:'Supplied',assets:'Intact',interaction:'Pending',blocking_findings:[],technical_claims:evidence};
  assert.equal(dispatch(invoke,'review',review).ok,true);
  assert.deepEqual(calls[1].data.technical_claims,evidence);
  assert.equal(dispatch(invoke,'review',{...review,technical_claims:[{file:'style.css',feature:'unknown'}]}).ok,false);
  assert.equal(calls.length,2);
});

test('native retrieval supports multisector sections without arbitrary flags', () => {
  for (const section of ['catalog','dashboard','table']) {
    const invoke=(command,args)=>{assert.equal(command,'packet');assert.deepEqual(args,['--part','patterns','--section',section]);return {ok:true};};
    assert.equal(dispatch(invoke,'retrieve',{part:'patterns',section}).ok,true);
  }
});

test('native synthesis maps exact pattern decisions and default commitments', () => {
  const blueprint={...Object.fromEntries(['direction','layout','media','typography','components','responsive','content','visual_system','initial_state','verification'].map(k=>[k,'Concrete '+k]))};
  const alternative={name:'A',layout:'Stack',benefit:'Flow',tradeoff:'Scroll'};
  const data={alternatives:[alternative,{...alternative,name:'B',layout:'Split'}],selected:'A',selection_reason:'Task order',blueprint,pattern_decisions:[{id:'PAT-010',use:false,reason:'Task context'}]};
  const invoke=(command,args,payload)=>{assert.equal(command,'synthesize');assert.deepEqual(payload.pattern_decisions,{'PAT-010':{use:false,reason:'Task context'}});assert.deepEqual(payload.technical_commitments,[]);return {ok:true};};
  assert.equal(dispatch(invoke,'synthesize',data).ok,true);
  assert.equal(dispatch(invoke,'synthesize',{...data,evidence_transfers:undefined}).ok,true);
  assert.equal(dispatch(invoke,'synthesize',{...data,pattern_decisions:[data.pattern_decisions[0],data.pattern_decisions[0]]}).ok,false);
});
test('native synthesis template returns exact candidates and respects restricted mode', () => {
  for (const mode of ['implementation','guard-test']) {
    const invoke=(command,args)=>{assert.equal(command,'packet');assert.deepEqual(args,['--part','synthesis-template']);return {ok:true,data:{state:'prepared',capability_mode:mode,synthesis_required:true,data:{candidate_ids:['PAT-010'],template:{alternatives:[]}}}};};
    const result=dispatch(invoke,'synthesis_template',{});
    assert.equal(result.next_action,mode==='implementation'?'morphe_synthesize':'report_and_stop');
    assert.deepEqual(result.template.pattern_decisions,[{id:'PAT-010',use:null,reason:''}]);
  }
});

test('review diagnoses observed C01 commitment field mismatch before CORE invocation', () => {
  const review={composition:'Grid',content:'Supplied',assets:'Intact',interaction:'Pending',blocking_findings:[]};
  const calls=[];
  const invoke=(...args)=>{calls.push(args);return {ok:true};};
  const wrong=dispatch(invoke,'review',{...review,technical_commitments:'[{"file":"style.css","feature":"css-grid"}]'});
  assert.equal(wrong.ok,false);
  assert.equal(wrong.error_code,'REVIEW_ARGUMENTS_INVALID');
  assert.match(wrong.error,/unexpected fields: technical_commitments/);
  assert.match(wrong.error,/REVIEW uses technical_claims/);
  assert.equal(calls.length,0);
  const encoded=dispatch(invoke,'review',{...review,technical_claims:'[{"file":"style.css","feature":"css-grid"}]'});
  assert.equal(encoded.ok,false);
  assert.match(encoded.error,/not a JSON string/);
  assert.equal(calls.length,0);
  const corrected={...review,technical_claims:[{file:'style.css',feature:'css-grid'}]};
  assert.equal(dispatch(invoke,'review',corrected).ok,true);
  assert.deepEqual(calls,[['review',[],corrected]]);
});

test('review diagnoses missing, empty and unexpected fields without invoking CORE', () => {
  const result=dispatch(()=>{throw Error('Must not invoke CORE');},'review',{composition:' ',content:'Supplied',assets:'Intact',blocking_findings:'none',run_dir:'/other'});
  assert.equal(result.ok,false);
  assert.equal(result.error_code,'REVIEW_ARGUMENTS_INVALID');
  assert.match(result.error,/missing fields: interaction/);
  assert.match(result.error,/unexpected fields: run_dir/);
  assert.match(result.error,/composition must be a nonempty string/);
  assert.match(result.error,/blocking_findings must be an array/);
});

test('S02 native template exposes a single array submission shape for both conditions', () => {
  for (const ids of [[], ['PAT-012','PAT-013']]) {
    const packet = {candidate_ids:ids, declared_files:['index.html','style.css','script.js'],
      reference_context:{sources:[{reference_id:'REF-012'}]},
      template:{alternatives:[],pattern_decisions:Object.fromEntries(ids.map(id=>[id,{use:null,reason:''}])),technical_commitments:[]}};
    const before = JSON.stringify(packet);
    const result = dispatch(()=>({ok:true,data:{state:'prepared',capability_mode:'implementation',synthesis_required:true,data:packet}}),'synthesis_template',{});
    assert.equal(result.ok,true);
    assert.equal(result.next_action,'morphe_synthesize');
    assert.equal(Object.hasOwn(result.data.data,'template'),false);
    assert.deepEqual(result.template.pattern_decisions,ids.map(id=>({id,use:null,reason:''})));
    assert.deepEqual(result.data.data.reference_context,packet.reference_context);
    assert.deepEqual(result.submission_rules.declared_css_files,['style.css']);
    assert.deepEqual(result.submission_rules.allowed_features,['container-query','css-grid','media-query']);
    assert.match(result.submission_rules.pattern_decisions,ids.length ? /exactly one/ : /pattern_decisions: \[\]/);
    assert.equal(JSON.stringify(packet),before);
  }
});

test('S02 synthesis rejects JavaScript and HTML commitments without calling CORE', () => {
  const blueprint=Object.fromEntries(['direction','layout','media','typography','components','responsive','content','visual_system','initial_state','verification'].map(k=>[k,'Concrete '+k]));
  const alternative={name:'A',layout:'Stack',benefit:'Flow',tradeoff:'Scroll'};
  const data={alternatives:[alternative,{...alternative,name:'B',layout:'Split'}],selected:'A',selection_reason:'Task order',blueprint,pattern_decisions:[]};
  for (const file of ['script.js','index.html']) {
    const result=dispatch(()=>{throw Error('Must not call CORE');},'synthesize',{...data,technical_commitments:[{file,feature:'media-query'}]});
    assert.equal(result.ok,false);
    assert.equal(result.error_code,'SYNTHESIS_ARGUMENTS_INVALID');
    assert.match(result.error,/declared CSS files only/);
  }
  const result=dispatch((command,args,payload)=>{assert.equal(command,'synthesize');assert.deepEqual(payload.pattern_decisions,{});return {ok:true};},'synthesize',data);
  assert.equal(result.ok,true);
});

test('S02 synthesis does not coerce a candidate map or metadata into a native submission', () => {
  const blueprint=Object.fromEntries(['direction','layout','media','typography','components','responsive','content','visual_system','initial_state','verification'].map(k=>[k,'Concrete '+k]));
  const alternative={name:'A',layout:'Stack',benefit:'Flow',tradeoff:'Scroll'};
  const data={alternatives:[alternative,{...alternative,name:'B',layout:'Split'}],selected:'A',selection_reason:'Task order',blueprint,pattern_decisions:[]};
  for (const invalid of [{...data,pattern_decisions:{}},{...data,candidate_ids:[]},{...data,pattern_decisions:'[]'}]) {
    const result=dispatch(()=>{throw Error('Must not call CORE');},'synthesize',invalid);
    assert.equal(result.ok,false);
    assert.equal(result.error_code,'SYNTHESIS_ARGUMENTS_INVALID');
    assert.match(result.error,/pattern_decisions.*array/);
  }
});

test('native retrieve exposes prepared discovery without section or guide override', () => {
  const invoke=(command,args)=>{assert.equal(command,'packet');assert.deepEqual(args,['--part','discovery']);return {ok:true,data:{data:{source_count:59}}};};
  assert.equal(dispatch(invoke,'retrieve',{part:'discovery'}).ok,true);
  assert.equal(dispatch(invoke,'retrieve',{part:'discovery',section:'hero'}).ok,false);
});

test('F2 native synthesis transports typed transfer rows and rejects malformed submissions', () => {
  const blueprint=Object.fromEntries(['direction','layout','media','typography','components','responsive','content','visual_system','initial_state','verification'].map(k=>[k,'Concrete '+k]));
  const alt={name:'A',layout:'Stack',benefit:'Flow',tradeoff:'Scroll'};
  const row={section:'hero',approach:'contextual_hypothesis',evidence:[{id:'VIS-009',use_as:'visual_composition'}],rationale:'Fit task hierarchy',verification:'Inspect rendered content'};
  const data={alternatives:[alt,{...alt,name:'B',layout:'Split'}],selected:'A',selection_reason:'Task order',blueprint,pattern_decisions:[],evidence_transfers:[row]};
  let calls=0;
  const invoke=(command,args,payload)=>{calls++;assert.equal(command,'synthesize');assert.deepEqual(payload.evidence_transfers,[row]);assert.deepEqual(payload.pattern_decisions,{});return {ok:true};};
  assert.equal(dispatch(invoke,'synthesize',data).ok,true);
  for(const invalid of [JSON.stringify([row]),[{...row,evidence:[{id:'VIS-009',use_as:'interaction_verified'}]}],[{...row,url:'https://example.org'}],null]){
    assert.equal(dispatch(()=>{throw Error('Must not call CORE');},'synthesize',{...data,evidence_transfers:invalid}).ok,false);
  }
  assert.equal(calls,1);
  const packet={candidate_ids:[],template:{pattern_decisions:{},evidence_transfers:[{section:'hero',approach:'',evidence:[],rationale:'',verification:''}]},contextual_transfer_contract:{schema:'morphe.synthesis.contextual-transfers/1'}};
  const result=dispatch(()=>({ok:true,data:{state:'prepared',capability_mode:'implementation',synthesis_required:true,data:packet}}),'synthesis_template',{});
  assert.deepEqual(result.template.evidence_transfers,packet.template.evidence_transfers);
  assert.match(result.submission_rules.evidence_transfers,/Required for the authorized F2 run/);
  assert.deepEqual(result.data.data.contextual_transfer_contract,packet.contextual_transfer_contract);
});

test('F2 native verifier cannot claim complete protocol without structural transfer receipt', () => {
  const data={bound:true,capability_mode:'implementation',run_dir:'/synthetic/run',state:'candidate_pending_external_review',synthesis_required:true,synthesis_recorded:true,contextual_transfers_required:true,blockers:[],qa:{status:'no_static_errors'},review_evidence:'self_reported',completion_allowed:false};
  assert.equal(verifyProtocol({ok:true,data},'/synthetic/run').protocol_complete,false);
  const result=verifyProtocol({ok:true,data:{...data,contextual_transfer_review:{status:'structural_checks_passed',quality_verified:false}}},'/synthetic/run');
  assert.equal(result.protocol_complete,true);
  assert.equal(result.completion_allowed,false);
});
