"""Explicit private-ledger correction and deletion; no publication or backup removal."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
from learning import load, private_path, validate


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()


def inspect(path, project_key):
    return [{'id':r['id'],'sha256':digest(r)} for r in load(path,project_key)]


def change(path, project_key, identifier, expected, replacement=None):
    path=private_path(path)
    if replacement is not None:
        validate(replacement,project_key)
        if replacement['id']!=identifier: raise ValueError('correction must preserve the ID')
    lock=path.with_name(path.name+'.lock')
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    temp=None
    try:
        rows=load(path,project_key)
        old=next((r for r in rows if r['id']==identifier),None)
        if old is None or digest(old)!=expected: raise ValueError('record missing or digest changed')
        new=[]
        for r in rows:
            if r['id']!=identifier: new.append(r)
            elif replacement is not None: new.append(replacement)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,prefix='.atlas-',delete=False) as handle:
            temp=Path(handle.name)
            os.chmod(temp,0o600)
            for r in new: handle.write(json.dumps(r,ensure_ascii=False)+'\n')
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp,path)
        temp=None
        return dict(status='corrected' if replacement is not None else 'removed_from_active_ledger',id=identifier,count=len(new),promotion='none',limits='Active ledger only; backups, exports and other sources are not modified.')
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('inspect','correct','forget'))
    parser.add_argument('--ledger',required=True,type=Path)
    parser.add_argument('--project-key',required=True)
    parser.add_argument('--id')
    parser.add_argument('--expected-sha256')
    args=parser.parse_args()
    try:
        if args.command=='inspect':
            if args.id or args.expected_sha256: raise ValueError('inspect does not accept mutation arguments')
            result=inspect(args.ledger,args.project_key)
        else:
            if not args.id or not args.expected_sha256: raise ValueError('explicit ID and expected digest required')
            replacement=json.load(sys.stdin) if args.command=='correct' else None
            if args.command=='correct' and not isinstance(replacement,dict): raise ValueError('correction requires a JSON object')
            result=change(args.ledger,args.project_key,args.id,args.expected_sha256,replacement)
    except (OSError,ValueError) as exc: parser.error(str(exc))
    print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=='__main__': main()
