// Maintainer-only experimental foreground launcher. Linux / GNU timeout.
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { closeSync, lstatSync, mkdirSync, mkdtempSync, openSync, readFileSync, realpathSync, rmdirSync, writeFileSync } from 'node:fs';
import { isAbsolute, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { inspectEvents, decision } from './morphe-session.mjs';
import { verifyProtocol } from './morphe-native.mjs';

const root = resolve(fileURLToPath(new URL('../..', import.meta.url)));
const MAX_BUFFER = 8 * 1024 * 1024;
const require = (ok, message) => { if (!ok) throw new Error(message); };
const within = (a,b) => {const r=relative(a,b);return r===''||(!r.startsWith('../')&&r!=='..'&&!isAbsolute(r));};
const overlap = (a,b) => within(a,b)||within(b,a);
const hash = path => createHash('sha256').update(readFileSync(path)).digest('hex');
const privateWrite = (path, content) => writeFileSync(path,content,{mode:0o600,flag:'wx'});
const record = (path, data) => privateWrite(path,JSON.stringify(data,null,2)+'\n');
function directory(path, privateOnly=false) {
  require(typeof path==='string'&&isAbsolute(path)&&realpathSync(path)===path,'Use canonical absolute directories');
  const s=lstatSync(path);
  require(s.isDirectory()&&s.uid===process.getuid()&&(!privateOnly||!(s.mode&0o077)),'Directory must be user-owned and private when required');
  return path;
}
function integer(value, min, max) {
  require(/^\d+$/.test(value),'Expected integer option');
  const n=Number(value); require(Number.isSafeInteger(n)&&n>=min&&n<=max,'Option outside supported bounds'); return n;
}
export function main(argv=process.argv.slice(2)) {
  const {values,positionals}=parseArgs({args:argv,allowPositionals:true,options:{
    project:{type:'string'},run:{type:'string'},model:{type:'string'},'prompt-file':{type:'string'},'evidence-parent':{type:'string'},
    recover:{type:'string',default:'0'},'budget-seconds':{type:'string',default:'300'}
  }});
  require(positionals.length===1&&positionals[0]==='run','Expected run --project PATH --run PATH --model ID --prompt-file PATH --evidence-parent PATH [--recover 0..2] [--budget-seconds 30..900]');
  const project=directory(values.project), run=directory(values.run,true), parent=directory(values['evidence-parent'],true);
  require(!overlap(project,run)&&!overlap(parent,project)&&!overlap(parent,run)&&!within(root,parent)&&!within(root,project)&&!within(root,run),'Evidence, project and RUN must be separate and outside the repository');
  const model=values.model;
  require(typeof model==='string'&&/^kilo\/[A-Za-z0-9._-]+\/[A-Za-z0-9._-]+:free$/.test(model),'Choose an explicit free model, not a router');
  const retries=integer(values.recover,0,2), budget=integer(values['budget-seconds'],30,900);
  const promptFile=values['prompt-file'];
  require(typeof promptFile==='string'&&isAbsolute(promptFile)&&lstatSync(promptFile).isFile()&&lstatSync(promptFile).size<=65536,'Use an absolute regular prompt file (max 64 KiB)');
  const prompt=readFileSync(promptFile,'utf8');require(prompt.trim()&&!prompt.includes('\0')&&!prompt.startsWith('-'),'Invalid prompt');
  const core=join(project,'.agents/skills/morphe-alpha/core/workflow.py'), statePath=join(run,'state.json');
  require(lstatSync(core).isFile()&&lstatSync(statePath).isFile(),'Installed CORE and state required');
  require(lstatSync(join(project,'.kilo/plugin/morphe-native.js')).isFile(),'Install the native plugin first');
  const evidence=mkdtempSync(join(parent,'headless-'));
  const lock=join(run,'.headless-launcher.lock');
  mkdirSync(lock,{mode:0o700});
  const deadline=performance.now()+budget*1000;
  const left=()=>Math.max(0,Math.floor(deadline-performance.now()));
  const status=()=>{
    if(left()<=0)return {ok:false,error:'Budget exhausted'};
    const r=spawnSync('python3',[core,'status'],{cwd:project,encoding:'utf8',timeout:Math.min(left(),60000),killSignal:'SIGKILL',maxBuffer:MAX_BUFFER});
    try{return {ok:r.status===0&&!r.signal&&!r.error,data:JSON.parse(r.stdout)};}catch{return {ok:false,error:'CORE status unavailable'};}
  };
  const attempts=[], previousMessages=[], previousCalls=[];
  let session=null, outcome='preflight_refused', expectedHash=null, firstPass=null;
  try {
    record(join(evidence,'configuration.json'),{project,run,model,retries,budget_seconds:budget,prompt_sha256:createHash('sha256').update(prompt).digest('hex')});
    let before=status();
    const d=before.data;
    require(before.ok&&d?.bound===true&&d.run_dir===run&&d.capability_mode==='implementation'&&d.state==='prepared'&&d.completion_allowed===false&&Array.isArray(d.blockers)&&!d.blockers.length,'Fresh bound implementation run required');
    require(JSON.parse(readFileSync(statePath,'utf8')).project===project,'RUN project mismatch');
    expectedHash=hash(statePath);
    for(let i=0;i<=retries;i++){
      require(hash(statePath)===expectedHash,'RUN state changed between attempts');
      // Recheck authorization and freshness immediately before every launch.
      const fresh=status();
      require(fresh.ok&&JSON.stringify(fresh.data)===JSON.stringify(before.data),'CORE changed between attempts');
      const milliseconds=left()-2500;
      if(milliseconds<1000){outcome='budget_exhausted';break;}
      const message=i===0?prompt:'Continue the same authorized implementation. Start by calling morphe_status. Follow its actual next action; inspect the existing deliverables, do not restart the design, change scope or authorization, or claim unperformed checks. Stop on refusal or unresolved blockers.';
      const args=['--kill-after=2s',(milliseconds/1000).toFixed(3)+'s','kilo','run','--dir',project,'--model',model,'--agent','code','--format','json',...(session?['--session',session]:[]),message];
      // Write private logs directly. Do not kill GNU timeout on buffer overflow:
      // it supervises the foreground process group and supplies its own kill grace.
      const dir=join(evidence,'attempt-'+(i+1));mkdirSync(dir,{mode:0o700});
      const eventsPath=join(dir,'events.jsonl'), stderrPath=join(dir,'stderr.log');
      const stdout=openSync(eventsPath,'wx',0o600);
      let stderr, r;
      try {
        stderr=openSync(stderrPath,'wx',0o600);
        r=spawnSync('timeout',args,{cwd:project,env:{...process.env,MORPHE_KILO_GATE:'1'},stdio:['ignore',stdout,stderr]});
      } finally { closeSync(stdout); if(stderr!==undefined)closeSync(stderr); }
      const runtime={status:r.status??null,signal:r.signal??null,error:r.error?String(r.error.code??'spawn_error'):null};
      let trace=null,traceError=null;
      try {
        require(lstatSync(eventsPath).size<=MAX_BUFFER&&lstatSync(stderrPath).size<=MAX_BUFFER,'Evidence exceeds inspection limit');
        trace=inspectEvents(readFileSync(eventsPath,'utf8'),session,previousMessages,previousCalls);
      } catch(e){traceError=e.message;}
      if(trace){session=trace.session_id;previousMessages.push(...trace.message_ids);previousCalls.push(...trace.call_ids);}
      const after=status(), protocol=verifyProtocol(after,run);
      outcome=decision({before,after,trace,runtime,expectedRun:run,remaining:left(),retriesLeft:retries-i,protocolComplete:protocol.protocol_complete});
      const item={attempt:i+1,assisted:i>0,runtime,trace,trace_error:traceError,protocol,outcome,remaining_ms:left()};
      attempts.push(item);record(join(dir,'result.json'),item);
      if(i===0)firstPass=outcome==='resume'?'protocol_incomplete':outcome;
      if(outcome!=='resume')break;
      expectedHash=hash(statePath);before=after;
    }
  } catch(e) {
    outcome='launcher_refused';
    record(join(evidence,'refusal.json'),{error:e.message});
  } finally {rmdirSync(lock);}
  const result={outcome,accepted:outcome==='candidate_pending_external_review',completion_allowed:false,first_pass_outcome:firstPass,assisted:attempts.length>1,attempts:attempts.length,session_id:session,evidence,exit_code:outcome==='candidate_pending_external_review'?0:1};
  record(join(evidence,'summary.json'),result);
  return result;
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  try{const result=main();console.log(JSON.stringify(result,null,2));process.exitCode=result.exit_code;}
  catch(e){console.error('MORPHE headless refused: '+e.message);process.exitCode=2;}
}
