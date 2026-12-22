"""Explicit, cooperative workflow for static web implementation experiments."""
import argparse
import binding
import policy
import source_contract
import synthesis
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT if (ROOT / 'SKILL.md').is_file() else ROOT / 'experimental/morphe-alpha'
ATLAS = ROOT / 'atlas'
INSTALLED_PROJECT = ROOT.parents[2] if (ROOT.parent.name == 'skills' and ROOT.parent.parent.name == '.agents') else None
SECTIONS = ('hero', 'navigation', 'editorial', 'menu', 'gallery', 'forms', 'footer', 'typography', 'motion', 'catalog', 'dashboard', 'table')
PLAN = ('direction', 'layout', 'media', 'typography', 'components', 'responsive', 'content')
REVIEW = ('composition', 'content', 'assets', 'interaction')
GUIDES = ('DESIGN-CONTRACT.md', 'DESIGN-SYSTEM.md', 'VISUAL-QA.md')
VERSION = 6
CONTRACT_VERSION = 7
CONTEXTUAL_VERSION = 8


def contract_module():
    # SC01 is deliberately checkout-only. The installed v6 skill cannot open v7.
    require(INSTALLED_PROJECT is None, 'SC01 is maintainer checkout only')
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from lab import contract_review
    return contract_review


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def relative(root, name):
    path = Path(name)
    require(not path.is_absolute() and path.parts and all(p not in ('.', '..') and not p.startswith('.') for p in path.parts),
            'Expected a visible project-relative path')
    current = root
    for part in path.parts:
        current = current / part
        require(not current.is_symlink(), 'Symlink in declared path: ' + name)
    return current


def digest(path):
    with path.open('rb') as handle:
        h = hashlib.sha256()
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            h.update(block)
        return h.hexdigest()


def snapshot(root, names, tree=False):
    result = {}
    for name in names:
        path = relative(root, name)
        entries = [path]
        if tree and path.is_dir():
            entries += sorted(path.rglob('*'))
        for entry in entries:
            key = entry.relative_to(root).as_posix()
            require(not entry.is_symlink(), 'Symlink in declared path: ' + key)
            if not entry.exists():
                result[key] = None
            elif tree and entry.is_dir():
                result[key] = 'directory'
            else:
                require(entry.is_file(), 'Expected a regular file: ' + key)
                result[key] = digest(entry)
    return result


def invoke(script, *args, codes=(0,)):
    result = subprocess.run([sys.executable, '-B', str(script), *args],
                            capture_output=True, text=True, timeout=30)
    require(result.returncode in codes, 'Bundled command failed: ' + script.name)
    data = json.loads(result.stdout)
    require(isinstance(data, dict), 'Invalid bundled command output')
    return data, result.returncode


def save(directory, state):
    fd, name = tempfile.mkstemp(prefix='.state-', dir=directory)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            json.dump(state, handle, indent=2, ensure_ascii=True)
            handle.write('\n')
        os.replace(name, directory / 'state.json')
    finally:
        if os.path.exists(name):
            os.unlink(name)


def transition(state, stage):
    state['state'] = stage
    state['history'].append({'state': stage, 'at': datetime.now(timezone.utc).isoformat()})


