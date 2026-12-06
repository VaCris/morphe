import { test } from 'node:test';
import { inspectEvents, decision } from '../adapters/kilo/morphe-session.mjs';
function need(ok, message) { if (!ok) throw new Error(message); }

function fixtureEvents() {
  const sid='ses_synthetic', first='msg_a', second='msg_b';
  const event=(type,id,msg,part)=>JSON.stringify({type,sessionID:sid,part:{type:({step_start:'step-start',step_finish:'step-finish',tool_use:'tool',text:'text'})[type],sessionID:sid,id,messageID:msg,...part}});
  const metrics={tokens:{input:10,output:2,reasoning:3,cache:{read:4,write:0}},cost:0};
  const lines=[
    event('step_start','p1',first,{}),
    event('tool_use','p2',first,{callID:'call_a',tool:'morphe_status',state:{status:'completed',output:JSON.stringify({ok:true,data:{run_dir:'/synthetic/run',bound:true,capability_mode:'implementation',state:'prepared'}})}}),
    event('step_finish','p3',first,{reason:'tool-calls',...metrics}),
    event('step_start','p4',second,{}),
    event('text','p5',second,{text:'Synthetic result'}),
    event('step_finish','p6',second,{reason:'stop',...metrics})
  ];
  return lines;
}

function fixtureDecision() {
 const data={bound:true,run_dir:'/synthetic/run',capability_mode:'implementation',completion_allowed:false,blockers:[],state:'prepared'};
 return {before:{ok:true,data},after:{ok:true,data:{...data,state:'checked',qa:{status:'no_static_errors'}}},trace:inspectEvents(fixtureEvents().join('\n')),runtime:{status:0,signal:null,error:null},expectedRun:data.run_dir,remaining:100,retriesLeft:2,protocolComplete:false};
}

function equal(actual,expected){need(actual===expected,`Expected ${expected}; got ${actual}`);}

function rejects(fn){let thrown=false;try{fn()}catch{thrown=true}need(thrown,'Expected rejection');}

test('dedup', function dedup(){const e=fixtureEvents();const r=inspectEvents(e.flatMap(x=>[x,x]).join('\n'));equal(r.raw_events,12);equal(r.unique_events,6);equal(r.tool_calls,1);equal(r.reported_usage.input,20);});
test('malformed', function malformed(){rejects(()=>inspectEvents('{'));});
test('unknown', function unknown(){rejects(()=>inspectEvents(JSON.stringify({type:'error'})));});
test('conflicting', function conflicting(){let e=fixtureEvents();e.splice(2,0,e[1].replace('prepared','checked'));rejects(()=>inspectEvents(e.join('\n')));});
test('wrongSession', function wrongSession(){rejects(()=>inspectEvents(fixtureEvents().join('\n'),'ses_other'));});
test('replayMessage', function replayMessage(){rejects(()=>inspectEvents(fixtureEvents().join('\n'),null,['msg_a']));});
test('replayCall', function replayCall(){rejects(()=>inspectEvents(fixtureEvents().join('\n'),null,[],['call_a']));});
test('incomplete', function incomplete(){rejects(()=>inspectEvents(fixtureEvents().slice(0,-1).join('\n')));});
test('unsafeTool', function unsafeTool(){let e=fixtureEvents();e[1]=e[1].replace('morphe_status','bash');equal(inspectEvents(e.join('\n')).unsafe_tools,true);});
test('toolFailed', function toolFailed(){let e=fixtureEvents();e[1]=e[1].replace('"completed"','"error"');equal(inspectEvents(e.join('\n')).tool_failure,true);});
test('resume', function resume(){equal(decision(fixtureDecision()),'resume');});
test('noRetryByDefault', function noRetryByDefault(){equal(decision({...fixtureDecision(),retriesLeft:0}),'protocol_incomplete');});
test('noProgress', function noProgress(){let f=fixtureDecision();equal(decision({...f,before:f.after}),'no_recoverable_progress');});
test('interrupted', function interrupted(){equal(decision({...fixtureDecision(),runtime:{status:null,signal:'SIGINT'}}),'runtime_failed_or_interrupted');});
test('budget', function budget(){equal(decision({...fixtureDecision(),remaining:0}),'budget_exhausted');});
test('wrongBinding', function wrongBinding(){let f=fixtureDecision();f.after.data.run_dir='/other';equal(decision(f),'protocol_refused');});
test('blockers', function blockers(){let f=fixtureDecision();f.after.data.blockers=['protected_files_changed'];equal(decision(f),'protocol_refused');});
test('candidate', function candidate(){equal(decision({...fixtureDecision(),protocolComplete:true}),'candidate_pending_external_review');});
test('noNativeStatus', function noNativeStatus(){let f=fixtureDecision();f.trace.status_reports=[];equal(decision(f),'trace_refused');});
test('stale', function stale(){let f=fixtureDecision();f.after.ok=false;equal(decision(f),'protocol_refused');});
test('reviewProgress', function reviewProgress(){let f=fixtureDecision();f.before=f.after;f.after={ok:true,data:{...f.before.data,state:'reviewed',review_evidence:'self_reported'}};equal(decision(f),'resume');});
test('missingSynthesis', function missingSynthesis(){let f=fixtureDecision();f.after.data.synthesis_required=true;equal(decision(f),'protocol_refused');});
test('missingMetrics', function missingMetrics(){let e=fixtureEvents();e[2]=e[2].replace('"cost":0','"cost":null');equal(inspectEvents(e.join('\n')).reported_usage,null);});

