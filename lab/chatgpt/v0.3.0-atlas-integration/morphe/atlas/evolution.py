"""Bounded, explainable ATLAS intelligence. No network or promotion."""
import argparse
import json
import math
import re
import sys
import unicodedata
from itertools import combinations

CONCEPTS = {
    'booking': 'booking reserve reservation availability reservar reserva disponibilidad cita appointment',
    'recovery': 'error errors validation recovery retry invalid validacion recuperar reintentar errores',
    'calendar': 'calendar date dates time calendario fecha fechas horario',
    'editorial': 'editorial composition narrative storytelling composicion narrativa estudio studio',
    'imagery': 'image imagery photo photograph media crop imagen fotografia encuadre',
    'layering': 'overlay overlap layered background superposition superposicion fondo capas',
    'navigation': 'navigation menu route link navegacion ruta enlace',
    'identity': 'identity brand typography type identidad marca tipografia',
    'accessibility': 'accessibility keyboard focus contrast accessible accesibilidad teclado foco contraste',
    'responsive': 'responsive mobile narrow viewport movil adaptacion',
    'catalog': 'catalog portfolio gallery browse filter taxonomy catalogo galeria portafolio filtro',
    'operations': 'dashboard table monitoring operational monitor tabla operaciones panel',
    'motion': 'motion animation transition animation animacion movimiento transicion',
}
AXES = ('originality', 'identity', 'composition', 'ux', 'sector_fit', 'typography', 'text_economy', 'components')
GATES = ('T01','T02','T03','T04','T05','T06','T07','T08','T09')
STOP = set('the a an of to for and or in is on with from that this use be as at by it el la los las un una de del para por con en y o que se como'.split())


def tokens(value):
    value = unicodedata.normalize('NFKD', value.casefold())
    return set(re.findall(r'[a-z0-9]+', ''.join(c for c in value if not unicodedata.combining(c)))) - STOP


def related(query, patterns, notes, sector, page_type, intent, sections, limit=6):
    """Controlled bilingual concept expansion plus token overlap, not embeddings."""
    if not isinstance(query, str) or not 1 <= limit <= 20:
        raise ValueError('invalid query or limit')
    q = tokens(query)
    concepts = {k for k, words in CONCEPTS.items() if q & tokens(words)}
    if not q:
        return []
    out = []
    for r in [*patterns, *notes]:
        if 'source_context' in r:
            c = r['source_context']
            description = ' '.join([r['observation'], r['principle'], *r['contraindications'], *r['checks']])
            contexts = r['targets']
            urls = [r['source_url']]
        else:
            c = {k:r[k] for k in ('sector','page_type','section')}
            c['intent'] = None
            description = ' '.join([r['title'], r['purpose'], r['wide'], r['narrow'], *r['contraindications'], *r['checks']])
            contexts = [{**c, 'intent':i} for i in r['intents']]
            urls = sorted({v['source_url'] for v in r['evidence']})
        if not any(t['section'] in sections for t in contexts):
            continue
        t = tokens(description)
        shared = sorted(concepts & {k for k, words in CONCEPTS.items() if t & tokens(words)})
        overlap = sorted(q & t)
        if not shared and not overlap:
            continue
        exact = any((x['sector'],x['page_type'],x['intent']) == (sector,page_type,intent) and x['section'] in sections for x in contexts)
        out.append(dict(id=r['id'], status='related_lead', context_relation='scoped' if exact else 'outside_scope', source_context=c, target_contexts=contexts, urls=urls, matched_concepts=shared, matched_terms=overlap, relevance=3*len(shared)+len(overlap), limits=r['limits']))
    return sorted(out, key=lambda r:(-r['relevance'], r['context_relation']!='scoped',r['id']))[:limit]


def cautions(exact, section_notes, comparisons, feedback):
    """Recover contraindications with provenance; never global prohibitions."""
    rows=[]
    for section, group in exact['sections'].items():
        for r in group['patterns']:
            rows.append(dict(id=r['id'],section=section,kind='candidate_contraindications',avoid=r['contraindications'],checks=r['checks'],limits=r['limits']))
    for section, records in section_notes.items():
        for r in records:
            rows.append(dict(id=r['id'],section=section,kind='candidate_contraindications',avoid=r['contraindications'],checks=r['checks'],limits=r['limits']))
    for section, records in comparisons.items():
        for r in records:
            rows.append(dict(id=r['id'],section=section,kind='conditional_alternatives',avoid=[o['avoid_when'] for o in r['alternatives']],checks=r['checks'],limits=r['limits']))
    for r in feedback:
        if r['kind']=='antipattern' and r['status']!='rejected':
            rows.append(dict(id=r['id'],section=r['section'],kind='private_scoped_antipattern',avoid=[r['observation']],checks=[r['proposal']],limits=r['limits']))
    return rows