def prepare(args, directory):
    root = args.project.resolve()
    require(root.is_dir(), 'Project must exist')
    require(not directory.is_relative_to(root) and not root.is_relative_to(directory), 'Run directory must be outside project')
    require(not directory.is_relative_to(ROOT), 'Run directory must be outside tool checkout')
    require(all(text(x) for x in (args.sector, args.page_type, args.intent, args.brief)), 'Context and brief are required')
    if getattr(args, 'contextual_transfers', False):
        require(args.synthesis and args.mode == 'implementation' and args.contract_floor is None,
                'F2: --contextual-transfers requires --synthesis in implementation mode; SC01 remains separate')
    require(all(text(value) for value in args.require_text), 'Required text must not be empty')
    names = list(dict.fromkeys([args.entry, *args.require]))
    require(all(name in args.require and Path(name).suffix.lower() in ('.css','.js','.mjs','.cjs') for name in args.require_linked),
            'Required entry links must name declared CSS/JS --require files')
    protected = list(dict.fromkeys(args.protect))
    # Prevent declaring a deliverable as protected or hiding it inside a protected tree.
    paths = [relative(root, name) for name in names]
    guards = [relative(root, name) for name in protected]
    require(not any(p.is_relative_to(g) or g.is_relative_to(p) for p in paths for g in guards), 'Deliverables and protected paths overlap')
    before = snapshot(root, names)
    guard = snapshot(root, protected, tree=True)
    require(all(value is not None for value in guard.values()), 'Protected path does not exist')
    query = ('--sector', args.sector, '--page-type', args.page_type, '--intent', args.intent)
    context, _ = invoke(ATLAS / 'context.py', *query)
    discovery, _ = invoke(ATLAS / 'source_router.py', *query,
                          *(arg for section in dict.fromkeys(args.section) for arg in ('--section', section)),
                          *(arg for topic in getattr(args, 'topic', ()) for arg in ('--topic', topic)),
                          *(arg for category in getattr(args, 'category', ()) for arg in ('--category', category)))
    patterns = {section: invoke(ATLAS / 'patterns.py', *query, '--section', section)[0]
                for section in dict.fromkeys(args.section)}
    guides = {name: (SKILL / 'references' / name).read_text(encoding='utf-8') for name in GUIDES}
    candidates = sorted({p['id'] for group in patterns.values() for p in group['patterns']})
    state = {'version': VERSION, 'mode': 'static-implementation', 'capability_mode': args.mode, 'project': str(root),
             'entry': args.entry, 'files': names, 'protect': protected, 'brief': args.brief,
             'required_text': list(dict.fromkeys(args.require_text)), 'required_links': list(dict.fromkeys(args.require_linked)),
             'baseline': before, 'protected_baseline': guard, 'candidates': candidates,
             'packet': {'context': context, 'patterns': patterns, 'guides': guides, 'discovery': discovery},
             'history': [], 'synthesis_required': args.synthesis, 'synthesis': None, 'plan': None, 'checked': None, 'qa': None, 'review': None, 'blockers': []}
    if getattr(args, 'contextual_transfers', False):
        state['version'] = CONTEXTUAL_VERSION
        state['contextual_transfers_required'] = True
        state['contextual_transfer_review'] = None
        # Reject inconsistent prepared evidence before creating any state.
        synthesis.transfer_inventory(state)
    if args.contract_floor is not None:
        require(args.bind and args.synthesis and args.mode == 'implementation',
                'SC01 requires --bind --synthesis --mode implementation')
        cr = contract_module()
        state['version'] = CONTRACT_VERSION
        cr.initialize(state, directory, cr.load_floor(args.contract_floor))
    transition(state, 'prepared')
    save(directory, state)
    return {**report(state), 'packet': state['packet'], 'brief': args.brief, 'candidate_ids': candidates}


def current(state):
    root = Path(state['project'])
    require(root.is_dir() and root.resolve() == root, 'Project moved or no longer exists')
    return {'files': snapshot(root, state['files']), 'protected': snapshot(root, state['protect'], tree=True)}


def read_object(keys, optional=()):
    data = json.load(sys.stdin)
    require(isinstance(data, dict), 'Expected a JSON object')
    require(set(keys) <= set(data) <= set(keys) | set(optional), 'Decision fields: ' + binding.difference(keys, data))
    for key in optional:
        data.setdefault(key, [])
    return data


def preplan(state):
    require(state['state'] == 'prepared', 'Plan requires prepared state')
    now = current(state)
    require(now['files'] == state['baseline'] and now['protected'] == state['protected_baseline'],
            'Declared files changed before plan; preserve evidence and restart only with user approval')
 

def plan(state):
    require(not state['synthesis_required'], 'SYNTHESIS required: call morphe_synthesis_template and morphe_synthesize; direct PLAN is disabled for this run')
    preplan(state)
    data = read_object((*PLAN, 'pattern_decisions'), ('technical_commitments',))
    require(all(text(data[k]) for k in PLAN), 'Concrete plan fields required')
    decisions = data['pattern_decisions']
    require(isinstance(decisions, dict), 'pattern_decisions must be an object')
    require(set(decisions) == set(state['candidates']), 'Pattern decisions: ' + binding.difference(state['candidates'], decisions) + '; exact candidate_ids=' + json.dumps(state['candidates']) + '; use morphe_plan_template before submitting')
    for value in decisions.values():
        require(isinstance(value, dict) and set(value) == {'use', 'reason'} and type(value['use']) is bool and text(value['reason']),
                'Each pattern decision requires boolean use and a reason')
    source_contract.validate(data['technical_commitments'], state['files'])
    state['plan'] = data
    transition(state, 'planned')


