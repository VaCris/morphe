#!/usr/bin/env python3
"""MORPHE local append-only experiment store. Python >=3.11, Linux, stdlib only."""
import argparse, contextlib, fcntl, hashlib, json, os, re, stat, tempfile, sys
from pathlib import Path, PurePosixPath

SCHEMA='morphe.experiment-store/v1'
HEX=re.compile(r'[0-9a-f]{64}\Z')
EXP=re.compile(r'EXP-(?:0[1-9]|[1-9][0-9]+)\Z')
REV=re.compile(r'(?:R|RECOVERY-)[0-9]+(?:\.[0-9]+)*\Z')

def canonical(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def read_json(p): return json.loads(p.read_bytes())
def digest(p):
    if p.is_symlink() or not p.is_file(): raise ValueError(f'not a regular file: {p}')
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def regular(p):
    if p.is_symlink() or not p.is_file(): raise ValueError(f'not a regular file: {p}')
    return p.read_bytes()
def safe_rel(s):
    p=PurePosixPath(s)
    if not p.parts or p.is_absolute() or '..' in p.parts or p.as_posix()!=s: raise ValueError(f'invalid path: {s}')
    return p

def publish(p,b):
    """Atomic no-clobber publication; exact repeats are idempotent."""
    p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    if p.exists() or p.is_symlink():
        if regular(p)!=b: raise ValueError(f'immutable conflict: {p}')
        return False
    fd,tmp=tempfile.mkstemp(prefix='.pending-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(b);f.flush();os.fsync(f.fileno())
        os.chmod(tmp,0o400)
        os.link(tmp,p)
        d=os.open(p.parent,os.O_DIRECTORY)
        try: os.fsync(d)
        finally: os.close(d)
    finally: os.unlink(tmp)
    return True

class Store:
    def __init__(self,root): self.root=Path(root).expanduser().absolute()
    @contextlib.contextmanager
    def locked(self):
        if self.root.is_symlink(): raise ValueError('symlink store root')
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        if stat.S_IMODE(self.root.stat().st_mode)&0o077: raise ValueError('store root must be private (chmod 700)')
        with (self.root/'.lock').open('a+b') as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            yield
    def objpath(self,h):
        if not isinstance(h,str) or not HEX.fullmatch(h): raise ValueError('invalid SHA-256')
        return self.root/'objects'/h[:2]/h
    def put(self,b):
        h=sha(b);publish(self.objpath(h),b);return {'sha256':h,'bytes':len(b)}
    def get(self,o):
        b=regular(self.objpath(o['sha256']))
        if len(b)!=o['bytes'] or sha(b)!=o['sha256']: raise ValueError(f'object mismatch: {o["sha256"]}')
        return b
    def ref(self,p,b=None):
        if b is None: b=regular(p)
        return {'name':p.name,**self.put(b)}
    def revpath(self,e,r):
        if not EXP.fullmatch(e) or not REV.fullmatch(r): raise ValueError('invalid experiment/revision')
        return self.root/'revisions'/e/r/'record.json'
    def bootstrap(self,archive):
        a=Path(archive).resolve(); mb=regular(a/'manifest.json');m=json.loads(mb)
        if m['schema']!='morphe.archive-manifest/v1': raise ValueError('unsupported manifest')
        entries={}
        for x in m['files']:
            rel=safe_rel(x['path']);p=a.joinpath(*rel.parts)
            if x['path'] in entries or any(q.is_symlink() for q in [p,*p.parents] if q==a or a in q.parents): raise ValueError(f'duplicate or symlink: {rel}')
            b=regular(p)
            if len(b)!=x['bytes'] or sha(b)!=x['sha256']: raise ValueError(f'archive mismatch: {rel}')
            entries[x['path']]=self.put(b)
        actual={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file() or p.is_symlink()}-{'manifest.json'}
        if actual!=set(entries): raise ValueError('archive has missing or unexpected paths')
        reg='lab/experiments/registry.json';registry=json.loads(self.get(entries[reg]))
        if registry.get('schema')!='morphe.experiment-registry/v1': raise ValueError('unsupported registry')
        key=sha(mb);record={'schema':SCHEMA,'kind':'archive','manifest':self.put(mb),'files':entries,'registry_path':reg}
        publish(self.root/'snapshots'/f'{key}.json',canonical(record))
        print(f'PASS: archive {key}; {len(entries)} files; {len(registry["experiments"])} experiments indexed')
    def register(self,args):
        path=self.revpath(args.experiment,args.revision)
        prefix=f'lab/experiments/{args.experiment}/{args.revision}/'
        for snapshot in self.snapshots():
            if any(k.startswith(prefix) for k in read_json(snapshot)['files']):
                raise ValueError('revision already exists in historical snapshot; choose a new revision identifier')
        p=Path(args.prototype);pb=regular(p);h=sha(pb)
        if p.suffix.lower() not in ('.html','.htm') or not pb: raise ValueError('prototype must be nonempty HTML')
        ev=Path(args.evidence);eb=regular(ev);e=json.loads(eb)
        if e.get('artifact_sha256')!=h: raise ValueError('evidence artifact_sha256 must match prototype bytes')
        if e.get('experiment')!=args.experiment or e.get('revision')!=args.revision: raise ValueError('evidence experiment/revision mismatch')
        refs={'prototype':self.ref(p,pb),'evidence':self.ref(ev,eb)}
        for role in ('research','desktop','mobile'):
            f=Path(getattr(args,role));b=regular(f)
            if not b: raise ValueError(f'empty {role}')
            if role in ('desktop','mobile') and not (b.startswith(b'\x89PNG\r\n\x1a\n') or b.startswith(b'\xff\xd8\xff') or (b.startswith(b'RIFF') and b[8:12]==b'WEBP')): raise ValueError(f'{role} must be PNG/JPEG/WebP')
            refs[role]=self.ref(f,b)
        extras=[self.ref(Path(x)) for x in args.extra]
        record={'schema':SCHEMA,'kind':'revision','experiment':args.experiment,'revision':args.revision,'files':refs,'extras':extras,'approval':'not_inferred'}
        new=publish(path,canonical(record));print(f'PASS: {args.experiment} {args.revision}; {h}; '+('registered' if new else 'already registered'))
    def evaluate(self,args):
        p=self.revpath(args.experiment,args.revision);r=read_json(p)
        b=regular(Path(args.file));e=json.loads(b)
        if e.get('artifact_sha256')!=r['files']['prototype']['sha256'] or e.get('experiment')!=args.experiment or e.get('revision')!=args.revision: raise ValueError('evaluation identity/hash mismatch')
        ratings=e.get('ratings')
        if not isinstance(ratings,dict) or not ratings or any(type(v) not in (int,float) or not 0<=v<=10 for v in ratings.values()): raise ValueError('ratings must be numeric 0–10')
        # No inferred complete score or approval. Preserve supplied ratings exactly.
        ref=self.put(b);rec={'schema':SCHEMA,'kind':'evaluation','experiment':args.experiment,'revision':args.revision,'prototype_sha256':r['files']['prototype']['sha256'],'evaluation':ref}
        publish(p.parent/'evaluations'/f'{ref["sha256"]}.json',canonical(rec));print(f'PASS: evaluation {ref["sha256"]}')
    def snapshots(self): return sorted((self.root/'snapshots').glob('*.json'))
    def revisions(self): return sorted((self.root/'revisions').glob('*/*/record.json'))
    def verify(self):
        objects=list((self.root/'objects').glob('*/*')); refs=set();snapshots=0;revisions=0;evals=0
        if not self.snapshots() and not self.revisions(): raise ValueError('store has no committed snapshot or revision')
        def check(o):
            refs.add(o['sha256']);return self.get(o)
        for p in self.snapshots():
            s=read_json(p);m=json.loads(check(s['manifest']))
            if p.stem!=s['manifest']['sha256']: raise ValueError('snapshot identity mismatch')
            expected={x['path']:{'sha256':x['sha256'],'bytes':x['bytes']} for x in m['files']}
            if expected!=s['files']: raise ValueError(f'snapshot manifest mismatch: {p}')
            for o in s['files'].values(): check(o)
            snapshots+=1
        for p in self.revisions():
            r=read_json(p)
            if p!=self.revpath(r['experiment'],r['revision']): raise ValueError(f'revision path mismatch: {p}')
            for o in [*r['files'].values(),*r['extras']]: check(o)
            e=json.loads(check(r['files']['evidence']));h=r['files']['prototype']['sha256']
            if (e.get('artifact_sha256'),e.get('experiment'),e.get('revision'))!=(h,r['experiment'],r['revision']): raise ValueError('evidence mismatch')
            for q in sorted((p.parent/'evaluations').glob('*.json')):
                x=read_json(q);j=json.loads(check(x['evaluation']))
                if q.stem!=x['evaluation']['sha256'] or (x['prototype_sha256'],x['experiment'],x['revision'])!=(h,r['experiment'],r['revision']) or (j.get('artifact_sha256'),j.get('experiment'),j.get('revision'))!=(h,r['experiment'],r['revision']): raise ValueError('evaluation mismatch')
                evals+=1
            revisions+=1
        for p in objects:
            if p!=self.objpath(p.name) or digest(p)!=p.name: raise ValueError(f'corrupt object: {p}')
        print(f'PASS: {len(objects)} objects; {snapshots} snapshots; {revisions} new revisions; {evals} new evaluations; {len(objects)-len(refs)} unreferenced objects')
    def catalog(self):
        histories=[]
        for p in self.snapshots():
            s=read_json(p);reg=json.loads(self.get(s['files'][s['registry_path']]));histories.append({'snapshot':p.stem,'registry':reg})
        new=[]
        for p in self.revisions():
            r=read_json(p);r['evaluations']=[]
            for q in sorted((p.parent/'evaluations').glob('*.json')):
                rec=read_json(q);rec['payload']=json.loads(self.get(rec['evaluation']));r['evaluations'].append(rec)
            new.append(r)
        print(json.dumps({'schema':SCHEMA,'historical_snapshots':histories,'new_revisions':new},ensure_ascii=False,indent=2))

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--store',default='~/.local/share/morphe/experiment-store-v1');s=p.add_subparsers(dest='command',required=True)
    b=s.add_parser('bootstrap');b.add_argument('--archive',required=True)
    s.add_parser('verify');s.add_parser('catalog')
    r=s.add_parser('register');e=s.add_parser('evaluate')
    for q in (r,e): q.add_argument('--experiment',required=True);q.add_argument('--revision',required=True)
    for x in ('prototype','evidence','research','desktop','mobile'): r.add_argument('--'+x,required=True)
    r.add_argument('--extra',action='append',default=[]);e.add_argument('--file',required=True)
    args=p.parse_args();store=Store(args.store)
    try:
        with store.locked():
            if args.command=='bootstrap': store.bootstrap(args.archive)
            elif args.command=='register': store.register(args)
            elif args.command=='evaluate': store.evaluate(args)
            elif args.command=='verify': store.verify()
            elif args.command=='catalog': store.catalog()
    except (ValueError,OSError,KeyError,TypeError,AssertionError) as exc: print(f'FAIL: {exc}',file=sys.stderr);return 1
    return 0
if __name__=='__main__': sys.exit(main())