def research_plan(gaps, discovery, sections):
    """An in-session research queue, not a browser or an executed investigation."""
    tasks=[]
    for i,gap in enumerate(gaps,1):
        if gap['kind']=='section':
            group=discovery['sections'].get(gap['section'],{})
            question='Inspect at least two materially different section mechanisms when accessible.'
        elif gap['kind']=='viewport':
            group=discovery['whole_page']
            question='Find the original source and inspect missing viewport classes; do not infer responsiveness from a preview.'
        else:
            group=discovery['whole_page']
            question='Inspect first-party examples matching the actual sector, page type and task.'
        tasks.append(dict(id=f'RQ-{i:03d}',gap=gap,question=question,status='pending_research',sources=[{k:r[k] for k in ('id','url','name')} for r in group.get('sources',[])[:3]],evidence_required=['source_url','observed_on','evidence_kind','observation','limits'],context=discovery['query']))
    return dict(tasks=tasks, execution='agent_in_authorized_session', limits='No task has been visited or resolved by planning. Use original sources, preserve access restrictions and record blocked attempts.')


def conflicts(claims):
    """Flag explicit opposing claims at the identical structured scope only."""
    fields={'id','scope','decision','condition','stance','evidence'}
    context={'sector','page_type','intent','section'}
    def text(v): return isinstance(v,str) and bool(v.strip())
    if not isinstance(claims,list): raise ValueError('claims must be a list')
    seen=set()
    for c in claims:
        if not isinstance(c,dict) or set(c)!=fields or not all(text(c[k]) for k in ('id','decision','condition')) or c['stance'] not in ('recommend','avoid'):
            raise ValueError('invalid structured claim')
        if not isinstance(c['scope'],dict) or set(c['scope'])!=context or not all(text(v) for v in c['scope'].values()): raise ValueError('invalid claim scope')
        if not isinstance(c['evidence'],list) or not c['evidence'] or not all(text(v) for v in c['evidence']): raise ValueError('evidence required')
        if c['id'] in seen: raise ValueError('duplicate claim ID')
        seen.add(c['id'])
    return [dict(ids=sorted([a['id'],b['id']]),scope=a['scope'],decision=a['decision'],condition=a['condition'],status='needs_review') for a,b in combinations(sorted(claims,key=lambda c:c['id']),2) if a['scope']==b['scope'] and a['decision']==b['decision'] and a['condition']==b['condition'] and a['stance']!=b['stance']]


def transfer_review(control, treatment):
    """Descriptive matched first-delivery comparison, never a promotion decision."""
    fields={'condition','brief_sha256','artifact_sha256','environment','reviewer','first_delivery','ratings','gates','retrieved','applied'}
    for row, condition in ((control,'control'),(treatment,'treatment')):
        if not isinstance(row,dict) or set(row)!=fields or row['condition']!=condition or row['first_delivery'] is not True: raise ValueError('invalid first-delivery record')
        if not all(isinstance(row[k],str) and re.fullmatch(r'[0-9a-f]{64}',row[k]) for k in ('brief_sha256','artifact_sha256')): raise ValueError('artifact and brief SHA-256 required')
        if not all(isinstance(row[k],str) and row[k].strip() for k in ('environment','reviewer')): raise ValueError('environment and reviewer required')
        if not isinstance(row['ratings'],dict) or set(row['ratings'])-set(AXES): raise ValueError('invalid criteria')
        if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=10 for v in row['ratings'].values()): raise ValueError('invalid rating')
        if not isinstance(row['gates'],dict) or set(row['gates'])!=set(GATES) or any(v not in ('pass','fail','not_tested','not_applicable') for v in row['gates'].values()): raise ValueError('all nine gate statuses required')
        for k in ('retrieved','applied'):
            if not isinstance(row[k],list) or not all(isinstance(v,str) and v.strip() for v in row[k]) or len(set(row[k]))!=len(row[k]): raise ValueError('invalid retrieval IDs')
        if not set(row['applied'])<=set(row['retrieved']): raise ValueError('applied ID must be retrieved')
    if any(control[k]!=treatment[k] for k in ('brief_sha256','environment','reviewer')): raise ValueError('unmatched comparison')
    if control['artifact_sha256']==treatment['artifact_sha256']: raise ValueError('distinct artifacts required')
    if control['retrieved'] or control['applied']: raise ValueError('control contaminated by ATLAS')
    complete=all(set(r['ratings'])==set(AXES) for r in (control,treatment))
    delta={k:treatment['ratings'][k]-control['ratings'][k] for k in AXES if k in control['ratings'] and k in treatment['ratings']}
    if 'fail' in treatment['gates'].values(): status='blocked_gate_failure'
    elif not complete: status='pending_human_ratings'
    elif 'not_tested' in treatment['gates'].values(): status='pending_gate_evidence'
    elif not treatment['applied']: status='no_transfer_demonstrated'
    else: status='descriptive_pair_only'
    return dict(status=status,delta=delta,control_mean=sum(control['ratings'].values())/8 if complete else None,treatment_mean=sum(treatment['ratings'].values())/8 if complete else None,promotion_allowed=False,limits='Self-reported run records; one matched pair is not a causal result or release approval.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('conflicts','transfer-review'))
    args=parser.parse_args()
    try:
        data=json.load(sys.stdin)
        if args.command=='conflicts': result=conflicts(data)
        else:
            if not isinstance(data,dict) or set(data)!={'control','treatment'}: raise ValueError('control and treatment required')
            result=transfer_review(data['control'],data['treatment'])
    except (ValueError,TypeError,KeyError) as exc: parser.error(str(exc))
    print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=='__main__': main()
