"""SC02: maintainer-only realization of the exact pre-write approved v7 contract.

No caller-supplied replacement contract, no repair authority, no agent invocation.
Trusted reviewed synthetic bundles only. Cooperative integrity, not OS isolation.
"""
import argparse
import json
import re
from pathlib import Path

from lab import contract_review, lens, realization_browser


def collect_approved(project, run, capture, approval_digest, executable=None):
    lens.require(isinstance(approval_digest,str) and re.fullmatch(r'[0-9a-f]{64}',approval_digest),
                 'Explicit pinned approval digest required')
    lens.directory(capture, private=True)
    lens.separate(capture, project)
    lens.separate(capture, run)
    lens.separate(capture, Path(__file__).resolve().parents[1])
    lens.require(not any(capture.iterdir()), 'Empty capture directory required')
    data, before = lens.snapshot(project, run, approved_contract_digest=approval_digest)
    raw = lens.read_regular(run/'state.json')
    lens.require(lens.digest(raw)==before['state_sha256'], 'RUN changed before collection')
    state = json.loads(raw)
    proposal = contract_review.assert_approved(state,run)
    contract, selectors = proposal['contract'], proposal['selectors']
    try:
        report = realization_browser.collect(data,contract,selectors,capture,executable)
        lens.require(report.get('schema')=='MORPHE-realization-browser-v1' and report.get('outcome') in ('pass','fail'),
                     'Unexpected collector report')
        lens.require(report.get('contract')==contract and report.get('selectors')==selectors,
                     'Collector returned a different contract')
        lens.require(report.get('bundle_sha256')=={n:lens.digest(v) for n,v in data.items()},
                     'Collector bundle mismatch')
        lens.require(report.get('completion_allowed') is False and report.get('write_authorized') is False,
                     'Collector authority mismatch')
    finally:
        after_data, after = lens.snapshot(project,run,approved_contract_digest=approval_digest)
        lens.require(before==after and after_data==data, 'RUN or source changed during collection')
    report.update(integrity=before,integrity_unchanged=True,evidence_scope='approved_checked_original',
                  approval_digest=approval_digest,approved_contract_sha256=contract_review.digest(contract),
                  approved_selectors_sha256=contract_review.digest(selectors),protocol_version=7)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,required=True)
    p.add_argument('--run',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--approval-digest',required=True)
    p.add_argument('--chromium')
    p.add_argument('--trusted-local',action='store_true')
    args=p.parse_args()
    report={'schema':'MORPHE-SC02-blocked-v1','outcome':'blocked','completion_allowed':False,'write_authorized':False}
    ready=False
    try:
        lens.require(args.trusted_local,'Explicit authorization for reviewed synthetic local code required')
        lens.directory(args.output,private=True)
        for path in (args.project,args.run,Path(__file__).resolve().parents[1]):
            lens.separate(args.output,path.resolve())
        lens.require(not any(args.output.iterdir()),'Empty capture directory required')
        ready=True
        report=collect_approved(args.project,args.run,args.output,args.approval_digest,args.chromium)
    except Exception as exc:
        report.update(error=str(exc),outcome='blocked',completion_allowed=False,write_authorized=False)
    if ready:
        try:
            with (args.output/'report.json').open('x',encoding='utf-8') as handle:
                json.dump(report,handle,indent=2,ensure_ascii=True);handle.write('\n')
        except OSError as exc:
            report.update(error=str(exc),outcome='blocked',completion_allowed=False,write_authorized=False)
    print(json.dumps(report,indent=2,ensure_ascii=True))
    return {'pass':0,'fail':1,'blocked':2}[report['outcome']]


if __name__=='__main__':
    raise SystemExit(main())
