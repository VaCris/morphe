"""Chromatic evidence: declared roles, WCAG solid-pair contrast and sampled raster distribution."""
import argparse
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

def rgb(s):
    if not isinstance(s,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',s):
        raise ValueError('expected opaque #RRGGBB')
    return tuple(int(s[i:i+2],16) for i in (1,3,5))

def luminance(c):
    def linear(x):
        x=x/255
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return sum(w*linear(v) for w,v in zip((.2126,.7152,.0722),c))

def contrast(a,b):
    x,y=sorted((luminance(rgb(a)),luminance(rgb(b))))
    return (y+.05)/(x+.05)

def evaluate_roles(palette,pairs):
    if not isinstance(palette,dict) or not palette:
        raise ValueError('palette required')
    for name,s in palette.items(): rgb(s)
    result=[]
    for p in pairs:
        if p['foreground'] not in palette or p['background'] not in palette:
            raise ValueError('unknown palette role')
        if p['kind'] not in ('text','large_text','non_text','unresolved'):
            raise ValueError('unknown contrast category')
        if p['kind']=='unresolved':
            result.append({**p,'ratio':None,'threshold':None,'status':'manual_review'})
            continue
        threshold=4.5 if p['kind']=='text' else 3
        ratio=contrast(palette[p['foreground']],palette[p['background']])
        result.append({**p,'ratio':round(ratio,5),'threshold':threshold,'status':'meets_pair_threshold' if ratio>=threshold else 'below_pair_threshold'})
    return result

def distribution(path,palette,exclude_top=0,step=4,radius=24):
    from PIL import Image
    if type(step) is not int or step<1 or not 0<=radius<=441:
        raise ValueError('invalid sampling parameters')
    colors={k:rgb(v) for k,v in palette.items()}
    with Image.open(path) as image:
        if image.mode not in ('RGB','RGBA'):
            image=image.convert('RGBA')
        if image.mode=='RGBA' and image.getchannel('A').getextrema()!=(255,255):
            raise ValueError('capture has transparency; composite against declared surface first')
        image=image.convert('RGB')
        w,h=image.size
        if not 0<=exclude_top<h: raise ValueError('invalid crop')
        pixels=image.load();counts=Counter();bands=[Counter() for _ in range(5)];n=0;uniform=0;rows=0
        for y in range(exclude_top,h,step):
            row=Counter(); band=min(4,(y-exclude_top)*5//(h-exclude_top))
            for x in range(0,w,step):
                v=pixels[x,y]; row[tuple(c//8 for c in v)]+=1
                distances=[(sum((a-b)**2 for a,b in zip(v,c)),k) for k,c in colors.items()]
                distance,key=min(distances) if distances else (math.inf,'other')
                key=key if distance<=radius**2 else 'other'
                counts[key]+=1;bands[band][key]+=1;n+=1
            uniform+=max(row.values())/sum(row.values())>=.7;rows+=1
        def shares(counter):
            total=sum(counter.values())
            return {k:round(counter[k]/total,5) if total else None for k in [*colors,'other']}
        return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'size':[w,h],'excluded_top':exclude_top,'sample_step':step,'radius_rgb':radius,'samples':n,'shares':shares(counts),'vertical_bands':[shares(b) for b in bands],'uniform_row_share':round(uniform/rows,5),'limits':'Sampled visible pixels, not semantic CSS roles. RGB nearest-token assignment, not perceptual distance or aesthetic score.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('palette',type=Path);p.add_argument('--capture',type=Path);p.add_argument('--exclude-top',type=int,default=0);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();d=json.loads(a.palette.read_text())
    out={'schema':'morphe.chromatic-lab/1','role_pairs':evaluate_roles(d['palette'],d['pairs']),'limits':'Pair thresholds do not establish page conformance. Reviewer must verify actual text size/weight, effective backgrounds, exceptions and interactive states. Images/gradients/opacity require contextual review.'}
    if a.capture: out['raster']=distribution(a.capture,d['palette'],a.exclude_top)
    a.output.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__': main()
