import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync, realpathSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

const ROOT=fileURLToPath(new URL('../',import.meta.url));

test('installed native bridge uses real bound CORE and rejects stale completion',async t=>{
  const base=realpathSync(mkdtempSync(join(tmpdir(),'morphe-native-integration-')));
  t.after(()=>rmSync(base,{recursive:true,force:true}));
  const original=process.env.XDG_STATE_HOME;
  process.env.XDG_STATE_HOME=join(base,'state');
  t.after(()=>{if(original===undefined) delete process.env.XDG_STATE_HOME; else process.env.XDG_STATE_HOME=original;});
  const project=join(base,'project');
  const run=join(base,'run');
  mkdirSync(project);
  mkdirSync(run,{mode:0o700});
  mkdirSync(join(project,'assets'));
  writeFileSync(join(project,'assets/credit.txt'),'Synthetic fixture');
  const shell=(program,args)=>spawnSync(program,args,{cwd:project,encoding:'utf8',timeout:60000});
  const install=shell(process.execPath,[join(ROOT,'scripts/morphe-alpha.mjs'),'install','--project',project]);
  assert.equal(install.status,0,install.stderr);
  const skill=join(project,'.agents/skills/morphe-alpha');
  const core=join(skill,'core/workflow.py');
  const native=join(skill,'adapters/kilo/morphe-native.mjs');
  const prepare=shell('python3',[core,'--run-dir',run,'prepare','--bind','--compact','--project',project,'--sector','hospitality','--page-type','marketing-homepage','--intent','reserve','--section','hero','--brief','Synthetic demo','--require','style.css','--require','script.js','--protect','assets']);
  assert.equal(prepare.status,0,prepare.stderr);
  const {dispatch,runCore,afterWrite}=await import(pathToFileURL(native).href);
  const invoke=(command,args,data)=>runCore(project,command,args,data);
  const call=(action,args={})=>dispatch(invoke,action,args);
  const verify=()=>shell(process.execPath,[native,'verify',run]);
  assert.equal(verify().status,1);
  assert.equal(call('status').data.run_dir,run);
  assert.equal(call('retrieve',{part:'patterns',section:'hero'}).data.data.status,'matches_found');
  const discovery=call('retrieve',{part:'discovery'}).data.data;
  assert.equal(discovery.source_count,59);
  assert.equal(discovery.research_queue.recommended_ids[0],'SRC-008');
  assert.equal(new Set(discovery.research_queue.sources.map(r=>r.id)).size,discovery.research_queue.sources.length);
  const template=call('plan_template').template;
  assert.deepEqual(template.pattern_decisions.map(x=>x.id),['PAT-001','PAT-002']);
  const planned=call('plan',{direction:'Synthetic editorial demo',layout:'Bounded container',media:'No image in fixture',typography:'System',components:'Link',responsive:'Fluid block',content:'Demo only',pattern_decisions:[{id:'PAT-001',use:false,reason:'No image'},{id:'PAT-002',use:false,reason:'Minimal test fixture'}]});
  assert.equal(planned.data?.state,'planned',JSON.stringify(planned));
  assert.equal(call('finish').ok,false);
  writeFileSync(join(project,'index.html'),'<main><a href="#missing">Reserve</a></main>');
  writeFileSync(join(project,'style.css'),'main {max-width: 100%;}');
  writeFileSync(join(project,'script.js'),'"use strict";');
  assert.equal(afterWrite(project,invoke).data.state,'repair_required');
  writeFileSync(join(project,'index.html'),'<main id="reserve"><a href="#reserve">Reserve</a></main>');
  assert.equal(afterWrite(project,invoke).data.state,'checked');
  const review=call('review',{composition:'Static fixture only',content:'Demo link present',assets:'Protected credit file unchanged',interaction:'Browser pending',blocking_findings:[]});
  assert.equal(review.data?.state,'reviewed',JSON.stringify(review));
  assert.equal(call('finish').data.state,'candidate_pending_external_review');
  const complete=verify();
  assert.equal(complete.status,0,complete.stderr+complete.stdout);
  assert.equal(JSON.parse(complete.stdout).completion_allowed,false);
  writeFileSync(join(project,'style.css'),'main {color: red;}');
  const stale=verify();
  assert.equal(stale.status,1);
  assert.equal(JSON.parse(stale.stdout).state,'stale');
});

