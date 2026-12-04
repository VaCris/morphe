import { test } from 'node:test';
import assert from 'node:assert/strict';
import { guard } from '../adapters/kilo/morphe-gate.mjs';

test('write and edit pass exact path to authorizer', async () => {
  const calls = [];
  for (const tool of ['write', 'edit']) {
    await guard({tool}, {args: {filePath: 'index.html'}}, path => calls.push(path));
  }
  assert.deepEqual(calls, ['index.html', 'index.html']);
});
test('authorization failure is propagated to runtime', async () => {
  await assert.rejects(guard({tool: 'write'}, {args: {filePath: 'index.html'}}, () => { throw Error('PLAN required'); }), /PLAN required/);
});
test('missing paths and unsupported mutation tools are refused', async () => {
  await assert.rejects(guard({tool: 'edit'}, {args: {}}, () => assert.fail()), /filePath/);
  for (const tool of ['apply_patch', 'task']) {
    await assert.rejects(guard({tool}, {args: {}}, () => assert.fail()), /not supported/);
  }
});
test('reads and shell are not intercepted by the pilot', async () => {
  for (const tool of ['read', 'glob', 'bash']) {
    await guard({tool}, {args: {}}, () => assert.fail());
  }
});
