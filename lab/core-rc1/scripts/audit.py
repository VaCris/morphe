#!/usr/bin/env python3
"""MORPHÉ candidate: source heuristics, not visual or accessibility certification."""
import argparse, hashlib, json, re, sys
from pathlib import Path
from difflib import SequenceMatcher
from itertools import combinations
from bs4 import BeautifulSoup, Tag

ROLES={'main','section','article','aside','nav','header','footer','h1','h2','h3','h4','button','a','input','select','textarea','form','dialog','details','summary','ul','ol','li','table','tr','td','th','figure','img','video','audio','canvas','svg','label'}
IGNORE={'script','style','template','noscript'}
ATOMIC={'svg','img','video','audio','canvas'}
INTERACTIVE={'button','a','input','select','textarea','summary'}
META=re.compile(r'\b(?:modo de prueba|durante esta sesión|prototipo interno|sitio de demostración)\b',re.I)

def signature(node):
    out=[]
    for el in node.children:
        if not isinstance(el,Tag) or el.name in IGNORE:continue
        name=el.name if el.name in ROLES else None
        role=el.get('role')
        if not name and role in {'button','link','tab','listbox','option','menu','menuitem','dialog','navigation','region','slider','checkbox','switch','combobox'}:name='role:'+role
        if name:out.append('+'+name)
        if el.name not in ATOMIC:out.extend(signature(el))
        if name:out.append('-'+name)
    return out

def inspect_html(source):
    soup=BeautifulSoup(source,'html.parser'); main=soup.find('main'); issues=[]; warnings=[]
    if len(soup.find_all('main'))!=1:issues.append('Expected one main landmark')
    if len(soup.find_all('h1'))!=1:issues.append('Expected one h1 (candidate policy)')
    if not soup.html or not soup.html.get('lang'):issues.append('Missing document language')
    ids=[e['id'] for e in soup.select('[id]')]
    if len(ids)!=len(set(ids)):issues.append('Duplicate IDs')
    for el in soup.select('[aria-controls], [aria-labelledby], [aria-describedby], label[for]'):
        for attr in ('aria-controls','aria-labelledby','aria-describedby','for'):
            for target in el.get(attr,'').split():
                if target not in ids:issues.append(f'Broken {attr}: {target}')
    for el in soup.select('button, a[href]'):
        if not (el.get_text(' ',strip=True) or el.get('aria-label') or el.get('aria-labelledby') or el.select_one('img[alt]:not([alt=""])')):warnings.append('Potentially unnamed control')
    for el in soup.select('input,select,textarea'):
        if el.name=='input' and el.get('type')=='hidden':continue
        if not (el.get('aria-label') or el.get('aria-labelledby') or el.find_parent('label') or (el.get('id') and soup.find('label',attrs={'for':el['id']}))):warnings.append('Potentially unlabeled field')
    if soup.select('select, input:not([type=hidden]), textarea'):warnings.append('Inspect styling and open state of native controls; semantics are not a defect')
    if main and META.search(main.get_text(' ',strip=True)):warnings.append('Review metanarrative copy; preserve required disclosures')
    sig=signature(main) if main else []
    return {'signature':sig,'sha256':hashlib.sha256(source.encode()).hexdigest(),'issues':sorted(set(issues)),'warnings':sorted(set(warnings))}

def compare(a,b):
    sa,sb=a['signature'],b['signature']
    if not sa or not sb:return {'status':'insufficient','similarity':None}
    score=SequenceMatcher(None,sa,sb,autojunk=False).ratio()
    return {'status':'exact-semantic-match' if sa==sb else 'review-near-match' if score>=.85 else 'different-signatures','similarity':round(score,4)}

def audit(root, entries):
    root=Path(root).resolve(); pages={}
    if len(entries)<2 or len(set(entries))!=len(entries):raise ValueError('Provide at least two unique entry paths')
    for name in entries:
        path=(root/name).resolve()
        if not path.is_relative_to(root) or not path.is_file():raise ValueError(f'Invalid entry {name}')
        pages[name]=inspect_html(path.read_text(encoding='utf-8'))
    pairs=[dict(a=a,b=b,**compare(pages[a],pages[b])) for a,b in combinations(pages,2)]
    return {'pages':pages,'pairs':pairs,'structural_gate':'review-required' if any(p['issues'] for p in pages.values()) or any(x['status']!='different-signatures' for x in pairs) else 'no-structural-alerts','approval':'not-evaluated'}

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('entries',nargs='+');p.add_argument('--output',type=Path);a=p.parse_args()
    try:r=audit(a.root,a.entries)
    except (ValueError,OSError) as e:p.error(str(e))
    s=json.dumps(r,ensure_ascii=False,indent=2)
    if a.output:a.output.write_text(s+'\n')
    else:print(s)
    return 2 if r['structural_gate']=='review-required' else 0
if __name__=='__main__':sys.exit(main())