function transportPair(event, delta=1) {
  const first={...JSON.parse(event),timestamp:1000};
  const second={...first,timestamp:1000+delta};
  return [JSON.stringify(first),JSON.stringify(second)];
}

test('observed R01 shape: two one-ms transport variations, four tool calls',()=>{
  const template=fixtureEvents().map(JSON.parse);
  const tools=['morphe_status','morphe_plan_template','morphe_plan','write'];
  const unique=[];
  for (let i=0;i<5;i++) {
    const messageID='msg_'+i;
    const step=(event, suffix)=>({...event,part:{...structuredClone(event.part),messageID,id:'p_'+i+'_'+suffix}});
    unique.push(step(template[0],'start'));
    if(i<4){
      const tool=step(template[1],'tool');
      tool.part.callID='call_'+i;
      tool.part.tool=tools[i];
      if(i>0)tool.part.state.output=i===3?'Synthetic write result':JSON.stringify({ok:true});
      unique.push(tool);
    }else unique.push(step(template[4],'text'));
    unique.push(step(i===4?template[5]:template[2],'finish'));
  }
  const raw=unique.flatMap((event,i)=>{
    const first={...event,timestamp:1000+i*100};
    const jitter=i===5||i===10;
    return [JSON.stringify(first),JSON.stringify({...first,timestamp:first.timestamp+(jitter?1:0)})];
  });
  const r=inspectEvents(raw.join('\n'));
  equal(r.raw_events,30);equal(r.unique_events,15);equal(r.duplicate_events,15);
  equal(r.timestamp_variant_duplicates,2);equal(r.tool_calls,4);
  equal(r.reported_usage.input,50);equal(r.termination,'stop');
  equal(r.tool_failure,false);
  equal(decision({...fixtureDecision(),trace:r}),'resume');
});

test('equivalent serialization is not a content conflict',()=>{
  const e=fixtureEvents();const event=JSON.parse(e[1]);
  e.splice(2,0,JSON.stringify({part:event.part,sessionID:event.sessionID,type:event.type}));
  const r=inspectEvents(e.join('\n'));
  equal(r.duplicate_events,1);equal(r.timestamp_variant_duplicates,0);
});

test('reject timestamp delta greater than observed tolerance',()=>{
  const e=fixtureEvents();e.splice(1,1,...transportPair(e[1],2));
  rejects(()=>inspectEvents(e.join('\n')));
});

test('reject missing or noninteger outer timestamp in variant',()=>{
  for(const value of [undefined,'1001',1000.5,null]){
    const e=fixtureEvents();const [a,b]=transportPair(e[1]);
    e.splice(1,1,a,JSON.stringify({...JSON.parse(b),timestamp:value}));
    rejects(()=>inspectEvents(e.join('\n')));
  }
});

test('reject changed tool output despite one-ms outer timestamp',()=>{
  const e=fixtureEvents();const [a,b]=transportPair(e[1]);
  e.splice(1,1,a,b.replace('prepared','checked'));
  rejects(()=>inspectEvents(e.join('\n')));
});

test('reject changed finish metrics despite one-ms outer timestamp',()=>{
  const e=fixtureEvents();const [a,b]=transportPair(e[2]);
  const changed=JSON.parse(b);changed.part.tokens.input++;
  e.splice(2,1,a,JSON.stringify(changed));
  rejects(()=>inspectEvents(e.join('\n')));
});

test('reject changed nested time despite one-ms outer timestamp',()=>{
  const e=fixtureEvents();const [a,b]=transportPair(e[1]);
  const first=JSON.parse(a),second=JSON.parse(b);
  first.part.state.time={start:500,end:600};
  second.part.state.time={start:500,end:601};
  e.splice(1,1,JSON.stringify(first),JSON.stringify(second));
  rejects(()=>inspectEvents(e.join('\n')));
});

test('timestamp tolerance never accumulates across repeated emissions',()=>{
  const e=fixtureEvents();const [a,b]=transportPair(e[1]);
  e.splice(1,1,a,b,JSON.stringify({...JSON.parse(b),timestamp:1002}));
  rejects(()=>inspectEvents(e.join('\n')));
});

test('corrected review argument refusal remains a strict trace failure',()=>{
  const events=fixtureEvents();
  const template=JSON.parse(events[1]);
  const review=(id,output)=>JSON.stringify({...template,part:{...template.part,id,callID:'call_'+id,tool:'morphe_review',state:{status:'completed',output:JSON.stringify(output)}}});
  events.splice(2,0,
    review('review_wrong',{ok:false,error_code:'REVIEW_ARGUMENTS_INVALID',error:'Invalid REVIEW arguments',next_action:'morphe_status'}),
    review('review_corrected',{ok:true}));
  const trace=inspectEvents(events.join('\n'));
  equal(trace.tool_failure,true);
  equal(trace.unsafe_tools,false);
  equal(decision({...fixtureDecision(),trace,protocolComplete:true}),'trace_refused');
});
