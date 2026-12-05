import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const launcher=fileURLToPath(new URL('../adapters/kilo/morphe-headless.mjs',import.meta.url));
const model='kilo/synthetic/explicit:free';
function fixture(t, mode) {
  const root=mkdtempSync(join(tmpdir(),'morphe-headless-test-'));
  t.after(()=>rmSync(root,{recursive:true,force:true}));
  const project=join(root,'project'),run=join(root,'run'),evidence=join(root,'evidence'),bin=join(root,'bin');
  for(const p of [project,run,evidence,bin])mkdirSync(p,{mode:0o700});
  const core=join(project,'.agents/skills/morphe-alpha/core'),plugin=join(project,'.kilo/plugin');
  mkdirSync(core,{recursive:true});mkdirSync(plugin,{recursive:true});
  writeFileSync(join(plugin,'morphe-native.js'),'// synthetic plugin\n');
  const state=join(run,'state.json');
  const initial={project,bound:true,run_dir:run,capability_mode:'implementation',completion_allowed:false,blockers:[],state:'prepared',synthesis_required:false,synthesis_recorded:false};
  writeFileSync(state,JSON.stringify(initial),{mode:0o600});
  writeFileSync(join(core,'workflow.py'),"import json, os\nprint(open(os.environ['SYNTHETIC_STATE']).read())\n");
  const prompt=join(root,'brief.txt');writeFileSync(prompt,'Synthetic implementation prompt');
  const fake=join(bin,'kilo');
  writeFileSync(fake,[
    '#!/usr/bin/env node',
    "const fs=require('node:fs'); const path=process.env.SYNTHETIC_STATE; const state=JSON.parse(fs.readFileSync(path));",
    "const args=process.argv.slice(2); const session='ses_fixture'; const resumed=args.includes('--session');",
    "if(resumed && args[args.indexOf('--session')+1]!==session)process.exit(9);",
    "if(process.env.MORPHE_KILO_GATE!=='1')process.exit(8);",
    "const attempt=resumed?'2':'1'; const mode=process.env.SYNTHETIC_MODE;",
    "const emit=(type,id,part)=>{const s=JSON.stringify({type,sessionID:session,part:{type:({'step_start':'step-start','step_finish':'step-finish','tool_use':'tool','text':'text'})[type],id:'p'+attempt+id,sessionID:session,messageID:'m'+attempt,...part}});console.log(s);console.log(s);};",
    "emit('step_start','a',{}); emit('tool_use','b',{callID:'c'+attempt,tool:'morphe_status',state:{status:'completed',output:JSON.stringify({ok:true,data:state})}});",
    "if(mode==='interrupted')process.exit(7);",
    "if(!resumed)Object.assign(state,{state:'checked',qa:{status:'no_static_errors'}});",
    "if(resumed && mode!=='no-progress')Object.assign(state,{state:'candidate_pending_external_review',review_evidence:'self_reported'});",
    "fs.writeFileSync(path,JSON.stringify(state));emit('step_finish','c',{reason:'stop'});"
  ].join('\n')+'\n',{mode:0o700});
  return {root,project,run,evidence,state,prompt,env:{...process.env,PATH:bin+':'+process.env.PATH,SYNTHETIC_STATE:state,SYNTHETIC_MODE:mode}};
}
function invoke(f,recover) {
  const r=spawnSync(process.execPath,[launcher,'run','--project',f.project,'--run',f.run,'--model',model,'--prompt-file',f.prompt,'--evidence-parent',f.evidence,'--recover',String(recover),'--budget-seconds','30'],{env:f.env,encoding:'utf8',timeout:40000});
  assert.equal(r.error,undefined,r.stderr);
  const result=JSON.parse(r.stdout);
  assert.equal(r.status,result.exit_code);
  return result;
}
test('first-pass incomplete is preserved without opt-in',t=>{
  const f=fixture(t,'normal'),r=invoke(f,0);
  assert.equal(r.outcome,'protocol_incomplete');assert.equal(r.attempts,1);assert.equal(r.assisted,false);
});
test('explicit recovery uses same session and separates assisted result',t=>{
  const f=fixture(t,'normal'),r=invoke(f,2);
  assert.equal(r.outcome,'candidate_pending_external_review');assert.equal(r.first_pass_outcome,'protocol_incomplete');
  assert.equal(r.assisted,true);assert.equal(r.attempts,2);assert.equal(r.session_id,'ses_fixture');assert.equal(r.completion_allowed,false);
  assert.equal(JSON.parse(readFileSync(join(r.evidence,'attempt-2/result.json'),'utf8')).trace.tool_calls,1);
  assert.ok(readdirSync(r.evidence).includes('summary.json'));
});
test('no second retry without stage progress',t=>{
  const f=fixture(t,'no-progress'),r=invoke(f,2);
  assert.equal(r.outcome,'no_recoverable_progress');assert.equal(r.attempts,2);
});
test('nonzero runtime cannot trigger recovery',t=>{
  const f=fixture(t,'interrupted'),r=invoke(f,2);
  assert.equal(r.outcome,'runtime_failed_or_interrupted');assert.equal(r.attempts,1);
});
