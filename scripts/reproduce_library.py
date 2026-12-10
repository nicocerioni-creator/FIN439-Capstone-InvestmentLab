"""Replay the sourced library and a disclosed portfolio example without AI/network.

This engineering replay is separate from the student's personal locked experiment.
"""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lab.workspace import load_bundle
from lab.library_analysis import analyze,addition_price_checks
from lab.storage import digest


def replay():
    case=json.loads((ROOT/'cases/library-review.json').read_text())
    case['companies']=load_bundle()[1]
    result=analyze(case)
    broken=deepcopy(case)
    broken['companies']['NVDA']['assumptions']['terminal_growth']=broken['companies']['NVDA']['assumptions']['wacc']
    failure=analyze(broken)
    evidence={'classification':'AI-assisted engineering test; not a personal locked experiment',
        'trigger':'NVDA terminal growth equals WACC while the target allocation adds NVDA',
        'before_signal':result['signal'],'after_signal':failure['signal'],
        'after_errors':failure['errors'],'after_nvda_available':failure['companies']['NVDA']['available'],
        'after_scenario_value':failure['scenario_value']}
    return case,result,evidence


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',type=Path,default=ROOT/'outputs/library')
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    case,result,failure=replay()
    metadata={'generated_at_utc':datetime.now(timezone.utc).isoformat(),'case_hash':result['case_hash'],
        'config_hash':digest(json.loads((ROOT/'cases/library-review.json').read_text())),
        'library_hashes':{t:digest(c) for t,c in case['companies'].items()},
        'classification':case['classification']}
    for name,data in [('result.json',result),('cross-component-test.json',failure),('run.json',metadata)]:
        (args.output_dir/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    lines=['# Executed ten-company portfolio example','',case['classification'],'',
       'Historical cutoff: **October 30, 2026**. Three eligible annual 10-Ks per company. Prepared retrospectively.',
       '',f"Input hash: `{result['case_hash']}`",'',f"Screen: **{result['signal']}**",'',
       '| Holding | Before | Target | Simulated buy / sell |','|---|---:|---:|---:|']
    for row in result['trades']:
        if row['current_weight'] or row['target_weight']:
            lines.append(f"| {row['ticker']} | {row['current_weight']:.0%} | {row['target_weight']:.0%} | ${row['trade_value']:+,.2f} |")
    lines+=['','## Prices and valuation','',
        '| Stock | October close | DCF / share | Maximum buy price | Buy rule |','|---|---:|---:|---:|---|']
    for row in addition_price_checks(case,result):
        lines.append(f"| {row['ticker']} | ${row['october_price']:.2f} | ${row['dcf_value']:.2f} | ${row['maximum_buy_price']:.2f} | {'Pass' if row['passed'] else 'Needs review'} |")
    for row in addition_price_checks(case,result):lines+=['',row['explanation']]
    lines+=['',f"One-way turnover: {result['turnover']:.1%}. Assumed stress loss: {result['stress_loss']:.1%}.",
       '',f"Illustrative {case['horizon']}-year value: ${result['scenario_value']:,.2f}; annualized scenario return: {result['scenario_annualized_return']:.2%}.",
       '',result['scenario_limitation'],'','## Source and model boundaries','',
       'All DCF values use editable teaching assumptions. Passing a screen does not approve a trade. December prices do not enter historical valuation or the historical AI packet.',
       '','| Company | Latest annual period | Three eligible SEC filings |','|---|---|---|']
    for ticker,company in case['companies'].items():
        links=', '.join(f"[filed {f['filed']}]({f['sec_url']})" for f in company['filings'])
        lines.append(f"| {ticker} | {company['history'][-1]['period_end']} | {links} |")
    lines+=['','## Executed shared-input failure','',failure['trigger']+'.',
        f"Result: **{failure['after_signal']}**; NVDA valuation unavailable; portfolio scenario unavailable. Errors: {'; '.join(failure['after_errors'])}",
        '','This is an engineering test. It is not the student’s AI-off prediction or locked changed-input run.']
    (args.output_dir/'report.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'case_hash':result['case_hash'],'signal':result['signal'],'cross_component_signal':failure['after_signal'],'output_dir':str(args.output_dir)},indent=2))

if __name__=='__main__':main()