test('installed F2 native bridge validates contextual transfer citations against prepared CORE',async t=>{
  const base=realpathSync(mkdtempSync(join(tmpdir(),'morphe-f2-native-')));
  t.after(()=>rmSync(base,{recursive:true,force:true}));
  const original=process.env.XDG_STATE_HOME;
  process.env.XDG_STATE_HOME=join(base,'state');
  t.after(()=>{if(original===undefined) delete process.env.XDG_STATE_HOME; else process.env.XDG_STATE_HOME=original;});
  const project=join(base,'project'), run=join(base,'run');
  mkdirSync(project);
  mkdirSync(run,{mode:0o700});
  const shell=(program,args)=>spawnSync(program,args,{cwd:project,encoding:'utf8',timeout:60000});
  const installed=shell(process.execPath,[join(ROOT,'scripts/morphe-alpha.mjs'),'install','--project',project]);
  assert.equal(installed.status,0,installed.stderr);
  const skill=join(project,'.agents/skills/morphe-alpha');
  const core=join(skill,'core/workflow.py'), native=join(skill,'adapters/kilo/morphe-native.mjs');
  const prepared=shell('python3',[core,'--run-dir',run,'prepare','--bind','--compact','--synthesis','--contextual-transfers','--project',project,'--sector','furniture','--page-type','product-listing','--intent','compare-products','--section','catalog','--brief','Synthetic product comparison']);
  assert.equal(prepared.status,0,prepared.stderr);
  const {dispatch,runCore}=await import(pathToFileURL(native).href);
  const invoke=(command,args,data)=>runCore(project,command,args,data);
  const call=(action,args={})=>dispatch(invoke,action,args);
  const packet=call('synthesis_template');
  assert.equal(packet.ok,true,JSON.stringify(packet));
  assert.equal(packet.template.evidence_transfers.length,1);
  assert.deepEqual(packet.data.data.contextual_transfer_contract.records['VIS-007'].allowed_uses,['visual_composition']);
  const data={...packet.template,
    alternatives:[{name:'Compare first',layout:'Grid of products',benefit:'Compare attributes',tradeoff:'Less editorial context'},{name:'Details first',layout:'Stacked product detail',benefit:'More description',tradeoff:'More scrolling'}],
    selected:'Compare first',selection_reason:'Comparison is the primary task',
    blueprint:Object.fromEntries(Object.keys(packet.template.blueprint).map(k=>[k,'Synthetic proposed '+k])),
    pattern_decisions:packet.template.pattern_decisions.map(row=>({...row,use:false,reason:'Compare mechanism independently'})),
    evidence_transfers:[{section:'catalog',approach:'contextual_hypothesis',evidence:[{id:'VIS-007',use_as:'wide_viewport'}],rationale:'Compare composition',verification:'Inspect actual viewport later'}]};
  assert.equal(call('synthesize',data).ok,false);
  assert.equal(call('status').data.state,'prepared');
  data.evidence_transfers[0].evidence[0].use_as='visual_composition';
  const accepted=call('synthesize',data);
  assert.equal(accepted.ok,true,JSON.stringify(accepted));
  assert.equal(accepted.data.state,'planned');
  assert.deepEqual(accepted.data.contextual_transfer_review.sections[0].missing_recorded_viewport_classes,['wide','narrow']);
  assert.equal(accepted.data.contextual_transfer_review.quality_verified,false);
  assert.deepEqual(call('blueprint').data.data.evidence_transfers,data.evidence_transfers);
});