def synthesize(state, directory=None):
    require(state['synthesis_required'], 'SYNTHESIS not enabled by maintainer for this run')
    preplan(state)
    keys = ('alternatives', 'selected', 'selection_reason', 'blueprint', 'pattern_decisions', 'technical_commitments')
    if state['version'] == CONTRACT_VERSION:
        cr = contract_module()
        data = read_object((*keys, 'contract', 'selectors'))
        contract, selectors = data.pop('contract'), data.pop('selectors')
        proposed = synthesis.validate(data, state['candidates'])
        source_contract.validate(proposed['technical_commitments'], state['files'])
        cr.propose(state, directory, data, proposed, contract, selectors)
        transition(state, cr.PENDING)
        return
    contextual = state.get('contextual_transfers_required') is True
    data = read_object((*keys, 'evidence_transfers') if contextual else keys)
    transfers = data.pop('evidence_transfers') if contextual else None
    proposed = synthesis.validate(data, state['candidates'])
    source_contract.validate(proposed['technical_commitments'], state['files'])
    if contextual:
        review = synthesis.validate_contextual_transfers(state, data['pattern_decisions'], transfers)
        data['evidence_transfers'] = transfers
        state['contextual_transfer_review'] = review
    state['synthesis'] = data
    transition(state, 'synthesized')
    state['plan'] = proposed
    transition(state, 'planned')


def run_qa(state):
    args = ['--project', state['project'], '--entry', state['entry']]
    for name in state['files']:
        if name != state['entry']:
            args += ['--require', name]
    args += ['--require-text=' + value for value in state['required_text']]
    args += ['--require-linked=' + value for value in state['required_links']]
    qa, code = invoke(SKILL / 'scripts/qa.py', *args, codes=(0, 1))
    require(qa.get('status') == ('no_static_errors' if code == 0 else 'issues_found')
            and isinstance(qa.get('findings'), list) and isinstance(qa.get('pending'), list)
            and isinstance(qa.get('critic_checks'), list) and isinstance(qa.get('source_features'), list), 'Unexpected QA report')
    qa['plan_source_evidence'] = source_contract.evaluate(state['plan']['technical_commitments'], qa['source_features'])
    for item in qa['plan_source_evidence']:
        if item['status'] == 'not_observed':
            qa['findings'].append(dict(rule='CR-003', code='technical_commitment_not_observed', file=item['file'], line=None,
                detail='Declared technical commitment not observed: ' + item['feature'], severity='error',
                source='literal linked CSS feature inventory', evidence_status='not_observed',
                action='Implement the declared feature in the linked file or ask the maintainer to revise the commitment.'))
            code = 1
    if code:
        qa['status'] = 'issues_found'
    return qa, code


def check(state):
    require(state['plan'] is not None, 'Check requires plan')
    before = current(state)
    qa, code = run_qa(state)
    after = current(state)
    blockers = []
    if before != after:
        blockers.append('files_changed_during_check')
    if after['files'] == state['baseline']:
        blockers.append('no_declared_changes')
    if after['protected'] != state['protected_baseline']:
        blockers.append('protected_files_changed')
    if code != 0:
        blockers.append('static_qa_failed')
    state.update(checked=after, qa=qa, review=None, blockers=blockers)
    transition(state, 'repair_required' if blockers else 'checked')
    return not blockers


def review(state):
    require(state['state'] == 'checked' and current(state) == state['checked'], 'Review requires fresh successful check')
    data = read_object((*REVIEW, 'blocking_findings'), ('technical_claims',))
    require(all(text(data[k]) for k in REVIEW), 'Concrete review fields required')
    findings = data['blocking_findings']
    require(isinstance(findings, list) and all(text(f) for f in findings), 'Blocking findings must be a list of descriptions')
    source_contract.validate(data['technical_claims'], state['files'])
    evidence = source_contract.review_evidence(data, state['qa']['source_features'])
    missing = [item for item in evidence['technical_claims'] if item['status'] != 'source_observed']
    require(not missing, 'CR-004: structured review claims not observed: ' + json.dumps(missing) + '; inspect actual source or report as unverified prose')
    state['review'] = data
    transition(state, 'reviewed')


