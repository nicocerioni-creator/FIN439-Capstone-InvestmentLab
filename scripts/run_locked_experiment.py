"""Human-run only. This tool does not create, suggest or evaluate a prediction.

Run only with AI assistance disabled, AFTER your own prediction is committed and
pushed. A published immutable snapshot is necessary, not proof of unaided authorship.
"""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import requests
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.storage import read_case, digest
from lab.workflow import run_case
from lab.library_analysis import analyze


def flatten(obj,prefix=''):
    if isinstance(obj,dict):
        result={}
        for key,value in obj.items():result.update(flatten(value,prefix+'.'+key if prefix else key))
        return result
    if isinstance(obj,list):
        result={}
        for i,value in enumerate(obj):result.update(flatten(value,f'{prefix}[{i}]'))
        return result
    return {prefix:obj}


def comparison_report(before, after, changes):
    """Display actual outputs only; supplies no prediction or human explanation."""
    lines=['# Machine-generated before/after results','',
        'These are my executed outputs, not my written reconciliation. My combined changes do not isolate individual contributions.','',
        '| Portfolio output | Before | After |','|---|---|---|',
        f"| Screen | {before['signal']} | {after['signal']} |",
        f"| Scenario value ($) | {before.get('scenario_value')} | {after.get('scenario_value')} |",'']
    tickers=sorted({c['input'].split('.')[1] for c in changes if c['input'].startswith('companies.')})
    def display(value):
        return f'{value:,.4f}' if isinstance(value,(int,float)) and not isinstance(value,bool) else str(value)
    for ticker in tickers:
        a,b=before['companies'][ticker],after['companies'][ticker]
        lines += [f'## {ticker}','', '| Valuation output | Before | After |','|---|---:|---:|']
        for key in ['available','admissible','price','fair_value','margin_of_safety','error']:
            if key in a or key in b:lines.append(f'| {key} | {display(a.get(key))} | {display(b.get(key))} |')
        lines+=['','Financial statement amounts are USD millions; ratios are decimals.','',
            '| Year | Output | Before | After |','|---|---|---:|---:|']
        for old,new in zip(a.get('statements',[]),b.get('statements',[])):
            for key in ['revenue','operating_income','pretax_income','net_income','cash','capex','fcff']:
                lines.append(f"| {old['year']} | {key} | {display(old.get(key))} | {display(new.get(key))} |")
    return '\n'.join(lines)+'\n'


