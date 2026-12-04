import { execFileSync } from 'node:child_process';
import { join } from 'node:path';

// Pilot only. The runtime must propagate the rejected hook to the tool caller.
export async function guard(input, output, authorize) {
  if (['apply_patch', 'task'].includes(input.tool)) {
    throw Error('MORPHE_GATE_BLOCKED: tool not supported by this pilot; use declared-file write/edit');
  }
  if (!['write', 'edit'].includes(input.tool)) return;
  const path = output.args?.filePath;
  if (typeof path !== 'string' || !path.trim()) {
    throw Error('MORPHE_GATE_BLOCKED: missing filePath');
  }
  await authorize(path);
}

const server = async ({ directory }) => {
  if (process.env.MORPHE_KILO_GATE !== '1') return {};
  const core = join(directory, '.agents/skills/morphe-alpha/core/workflow.py');
  return {
    'tool.execute.before': async (input, output) => guard(input, output, path => {
      try {
        execFileSync('python3', [core, 'authorize-write', '--path', path], {
          cwd: directory, encoding: 'utf8', timeout: 10000, stdio: ['ignore', 'pipe', 'pipe'],
        });
      } catch (error) {
        throw Error(String(error.stderr || error.message).trim());
      }
    }),
  };
};

export default { id: 'morphe-core-gate', server };