def finish(state):
    require(state['state'] == 'reviewed' and current(state) == state['checked'], 'Finish requires fresh review and unchanged declared files')
    require(not state['review']['blocking_findings'], 'Resolve reported blocking findings before finish')
    qa, code = run_qa(state)
    require(code == 0 and current(state) == state['checked'], 'Final QA failed or declared files changed; run check again')
    claims = source_contract.review_evidence(state['review'], qa['source_features'])['technical_claims']
    require(all(item['status'] == 'source_observed' for item in claims), 'CR-004: review source evidence changed; run check again')
    state['qa'] = qa
    transition(state, 'candidate_pending_external_review')


def report(state):
    stage = state['state']
    result = {'state': stage, 'completion_allowed': False, 'mode': state['mode'],
            'synthesis_required': state['synthesis_required'], 'synthesis_recorded': state['synthesis'] is not None,
            'selected_direction': state['synthesis']['selected'] if state['synthesis'] else None,
            'candidate_ids': state['candidates'], 'required_text': state['required_text'], 'required_links': state['required_links'], 'review_evidence': 'self_reported' if state['review'] is not None else None,
            'blockers': state['blockers'] + (state['review']['blocking_findings'] if state['review'] else []),
            'qa': state['qa'],
            'technical_commitments': state['plan']['technical_commitments'] if state['plan'] else [],
            'review_source_evidence': source_contract.review_evidence(state['review'], state['qa']['source_features']) if state['review'] is not None else None,
            'pending': [*(state['qa']['pending'] if state['qa'] else ['static_qa']), 'external_review'],
            'history': state['history'], 'limits': ['Cooperative protocol, not a runtime permission boundary.',
                'Plan and critique are self-reported; retrieved guides are not proof of model comprehension.',
                'Only declared deliverables and protected paths are fingerprinted.',
                'Browser, independent review and functional validation remain outside this protocol.']}
    if state.get('contextual_transfers_required') is True:
        result['contextual_transfers_required'] = True
        result['protocol_version'] = CONTEXTUAL_VERSION
        result['contextual_transfer_review'] = state['contextual_transfer_review']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, help='Required for prepare or legacy unbound runs')
    commands = parser.add_subparsers(dest='command', required=True)
    start = commands.add_parser('prepare')
    start.add_argument('--project', type=Path, required=True)
    start.add_argument('--bind', action='store_true', help='Maintainer: bind this project to the prepared run')
    start.add_argument('--mode', choices=policy.MODES, default='implementation', help='Maintainer-selected capability policy; restricted modes require --bind')
    start.add_argument('--synthesis', action='store_true', help='Require structured synthesis before PLAN; experimental opt-in')
    start.add_argument('--contextual-transfers', action='store_true', help='F2: require typed evidence transfers with --synthesis for a new implementation run')
    start.add_argument('--contract-floor', type=Path, help='SC01 maintainer-only task floor (checkout-only v7)')
    start.add_argument('--compact', action='store_true', help='Return summary, not the entire packet')
    for name in ('sector', 'page-type', 'intent', 'brief'):
        start.add_argument('--' + name, required=True)
    start.add_argument('--section', action='append', choices=SECTIONS, required=True)
    start.add_argument('--topic', action='append', default=[], help='Explicit ATLAS discovery topic; validated by source_router')
    start.add_argument('--category', action='append', default=[], help='Explicit ATLAS discovery category; validated by source_router')
    start.add_argument('--entry', default='index.html')
    start.add_argument('--require', action='append', default=[])
    start.add_argument('--protect', action='append', default=[])
    start.add_argument('--require-linked', action='append', default=[], help='Explicit direct local entry link contract; repeat as needed')
    start.add_argument('--require-text', action='append', default=[], help='Maintainer-required literal source text; repeat as needed')
    for name in ('plan', 'synthesize', 'check', 'review', 'finish', 'status'):
        commands.add_parser(name)
    packet = commands.add_parser('packet')
    packet.add_argument('--part', required=True, choices=('context', 'patterns', 'guides', 'discovery', 'synthesis-template', 'blueprint', 'contract-review'))
    packet.add_argument('--section', choices=SECTIONS)
    packet.add_argument('--guide', choices=GUIDES)
    approval = commands.add_parser('contract-approve', help='Maintainer-only SC01 approval')
    approval.add_argument('--digest', required=True)
    authorize = commands.add_parser('authorize-write')
    authorize.add_argument('--path', required=True)
    args = parser.parse_args()
    try:
        require(args.run_dir is None or not args.run_dir.is_symlink(), 'Run directory cannot be a symlink')
        if args.command == 'prepare':
            policy.validate_prepare(args.mode, args.bind)
            project = args.project.resolve()
            require(INSTALLED_PROJECT is None or project == INSTALLED_PROJECT, 'Installed CORE belongs to another project')
            require(binding.lookup(project) is None, 'Project is already bound; use its authorized run')
            require(args.run_dir is not None, 'prepare requires --run-dir')
            if args.bind:
                require(not binding.path_for(project).resolve().is_relative_to(ROOT), 'Binding storage must be outside tool checkout')
            directory = args.run_dir.resolve()
        elif INSTALLED_PROJECT is not None or args.run_dir is None:
            directory = binding.resolve(INSTALLED_PROJECT or Path.cwd().resolve(), args.run_dir)
        else:
            directory = args.run_dir.resolve()
        require(directory.is_dir() and directory.stat().st_mode & 0o077 == 0,
                'Use an existing private run directory (mode 0700)')
        require(not directory.is_relative_to(ROOT), 'Run directory must be outside tool checkout')
        lock = directory / '.lock'
        lock.mkdir()
        try:
            path = directory / 'state.json'
            if args.command == 'prepare':
                require(set(directory.iterdir()) == {lock}, 'Use a new empty run directory')
                result, ok = prepare(args, directory), True
                if args.bind:
                    binding.bind(args.project, directory)
                if args.compact:
                    result.pop('packet', None)
                    result.pop('brief', None)
            else:
                require(path.is_file() and not path.is_symlink() and path.stat().st_mode & 0o077 == 0, 'Private run state is missing')
                state = json.loads(path.read_text(encoding='utf-8'))
                require(state['version'] in (VERSION, CONTEXTUAL_VERSION) or (state['version'] == CONTRACT_VERSION and INSTALLED_PROJECT is None), 'Unsupported protocol version; preserve the old run and prepare a new project/run')
                require((state['version'] == CONTEXTUAL_VERSION) == (state.get('contextual_transfers_required') is True), 'F2: inconsistent protocol version and opt-in flag')
                if state['version'] == CONTEXTUAL_VERSION:
                    require(state['synthesis_required'] is True and state['capability_mode'] == 'implementation', 'F2: incompatible run mode')
                    if state['state'] == 'prepared':
                        require(state['contextual_transfer_review'] is None and state['synthesis'] is None and state['plan'] is None, 'F2: inconsistent prepared state')
                    else:
                        transfer_receipt = state.get('contextual_transfer_review')
                        require(isinstance(transfer_receipt, dict) and transfer_receipt.get('status') == 'structural_checks_passed', 'F2: missing structural transfer receipt')
                project = Path(state['project'])
                require(project.is_dir() and project.resolve() == project, 'Project moved or no longer exists')
                require(INSTALLED_PROJECT is None or INSTALLED_PROJECT == project, 'Installed CORE belongs to another project')
                require(binding.resolve(project, directory) == directory, 'Use authorized run')
                is_contract = state['version'] == CONTRACT_VERSION
                if is_contract:
                    cr = contract_module()
                    require(binding.lookup(project) == directory, 'SC01 requires exact authorized binding')
                    require(state['contract_review']['prepared_digest'] == cr.digest(cr.prepared_identity(state,directory)), 'SC01: prepared identity changed')
                    if state['state'] == 'prepared':
                        require(args.command in ('status','packet','synthesize'), 'SC01: synthesize before approval or writes')
                        require(state['plan'] is None and state['synthesis'] is None and state['contract_review']['proposal'] is None and state['contract_review']['approval'] is None, 'SC01: inconsistent prepared state')
                    elif state['state'] == cr.PENDING:
                        cr.proposal_view(state,directory)
                        require(args.command in ('status','packet','contract-approve'), 'SC01: contract review pending; maintainer must approve before implementation')
                    else:
                        require(state['state'] in ('planned','checked','repair_required','reviewed','candidate_pending_external_review'), 'SC01: unsupported state')
                        cr.assert_approved(state,directory)
                        require(args.command not in ('synthesize','plan','contract-approve'), 'SC01: contract already approved; cannot replace it')
                else:
                    require(args.command != 'contract-approve', 'SC01 is not enabled for this run')
                policy.authorize(state.get('capability_mode'), 'synthesize' if args.command=='contract-approve' else args.command)
                if state['capability_mode'] != 'implementation':
                    require(binding.lookup(project) == directory, 'Restricted mode requires its authorized bound run')
                ok = True
                if args.command == 'packet':
                    require(args.section is None or args.part == 'patterns', '--section requires patterns')
                    require(args.guide is None or args.part == 'guides', '--guide requires guides')
                    if args.part == 'contract-review':
                        require(is_contract, 'SC01 is not enabled for this run')
                        if state['state'] == cr.PENDING:
                            data = cr.proposal_view(state,directory)
                        elif state['state'] == 'prepared':
                            data = {'task_floor':state['contract_review']['floor'], 'completion_allowed':False, 'write_authorized':False}
                        else:
                            data = {'manifest':cr.manifest(state,directory),'approval':state['contract_review']['approval'], 'completion_allowed':False,'write_authorized':False}
                    elif args.part == 'synthesis-template':
                        data = synthesis.template(state)
                        if is_contract:
                            data['contract_task_floor'] = state['contract_review']['floor']
                            data['contract_review_required'] = True
                    elif args.part == 'blueprint':
                        require(state['synthesis'] is not None, 'No registered synthesis blueprint')
                        data = state['synthesis']
                    else:
                        if args.part == 'discovery' and 'discovery' not in state['packet']:
                            data = {'status': 'not_prepared', 'sources': [], 'limits': ['Legacy run; discovery was not prepared. Do not modify or reset the run.']}
                        else:
                            data = state['packet'][args.part]
                    if args.section is not None:
                        require(args.section in data, 'Section not retrieved in authorized run')
                        data = data[args.section]
                    if args.guide is not None:
                        data = data[args.guide]
                    result = {'part': args.part, 'data': data, 'state': state['state'], 'synthesis_required': state['synthesis_required']}
                elif args.command == 'authorize-write':
                    require(binding.lookup(project) == directory, 'Write authorization requires a bound run')
                    result = {'authorized': True, 'path': binding.authorize_path(project, state, args.path)}
                elif args.command == 'status':
                    result = report(state)
                    if state['capability_mode'] != 'implementation':
                        intact = state['state'] == 'prepared' and policy.restricted_intact(
                            state['capability_mode'],
                            {'files': state['baseline'], 'protected': state['protected_baseline']}, current(state))
                        result['restricted_baseline_intact'] = intact
                        if not intact:
                            result.update(state='stale', blockers=['restricted_run_changed'])
                            ok = False
                    elif state['state'] in ('checked', 'reviewed', 'candidate_pending_external_review') and current(state) != state['checked']:
                        result.update(state='stale', blockers=['declared_files_changed'])
                        ok = False
                else:
                    if args.command == 'check':
                        ok = check(state)
                    elif args.command == 'contract-approve':
                        projected = synthesis.validate(state['synthesis'],state['candidates'])
                        source_contract.validate(projected['technical_commitments'],state['files'])
                        cr.approve(state,directory,args.digest,current(state),projected)
                        transition(state,'planned')
                    elif args.command == 'synthesize':
                        synthesize(state,directory)
                    else:
                        {'plan': plan, 'review': review, 'finish': finish}[args.command](state)
                    save(directory, state)
                    result = report(state)
            mode = args.mode if args.command == 'prepare' else state['capability_mode']
            result['capability_mode'] = mode
            result['allowed_operations'] = list(policy.allowed(mode))
            state_version = (CONTRACT_VERSION if args.contract_floor is not None else VERSION) if args.command=='prepare' else state['version']
            if state_version == CONTRACT_VERSION:
                result['contract_review_required'] = True
                if result.get('state') == 'prepared':
                    result['allowed_operations'] = ['status','packet','synthesize']
                elif result.get('state') == 'synthesized_pending_contract_review':
                    result['allowed_operations'] = ['status','packet']
                else:
                    result['allowed_operations'] = [x for x in result['allowed_operations'] if x not in ('plan','synthesize')]
                result['protocol_version'] = CONTRACT_VERSION
            result['run_dir'] = str(directory)
            result['bound'] = binding.lookup(project) == directory
            if args.command not in ('prepare', 'packet', 'authorize-write'):
                result['declared_files'] = state['files']
            print(json.dumps(result, indent=2, ensure_ascii=True))
            return 0 if ok else 1
        finally:
            lock.rmdir()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'MORPHE_GATE_BLOCKED: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
