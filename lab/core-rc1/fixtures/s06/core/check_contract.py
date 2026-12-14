"""Structural contract check; cannot score aesthetic originality."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
required={'id','entry','unit','access','work','closure','hero','motion','fallback'}

def validate(data):
    d=data.get('directions',[]); errors=[]
    if len(d)<2: errors.append('At least two directions needed for comparison')
    seen=set(); ids=set()
    for x in d:
        if not required<=x.keys() or any(not isinstance(x.get(k),str) or not x[k].strip() for k in required):
            errors.append('Missing declaration');continue
        if x['id'] in ids: errors.append('Duplicate direction ID')
        ids.add(x['id'])
        sig=tuple(x[k] for k in ('unit','access','work','closure','hero'))
        if sig in seen: errors.append('Same declared architecture: classify as variant')
        seen.add(sig)
        if Path(x['entry']).name!=x['entry'] or not (root.parent/x['entry']).is_file():errors.append('Missing entry')
    return errors
if __name__=='__main__':
    data=json.loads((root/'composition-contract.json').read_text());errors=validate(data)
    if errors: print(errors);sys.exit(1)
    import copy
    mutant=copy.deepcopy(data);mutant['directions'][1]=dict(mutant['directions'][0],id='MUTANT')
    assert validate(mutant), 'Identical architecture should be rejected'
    mutant=copy.deepcopy(data);del mutant['directions'][0]['fallback'];assert validate(mutant)
    print('3/3 contract checks passed: baseline, identical architecture rejected, missing fallback rejected')
