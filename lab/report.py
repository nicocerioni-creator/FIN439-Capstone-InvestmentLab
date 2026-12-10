"""Visible executed evidence from the same pipeline as the web app."""
import html
import json
from datetime import datetime, timezone
from .storage import digest


def markdown_report(case, result):
    inv = result['investment']
    lines = ['# Investment Research & Portfolio Lab — executed reference', '',
      'OpenAI Codex assisted with implementation, tests and documentation. This run is AI-assisted software validation, not the personal AI-off experiment.',
      'Provisional analysis awaits Nicolas Cerioni’s review and adoption. Education, not investment advice.', '',
      f"Generated UTC: {datetime.now(timezone.utc).isoformat()}", f"Case: {case['name']}",
      f"Decision date: {result['decision_date']}; input SHA256: `{result['case_hash']}`.", '',
      f"**Research signal: {inv['signal']}.** Proposed {case['proposal']['amount']:.1%} addition to {case['proposal']['ticker']}, funded from {case['proposal']['source']}.",
      f"**System-use recommendation: {inv['system_recommendation']}**", '',
      '## Company evidence', '', '| Company | Classification | Reference price | FCFF value/share | Valuation gap | Margin of safety | Eligible input |',
      '|---|---|---:|---:|---:|---:|---|']
    for ticker, row in result['companies'].items():
        if row['available']:
            mos = f"{row['margin_of_safety']:.2%}" if row['margin_of_safety'] is not None else 'undefined'
            lines.append(f"| {ticker} | {row['provenance']['data_type']} | ${row['price']:.2f} | ${row['fair_value']:.2f} | {row['valuation_gap']:.2%} | {mos} | {row['admissible']} |")
        else:
            lines.append(f'| {ticker} | unavailable | — | — | — | — | False |')
    lines += ['', 'Valuation gap = value / reference price − 1. Margin of safety = (value − price) / value for positive value. Neither is a guaranteed return.', '', '## Material inputs and dates']
    for ticker, row in result['companies'].items():
        lines += ['', f'### {ticker}', '', f"Validation: {'; '.join(row['errors']) or 'No deterministic input errors.'}"]
        if row['available']:
            p = row['provenance']
            lines += [f"Signed forecast FCFF ($m): {row['fcff_million']}", f"WACC {row['wacc']:.2%}; terminal growth {row['terminal_growth']:.2%}; terminal PV/EV {row['valuation']['terminal_share']:.2%}.",
             f"Common shares {row['shares_million']:,.6f}m; net claims {row['net_claims_million']:,.3f}m.",
             f"Price date {p['price_as_of']}; financial period {p['financial_as_of']}; assumption date {p['assumptions_as_of']}; asserted availability {p['available_on']}; inspected/created {p['observed_on']}.",
             f"Source: {p['source']} ({p['source_url']}).", f"Terms: {p['terms']}", f"Limitations: {p['limitations']}"]
    lines += ['', '## Portfolio effects', '', f"Policy: {inv['policy_classification']}; owner: {inv['policy_owner']}.",
      f"Selection objective: {inv['objective']}", '', '| Asset | Before | Proposed diagnostic |', '|---|---:|---:|']
    for ticker in sorted(set(inv['before'])|set(inv['proposed'] or {})):
        after = f"{inv['proposed'].get(ticker, 0):.1%}" if inv['proposed'] is not None else 'blocked'
        lines.append(f"| {ticker} | {inv['before'].get(ticker, 0):.1%} | {after} |")
    if inv['one_way_turnover'] is not None:
        lines += ['', f"One-way turnover: {inv['one_way_turnover']:.2%}.",
          f"Assumed simultaneous loss: {inv['before_scenario_loss']:.2%} → {inv['proposed_scenario_loss']:.2%}. {inv['scenario_definition']}"]
    lines += ['', '| Rule | Observed | Limit | Result |', '|---|---:|---:|---|']
    for rule in inv['checks']:
        lines.append(f"| {rule['rule']} | {rule['actual']:.2%} | {rule['limit']:.2%} | {'PASS' if rule['pass'] else 'FAIL'} |")
    lines += ['', *['- '+x for x in inv['errors']+inv['warnings']], '', '## Personal planning and monitoring', '',
      json.dumps(result['goal'], indent=2), '', json.dumps(result['monitoring'], indent=2), '',
      'No retirement withdrawal sustainability, tax, performance guarantee, ETF look-through, actual-trade or risk-probability claim is made.', '',
      '## Exact replay inputs', '', '```json', json.dumps(case, indent=2, allow_nan=False), '```', '']
    return '\n'.join(lines)


def html_report(markdown):
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>Executed research evidence</title><style>body{max-width:1100px;margin:3rem auto;padding:0 2rem;background:#f9faf7;color:#172b29;font:16px/1.6 system-ui}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><h1>Executed research evidence</h1><pre>'+html.escape(markdown)+'</pre></html>'
