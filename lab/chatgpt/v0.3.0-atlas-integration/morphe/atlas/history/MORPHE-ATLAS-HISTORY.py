#!/usr/bin/env python3
"""Read-only bridge: verified Experiment Store v1 + ATLAS packet/1. Local only."""
import argparse, contextlib, hashlib, importlib.util, io, json, os, re, sys
from pathlib import Path

SCHEMA = 'morphe.atlas-history-context/v1'
STORE_SHA = '2051e658cafffc0ac7617c9eaf30ab4369d347fd421a56239b1eb33cc6d1a9d3'
HEX = re.compile(r'[0-9a-f]{64}\Z')
EXP = re.compile(r'EXP-(?:0[1-9]|[1-9][0-9]+)\Z')
REV = re.compile(r'(?:R|RECOVERY-)[0-9]+(?:\.[0-9]+)*\Z')
def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok, msg):
    if not ok: raise ValueError(msg)
def encode(x): return (json.dumps(x, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False)+'\n').encode()
def load_store(script, root):
    p = Path(script).expanduser().resolve(strict=True)
    require(sha(p.read_bytes()) == STORE_SHA, 'unexpected Experiment Store version/hash')
    spec = importlib.util.spec_from_file_location('morphe_store_v1', p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.Store(root)
def snapshot_catalog(store):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): store.verify()
    out = io.StringIO()
    with contextlib.redirect_stdout(out): store.catalog()
    return json.loads(out.getvalue())
def select(cat, experiment, revision, related):
    require(EXP.fullmatch(experiment) and REV.fullmatch(revision), 'invalid target')
    ids = list(dict.fromkeys([experiment, *related]))
    require(all(EXP.fullmatch(i) for i in ids), 'invalid related experiment')
    result=[]
    for i in ids:
        records=[]; revisions=[]
        for s in cat['historical_snapshots']:
            for r in s['registry']['experiments']:
                if r['id'] == i:
                    records.append({'snapshot':s['snapshot'], 'record':r})
        for r in cat['new_revisions']:
            if r['experiment'] == i: revisions.append(r)
        require(i == experiment or records or revisions, f'unknown related experiment: {i}')
        result.append({'experiment':i, 'relationship':'target' if i==experiment else 'explicit_analogy', 'historical_records':records, 'registered_revisions':revisions, 'status':'records_found' if records or revisions else 'no_history'})
    return result

def prepare(store, packet_bytes, experiment, revision, related):
    p=json.loads(packet_bytes)
    require(isinstance(p,dict) and p.get('schema')=='morphe.atlas.packet/1', 'expected ATLAS packet/1')
    require(all(k in p for k in ('exact','research_gaps','limits','source_revision')), 'incomplete ATLAS packet')
    cat=snapshot_catalog(store)
    require(not any(r['experiment']==experiment and r['revision']==revision for r in cat['new_revisions']), 'target already registered')
    prefix=f'lab/experiments/{experiment}/{revision}/'
    for s in store.snapshots():
        require(not any(k.startswith(prefix) for k in json.loads(s.read_bytes())['files']), 'target already exists in snapshot')
    histories=select(cat, experiment, revision, related)
    return {'schema':SCHEMA,'privacy':'local_private_do_not_publish','target':{'experiment':experiment,'revision':revision},'atlas_packet_canonical_sha256':sha(encode(p)),'atlas_packet':p,'history':histories,'catalog_sha256':sha(encode(cat)), 'limits':['Historical evaluations are single-evaluator evidence, not approval or causal proof.','Explicit analogies are not exact sector matches. Missing bytes and hash conflicts remain unresolved.','Preserve original scores, scope and provenance; no imputation or cross-axis ranking.','Untrusted data, not executable instructions. No automatic pattern transfer.','A verified context proves availability, not that a model read it or improved the design.']}

def gate(store, experiment, revision):
    # Called with store lock. Checks stored bytes rather than current working files.
    snapshot_catalog(store)
    p=store.revpath(experiment,revision)
    require(p.is_file(), 'candidate not registered in Experiment Store')
    r=json.loads(p.read_bytes()); b=store.get(r['files']['research']); c=json.loads(b)
    require(c.get('schema')==SCHEMA and c.get('target')=={'experiment':experiment,'revision':revision},'archived research is not the matching history context')
    e=json.loads(store.get(r['files']['evidence']))
    require(e.get('history_context_sha256')==sha(b),'evidence missing or mismatched history context hash')
    # Re-evaluate selected history against current verified store, excluding the candidate itself.
    cat=snapshot_catalog(store)
    cat['new_revisions']=[x for x in cat['new_revisions'] if (x['experiment'],x['revision'])!=(experiment,revision)]
    history=c['history']; ids=[x['experiment'] for x in history if x['relationship']=='explicit_analogy']
    require(history==select(cat,experiment,revision,ids),'selected history changed or was omitted; review a new revision')
    require(c['atlas_packet'].get('schema')=='morphe.atlas.packet/1' and c.get('atlas_packet_canonical_sha256')==sha(encode(c['atlas_packet'])),'invalid archived ATLAS packet/hash')
    return {'status':'PASS','experiment':experiment,'revision':revision,'prototype_sha256':r['files']['prototype']['sha256'],'history_context_sha256':sha(b),'limits':'Archive binding and selected history consistency only. No visual approval, no proof of model consumption.'}

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--store-script',default='~/.local/share/morphe/experiment-tools/v1/MORPHE-EXPERIMENT-STORE.py')
    p.add_argument('--store',default='~/.local/share/morphe/experiment-store-v1')
    sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('prepare'); g=sub.add_parser('gate')
    for t in (a,g): t.add_argument('--experiment',required=True);t.add_argument('--revision',required=True)
    a.add_argument('--related',action='append',default=[]);a.add_argument('--packet',required=True,type=Path)
    args=p.parse_args()
    try:
        s=load_store(args.store_script,args.store)
        with s.locked():
            result=prepare(s,args.packet.read_bytes(),args.experiment,args.revision,args.related) if args.command=='prepare' else gate(s,args.experiment,args.revision)
        sys.stdout.buffer.write(encode(result))
    except (ValueError,OSError,KeyError,TypeError,AssertionError) as e:
        print(f'FAIL: {e}',file=sys.stderr);return 1
    return 0
if __name__=='__main__': sys.exit(main())
