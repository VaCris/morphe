import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execute } from '../adapters/kilo/morphe-execution.mjs';

const run='/synthetic/run';
const prepared={ok:true,data:{bound:true,run_dir:run,capability_mode:'implementation',state:'prepared',blockers:[],completion_allowed:false}};
const complete={ok:true,data:{...prepared.data,state:'candidate_pending_external_review',qa:{status:'no_static_errors'},review_evidence:'self_reported'}};

function fixture(after, runtime={status:0}) {
  let reads=0, launches=0;
  return {status:()=>reads++===0?prepared:after,launch:()=>{launches++;return runtime;},count:()=>launches};
}

test('no launch for wrong run or restricted mode',()=>{
  for(const before of [prepared,{...prepared,data:{...prepared.data,run_dir:'/other'}},{...prepared,data:{...prepared.data,capability_mode:'read-only'}}]){
    const expected=before===prepared?'/other':run;
    assert.equal(execute(expected,{status:()=>before,launch:()=>assert.fail('launch')}).outcome,'preflight_refused');
  }
});
test('runtime success without protocol completion is failure',()=>{
  const f=fixture(prepared);
  const result=execute(run,f);
  assert.equal(result.outcome,'protocol_incomplete');
  assert.equal(result.exit_code,1);
  assert.equal(f.count(),1);
});
test('interruption does not trigger continuation or success',()=>{
  const f=fixture(complete,{status:null,signal:'SIGINT'});
  const result=execute(run,f);
  assert.equal(result.outcome,'runtime_failed_or_interrupted');
  assert.equal(result.accepted,false);
  assert.equal(f.count(),1);
});
test('fresh protocol and runtime success accept candidate only',()=>{
  const result=execute(run,fixture(complete));
  assert.equal(result.outcome,'candidate_pending_external_review');
  assert.equal(result.exit_code,0);
  assert.equal(result.protocol.completion_allowed,false);
});
test('stale postflight and missing synthesis cannot pass',()=>{
  for(const after of [{...complete,ok:false},{...complete,data:{...complete.data,synthesis_required:true,synthesis_recorded:false}}]){
    assert.equal(execute(run,fixture(after)).accepted,false);
  }
});
