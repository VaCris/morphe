import { readFileSync, statSync } from 'node:fs';
import { inspectEvents } from './morphe-session.mjs';
try {
  const [path, session, ...extra]=process.argv.slice(2);
  if(!path||extra.length||!statSync(path).isFile()||statSync(path).size>8*1024*1024)throw new Error('Usage: inspect <events.jsonl> [expected-session]; max 8 MiB');
  console.log(JSON.stringify(inspectEvents(readFileSync(path,'utf8'),session??null),null,2));
}catch(e){console.error('Inspection refused: '+e.message);process.exitCode=1;}