def run(args):
    if len(args.prediction_commit)!=40 or any(c not in '0123456789abcdef' for c in args.prediction_commit):
        raise ValueError('Use the full published forty-character prediction commit hash.')
    predicted=Path(args.prediction_file)
    if predicted.is_absolute() or '..' in predicted.parts:
        raise ValueError('Prediction file must be a repository-relative path.')
    original=subprocess.check_output(['git','show',args.prediction_commit+':'+str(predicted)])
    if not original.strip() or len(original)<80:
        raise ValueError('Prediction file is absent or too short to establish a complete record. The human must check its required fields.')
    url='https://raw.githubusercontent.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab/'+args.prediction_commit+'/'+str(predicted)
    remote=requests.get(url,timeout=30)
    if remote.status_code!=200 or remote.content!=original:
        raise ValueError('Pre-run prediction publication could not be verified. No scenario executed.')
    if not predicted.exists() or predicted.read_bytes()!=original:
        raise ValueError('Local prediction differs from the published bytes. Preserve the original; no run executed.')
    first_commit=getattr(args,'first_prediction_commit',None) or args.prediction_commit
    first_original=subprocess.check_output(['git','show',first_commit+':'+str(predicted)])
    first_url='https://raw.githubusercontent.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab/'+first_commit+'/'+str(predicted)
    first_remote=requests.get(first_url,timeout=30)
    if first_original!=original or first_remote.status_code!=200 or first_remote.content!=original:
        raise ValueError('Original prediction publication could not be verified unchanged. No run executed.')
    baseline_bytes=subprocess.check_output(['git','show',args.prediction_commit+':'+args.before])
    if Path(args.before).read_bytes()!=baseline_bytes:
        raise ValueError('Baseline case differs from the immutable pre-run snapshot.')
    before,after=read_case(args.before),read_case(args.after)
    a,b=flatten(before),flatten(after)
    changes=[{'input':key,'old':a.get(key),'new':b.get(key)} for key in sorted(set(a)|set(b)) if a.get(key)!=b.get(key)]
    expected=getattr(args,'expected_input_count',1)
    if len(changes)!=expected:
        raise ValueError('Expected '+str(expected)+' numeric input change(s); found '+str(len(changes))+'. No run executed.')
    for change in changes:
        if any(isinstance(change[k],bool) or not isinstance(change[k],(int,float)) or not math.isfinite(change[k]) for k in ('old','new')):
            raise ValueError('Changed-input runner requires finite numeric finance inputs.')
    out=Path(args.output)
    if out.exists():
        raise ValueError('Output folder already exists; no repeat run executed.')
    now=datetime.now(timezone.utc).isoformat()
    if args.library:
        engine_files=['lab/library_analysis.py','lab/proforma.py','lab/valuation.py','lab/portfolio.py',
                      'lab/storage.py','legacy/project1/engine.py','requirements.lock.txt','scripts/run_locked_experiment.py']
        for filename in engine_files:
            snapshot=subprocess.check_output(['git','show',args.prediction_commit+':'+filename])
            if Path(filename).read_bytes()!=snapshot:
                raise ValueError('Finance engine/environment differs from the published prediction snapshot: '+filename)
        before_result,after_result=analyze(before),analyze(after)
    else:
        before_result,after_result=run_case(before),run_case(after)
    out.mkdir(parents=True,exist_ok=False)
    for name,value in [('before-case',before),('after-case',after),('before-result',before_result),('after-result',after_result)]:
        (out/(name+'.json')).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
    commit_time=subprocess.check_output(['git','show','-s','--format=%cI',args.prediction_commit],text=True).strip()
    audit={'run_started_utc':now,'run_completed_utc':datetime.now(timezone.utc).isoformat(),
     'prediction_commit':args.prediction_commit,'prediction_commit_time':commit_time,'prediction_url':url,
     'prediction_sha256':hashlib.sha256(original).hexdigest(),'published_bytes_verified_before_execution':True,
     'first_prediction_commit':first_commit,'first_prediction_url':first_url,
     'first_prediction_commit_time':subprocess.check_output(['git','show','-s','--format=%cI',first_commit],text=True).strip(),
     'authorship_boundary':'My AI-off authorship is my attestation. Software cannot independently verify that AI was disabled for selection, prediction and the run.',
     'changed_input':changes[0] if len(changes)==1 else None,'changed_inputs':changes,
     'scenario_type':'combined input scenario' if len(changes)>1 else 'single input scenario',
     'attribution_limit':'Combined changes do not isolate each input’s individual contribution.' if len(changes)>1 else None,
     'before_case_hash':digest(before),'after_case_hash':digest(after),
     'engine':'ten-company library' if args.library else 'archived reference',
     'before_signal':before_result['signal'] if args.library else before_result['investment']['signal'],
     'after_signal':after_result['signal'] if args.library else after_result['investment']['signal'],
     'human_reconciliation':'I still need to supply my own explanation of the actual decision effect after this run.'}
    (out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    if args.library:
        (out/'comparison.md').write_text(comparison_report(before_result,after_result,changes))
    print(json.dumps(audit,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--prediction-commit',required=True)
    p.add_argument('--prediction-file',required=True)
    p.add_argument('--first-prediction-commit',help='Original publication commit, when later mechanical preparation has a different snapshot')
    p.add_argument('--expected-input-count',type=int,choices=[1,2],default=1,help='Use 2 only for an explicitly declared combined scenario')
    p.add_argument('--library',action='store_true',help='Use the current ten-company analysis engine')
    p.add_argument('--before',default='cases/reference.json')
    p.add_argument('--after',required=True)
    p.add_argument('--output',default='evidence/locked/actual-run')
    try:run(p.parse_args())
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError,requests.RequestException) as exc:
        raise SystemExit('NO COMPLETE LOCKED RUN: '+str(exc))
