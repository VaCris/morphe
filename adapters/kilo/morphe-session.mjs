import { isDeepStrictEqual } from 'node:util';

// Only the outer transport timestamp may differ, and only by the observed 1 ms.
export function duplicateKind(first, next) {
  if (isDeepStrictEqual(first, next)) return 'equivalent';
  const {timestamp: a, ...left} = first;
  const {timestamp: b, ...right} = next;
  if (Number.isSafeInteger(a) && Number.isSafeInteger(b) && a >= 0 && b >= 0 &&
      Math.abs(a - b) === 1 && isDeepStrictEqual(left, right)) return 'timestamp_variant';
  return 'conflict';
}

function need(ok, message) { if (!ok) throw new Error(message); }

export function inspectEvents(source, expectedSession = null, previousMessages = [], previousCalls = []) {
  const events = new Map(), calls = new Map(), messages = new Set(), sessions = new Set();
  const types = new Set(['step_start','step_finish','tool_use','text']);
  const allowed = new Set(['morphe_status','morphe_retrieve','morphe_plan_template','morphe_plan','morphe_synthesis_template','morphe_synthesize','morphe_blueprint','morphe_check','morphe_review','morphe_finish','read','glob','grep','write','edit']);
  let raw = 0, timestampVariants = 0, active = null, termination = null, unsafe = false, toolFailure = false;
  const statusReports = [], tokens = {input:0,output:0,reasoning:0,cache_read:0,cache_write:0}, tools = [];
  let cost = 0, metricsComplete = true;
  for (const line of source.split(/\r?\n/)) {
    if (!line.trim()) continue;
    raw++;
    let event;
    try { event = JSON.parse(line); } catch { throw new Error('Malformed JSONL'); }
    need(event && types.has(event.type), 'Unknown or error event');
    const p = event.part;
    need(p && [event.sessionID,p.id,p.messageID].every(x=>typeof x==='string'&&x.length>0) && p.sessionID===event.sessionID, 'Invalid event identity');
    need(p.type===({step_start:'step-start',step_finish:'step-finish',tool_use:'tool',text:'text'})[event.type], 'Invalid part type');
    const key=JSON.stringify([event.sessionID,p.messageID,p.id,event.type]);
    if (events.has(key)) {
      const kind = duplicateKind(events.get(key), event);
      need(kind !== 'conflict','Conflicting duplicate event');
      if (kind === 'timestamp_variant') timestampVariants++;
      continue;
    }
    // Compare all subsequent emissions to the first, never a sliding tolerance.
    events.set(key,event);
    sessions.add(event.sessionID); messages.add(p.messageID);
    need(sessions.size===1 && (!expectedSession || event.sessionID===expectedSession), 'Session mismatch');
    need(!previousMessages.includes(p.messageID),'Replayed message');
    need(termination!=='stop','Event after terminal stop');
    if (event.type==='step_start') {
      need(active===null,'Overlapping steps'); active=p.messageID;
    } else {
      need(active===p.messageID,'Event outside matching step');
      if (event.type==='tool_use') {
        need(typeof p.callID==='string'&&p.callID && typeof p.tool==='string'&&p.state, 'Invalid tool event');
        need(!calls.has(p.callID)&&!previousCalls.includes(p.callID),'Reused tool call ID');
        calls.set(p.callID,p.tool); tools.push(p.tool);
        if (!allowed.has(p.tool)) unsafe=true;
        if (p.state.status!=='completed') toolFailure=true;
        if (p.tool.startsWith('morphe_')) {
          let result;
          try { result=JSON.parse(p.state.output); } catch { toolFailure=true; }
          if (result?.ok!==true) toolFailure=true;
          if (p.tool==='morphe_status' && result?.ok===true) {
            const d=result.data;
            need(d && typeof d.run_dir==='string','Missing native status data');
            statusReports.push({run_dir:d.run_dir,bound:d.bound,capability_mode:d.capability_mode,state:d.state});
          }
        }
      } else if (event.type==='step_finish') {
        need(['tool-calls','stop'].includes(p.reason),'Non-normal step termination');
        active=null; termination=p.reason;
        const t=p.tokens;
        const values=[t?.input,t?.output,t?.reasoning,t?.cache?.read,t?.cache?.write,p.cost];
        if (values.every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0)) {
          Object.keys(tokens).forEach((k,i)=>tokens[k]+=values[i]); cost+=values[5];
        } else metricsComplete=false;
      }
    }
  }
  need(raw>0 && active===null && termination==='stop','Incomplete event stream');
  return {session_id:[...sessions][0],raw_events:raw,unique_events:events.size,duplicate_events:raw-events.size,timestamp_variant_duplicates:timestampVariants,
          message_ids:[...messages],call_ids:[...calls.keys()],tools,tool_calls:calls.size,termination,unsafe_tools:unsafe,tool_failure:toolFailure,
          status_reports:statusReports,reported_usage:metricsComplete?{...tokens,cost}:null};
}

export function decision({before,after,trace,runtime,expectedRun,remaining,retriesLeft,protocolComplete}) {
  const valid=s=>s?.ok===true && s.data?.bound===true && s.data.run_dir===expectedRun &&
    s.data.capability_mode==='implementation' && s.data.completion_allowed===false &&
    Array.isArray(s.data.blockers) && !s.data.blockers.length;
  if (runtime?.status!==0 || runtime.signal || runtime.error) return 'runtime_failed_or_interrupted';
  if (!trace || trace.termination!=='stop' || trace.unsafe_tools || trace.tool_failure ||
      !trace.status_reports.length || trace.status_reports.some(s=>s.run_dir!==expectedRun || s.bound!==true || s.capability_mode!=='implementation'))
    return 'trace_refused';
  if (!valid(before)||!valid(after)) return 'protocol_refused';
  if (protocolComplete) return 'candidate_pending_external_review';
  if (remaining<=0) return 'budget_exhausted';
  if (retriesLeft<=0) return 'protocol_incomplete';
  const stages=['prepared','planned','checked','reviewed'];
  if (!['checked','reviewed'].includes(after.data.state) ||
      stages.indexOf(before.data.state)<0 ||
      stages.indexOf(after.data.state)<=stages.indexOf(before.data.state)) return 'no_recoverable_progress';
  if (after.data.qa?.status!=='no_static_errors' ||
      (after.data.state==='reviewed' && after.data.review_evidence!=='self_reported') ||
      (after.data.synthesis_required && after.data.synthesis_recorded!==true)) return 'protocol_refused';
  return 'resume';
}
