import { spawnSync } from 'node:child_process';
import { isAbsolute, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { runCore, verifyProtocol } from './morphe-native.mjs';

// Local foreground launcher. No automatic continuation, review, or state mutation.
// Injected callbacks allow deterministic tests without invoking Kilo.
export function execute(expectedRun, { status, launch }) {
  const before = status();
  const data = before.data;
  if (!isAbsolute(expectedRun) || !before.ok || data?.bound !== true ||
      data.run_dir !== expectedRun || data.capability_mode !== 'implementation' ||
      data.state !== 'prepared' || !Array.isArray(data.blockers) || data.blockers.length) {
    return { outcome: 'preflight_refused', accepted: false, runtime: null, protocol: verifyProtocol(before, expectedRun), exit_code: 1 };
  }
  let runtime;
  try {
    const result = launch();
    runtime = { status: result.status ?? null, signal: result.signal ?? null, error: result.error ? String(result.error) : null };
  } catch (error) {
    runtime = { status: null, signal: null, error: String(error) };
  }
  const protocol = verifyProtocol(status(), expectedRun);
  const runtimeOk = runtime.status === 0 && runtime.signal === null && runtime.error === null;
  const accepted = runtimeOk && protocol.protocol_complete;
  return {outcome: accepted ? 'candidate_pending_external_review' : !runtimeOk ? 'runtime_failed_or_interrupted' : 'protocol_incomplete',
          accepted, runtime, protocol, exit_code: accepted ? 0 : 1};
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const [command, expectedRun, ...extra] = process.argv.slice(2);
  if (command !== 'run' || !expectedRun || !isAbsolute(expectedRun) || extra.length) {
    console.error('Usage (from fresh bound project): node morphe-execution.mjs run /absolute/authorized/run');
    process.exitCode = 2;
  } else {
    const directory = process.cwd();
    const result = execute(expectedRun, {
      status: () => runCore(directory, 'status'),
      launch: () => spawnSync('kilo', [], {cwd: directory, stdio: 'inherit', env: {...process.env, MORPHE_KILO_GATE: '1'}}),
    });
    console.log(JSON.stringify(result, null, 2));
    process.exitCode = result.exit_code;
  }
}
