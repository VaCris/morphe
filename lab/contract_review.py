"""SC01 candidate: pre-write contract approval for a cooperative CORE v7 RUN.

No OS isolation, independent semantic judgment, agent approval, or repair authority.
Only the maintainer CLI may opt in and approve; the v6 installer is unchanged.
"""
import copy
import hashlib
import json
from pathlib import Path
from lab import realization, realization_browser

VERSION = 7
PENDING = 'synthesized_pending_contract_review'
SCHEMA = 'MORPHE-SC01-review-v1'
KEYS = ('version','project','mode','capability_mode','entry','files','protect','brief',
        'required_text','required_links','baseline','protected_baseline','candidates',
        'packet','synthesis_required')
require = realization.require


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def load_floor(path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 65536,
            'SC01: expected bounded regular task floor file')
    return realization.validate_contract(json.loads(path.read_bytes()))


def prepared_identity(state, run):
    require(state['version'] == VERSION and state['capability_mode'] == 'implementation' and state['synthesis_required'] is True,
            'SC01 requires v7 bound implementation with synthesis')
    return {'schema': SCHEMA, 'run': str(run), 'state': {k: state[k] for k in KEYS},
            'floor': state['contract_review']['floor']}


def initialize(state, run, floor):
    realization.validate_contract(floor)
    require(state['entry'] == 'index.html' and set(state['files']) == {'index.html','style.css','script.js'},
            'SC01 supports exactly three static deliverables')
    require(state['packet']['context']['query']['page_type'] == 'marketing-homepage',
            'SC01 supports static marketing homepages only; abstain on unsupported tasks')
    state['contract_review'] = {'floor':copy.deepcopy(floor),'prepared_digest':None,
                                'proposal':None,'approval':None}
    state['contract_review']['prepared_digest'] = digest(prepared_identity(state,run))


def floor_covers(floor, contract):
    realization.validate_contract(floor); realization.validate_contract(contract)
    require(contract['viewports'] == floor['viewports'], 'SC01: viewport coverage must match the task floor')
    require(contract['target'] == floor['target'], 'SC01: primary destination changed')
    require(set(floor['initial_cta_widths']) <= set(contract['initial_cta_widths']), 'SC01: required initial CTA coverage weakened')
    require(not floor['reduced_motion'] or contract['reduced_motion'], 'SC01: reduced motion weakened')
    minimum = floor['nav_min_height']
    require(minimum is None or contract['nav_min_height'] is not None and contract['nav_min_height'] >= minimum,
            'SC01: navigation height weakened')
    require(floor['composition'] is None or contract['composition'] == floor['composition'],
            'SC01: mandatory composition changed')


def manifest(state, run):
    review = state['contract_review']
    require(review['prepared_digest'] == digest(prepared_identity(state,run)), 'SC01: prepared identity changed')
    p = review['proposal']
    require(isinstance(p,dict) and set(p)=={'contract','selectors','plan'}, 'SC01: missing or malformed proposal')
    floor_covers(review['floor'],p['contract'])
    realization_browser.validate_selectors(p['contract'],p['selectors'])
    require(isinstance(state['synthesis'],dict), 'SC01: missing synthesis')
    return {'schema':SCHEMA,'run':str(run),'prepared_digest':review['prepared_digest'],
            'synthesis':state['synthesis'],'proposal':p}


def propose(state, run, synthesis, plan, contract, selectors):
    review = state['contract_review']
    require(state['state']=='prepared' and state['plan'] is None and state['synthesis'] is None and review['proposal'] is None and review['approval'] is None,
            'SC01: fresh prepared state required')
    require(review['prepared_digest']==digest(prepared_identity(state,run)), 'SC01: prepared identity changed')
    floor_covers(review['floor'],contract)
    realization_browser.validate_selectors(contract,selectors)
    state['synthesis']=copy.deepcopy(synthesis)
    review['proposal']=copy.deepcopy({'contract':contract,'selectors':selectors,'plan':plan})


def proposal_view(state,run):
    require(state['state']==PENDING and state['plan'] is None and state['contract_review']['approval'] is None,
            'SC01: no pending contract')
    m=manifest(state,run)
    return {'manifest':m,'approval_digest':digest(m),'task_floor':state['contract_review']['floor'],
            'completion_allowed':False,'write_authorized':False}


def approve(state,run,expected_digest,observed,validated_plan):
    p=proposal_view(state,run)
    require(observed=={'files':state['baseline'],'protected':state['protected_baseline']}, 'SC01: pre-write baseline changed')
    require(expected_digest==p['approval_digest'], 'SC01: approval digest mismatch')
    require(validated_plan==p['manifest']['proposal']['plan'], 'SC01: synthesis plan projection changed')
    state['contract_review']['approval']={'digest':expected_digest}
    state['plan']=copy.deepcopy(validated_plan)


def assert_approved(state,run):
    m=manifest(state,run)
    require(state['contract_review']['approval']=={'digest':digest(m)} and state['plan']==m['proposal']['plan'],
            'SC01: approved contract or plan changed')
    return m['proposal']
