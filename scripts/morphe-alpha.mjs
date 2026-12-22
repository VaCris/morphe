#!/usr/bin/env node
import { constants, copyFileSync, lstatSync, mkdirSync, realpathSync, rmSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const usage = 'Usage: morphe-alpha install --project <existing-directory>';
const files = [
  ['experimental/morphe-alpha/SKILL.md', 'SKILL.md'],
  ['core/workflow.py', 'core/workflow.py'],
  ['core/binding.py', 'core/binding.py'],
  ['core/policy.py', 'core/policy.py'],
  ['core/source_contract.py', 'core/source_contract.py'],
  ['core/synthesis.py', 'core/synthesis.py'],
  ['adapters/kilo/morphe-gate.mjs', 'adapters/kilo/morphe-gate.mjs'],
  ['adapters/kilo/morphe-native.mjs', 'adapters/kilo/morphe-native.mjs'],
  ['adapters/kilo/morphe-execution.mjs', 'adapters/kilo/morphe-execution.mjs'],
  ...['references/DESIGN-CONTRACT.md', 'references/RC1-COMPOSITION.md', 'references/RC1-INTERACTION.md', 'references/RC1-VALIDATION.md', 'references/DESIGN-SYSTEM.md', 'references/CORE.md', 'references/VISUAL-QA.md', 'scripts/qa.py', 'scripts/critic.py', 'scripts/source_evidence.py', 'scripts/execution_evidence.py']
    .map(name => [`experimental/morphe-alpha/${name}`, name]),
  ...['context.py', 'query.py', 'references.jsonl', 'visual-observations.jsonl',
    'ART-DIRECTION.md', 'SOURCES.md', 'sources.jsonl', 'source_router.py', 'VISUAL-TAXONOMY.md', 'patterns.py', 'patterns.jsonl'].map(name => [`atlas/${name}`, `atlas/${name}`]),
];

function ensureDirectory(path) {
  try {
    mkdirSync(path);
  } catch (error) {
    if (error.code !== 'EEXIST') throw error;
  }
  const info = lstatSync(path);
  if (!info.isDirectory() || info.isSymbolicLink()) {
    throw new Error(`Not a regular directory: ${path}`);
  }
}

function install(project) {
  const directory = realpathSync(project);
  if (!lstatSync(directory).isDirectory()) throw new Error('Project must be an existing directory');
  for (const [source] of files) {
    if (!lstatSync(join(root, source)).isFile()) throw new Error(`Invalid package resource: ${source}`);
  }
  const agents = join(directory, '.agents');
  const skills = join(agents, 'skills');
  ensureDirectory(agents);
  ensureDirectory(skills);
  const target = join(skills, 'morphe-alpha');
  // Exclusive creation: never replace an existing skill, even if it is a symlink.
  mkdirSync(target);
  try {
    for (const name of ['atlas', 'references', 'scripts', 'core', 'adapters', 'adapters/kilo']) mkdirSync(join(target, name));
    for (const [source, destination] of files) {
      copyFileSync(join(root, source), join(target, destination), constants.COPYFILE_EXCL);
    }
  } catch (error) {
    rmSync(target, { recursive: true, force: true });
    throw error;
  }
  console.log(`Installed experimental skill at ${target}`);
}

const args = process.argv.slice(2);
try {
  if (args.length === 1 && ['--help', '-h'].includes(args[0])) {
    console.log(usage);
  } else if (args.length === 3 && args[0] === 'install' && args[1] === '--project' && args[2].trim()) {
    install(args[2]);
  } else {
    throw new Error(usage);
  }
} catch (error) {
  console.error(`MORPHÉ alpha: ${error.message}`);
  process.exitCode = 1;
}
