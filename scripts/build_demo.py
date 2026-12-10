"""Author explicit synthetic inputs, not market downloads or analyst forecasts."""
import json
from pathlib import Path

p = Path(__file__).resolve().parents[1]
companies = {}
examples = [
 ('MSFT', 'Microsoft — synthetic example', [80000, 88000, 96000, 104000, 112000], .09, .025, 7400, -40000, 160),
 ('AAPL', 'Apple — synthetic example', [90000, 92000, 94000, 96000, 98000], .095, .02, 15000, 20000, 220),
 ('NVDA', 'NVIDIA — synthetic example', [45000, 55000, 63000, 70000, 76000], .12, .03, 24000, -20000, 100),
]
for ticker, name, path, wacc, g, shares, claims, price in examples:
    companies[ticker] = {'ticker': ticker, 'name': name, 'currency': 'USD', 'units': 'millions', 'engine': 'signed_fcff',
      'reference_price': price,
      'inputs': {'fcff_million': path, 'wacc': wacc, 'terminal_growth': g, 'shares_million': shares,
                 'net_claims_million': claims, 'terminal_policy': 'last_fcff_grows'},
      'provenance': {'source': 'Original synthetic software fixture authored with Codex; no company estimates or market quotes',
       'source_url': 'cases/reference.json', 'observed_on': '2026-12-10', 'available_on': '2026-12-10',
       'price_as_of': '2026-12-10', 'financial_as_of': '2026-12-10', 'assumptions_as_of': '2026-12-10',
       'data_type': 'synthetic', 'verified': True, 'terms': 'Original demo data; redistribution permitted by project author.',
       'limitations': 'Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence.'}}
companies['COHR'] = {'ticker': 'COHR', 'name': 'Coherent — inherited dated model', 'engine': 'cohr_project1', 'currency': 'USD', 'units': 'millions',
 'reference_price': 271.17, 'controls': {}, 'provenance': {'source': 'Project 1 frozen research/model; FY2026 SEC 10-K; inherited market reference',
 'source_url': 'https://www.sec.gov/Archives/edgar/data/820318/000082031826000020/iivi-20260630.htm',
 'observed_on': '2026-12-10', 'available_on': '2026-09-15', 'price_as_of': '2026-09-15', 'financial_as_of': '2026-06-30',
 'assumptions_as_of': '2026-09-15', 'data_type': 'historical', 'verified': False,
 'terms': 'Selected factual filing inputs retained; no raw vendor price series redistributed. Inherited single price has not been reverified for this capstone.',
 'limitations': 'Historical facts plus judgment forecasts, not current data. Revenue, cash capex and shares rechecked against filing on Dec 10; remaining inputs and market price inherited, not fully independently audited.'}}
case = {'schema_version': 1, 'name': 'Personal investor research lab — reproducible demonstration',
 'decision_date': '2026-12-10', 'selected': ['COHR', 'MSFT', 'AAPL', 'NVDA'], 'companies': companies,
 'intended_user': 'A student building a personal long-term brokerage account; target $5 million by August 2064. No guarantee or recommendation of a path.',
 'strategy': {'owner': 'Nicolas Cerioni', 'recorded_on': '2026-12-10', 'rules': 'Long-only individual stocks and ETFs; diversified growth; no borrowing/options. No additional money at or above thirty percent; existing overweight can dilute through diversified contributions.', 'themes': ['nuclear energy','space','defense','AI infrastructure','technology','healthcare','robotics']},
 'portfolio': {'provenance': {'allocation': 'Nicolas Cerioni user-reported holdings weights, supplied 2026-12-10; not broker-verified', 'shocks': 'Codex-authored hypothetical simultaneous losses on 2026-12-10; not historical returns or forecasts', 'capital': 'User-authorized publication of personal planning amounts; no account identifiers'}, 'weights': {'VOO': .50, 'QQQ': .30, 'SCHD': .20},
  'asset_types': {'VOO': 'equity ETF', 'QQQ': 'equity ETF', 'SCHD': 'equity ETF', 'BONDS': 'bond', 'CASH': 'cash', 'COHR': 'stock', 'MSFT': 'stock', 'AAPL': 'stock', 'NVDA': 'stock'},
  'shocks': {'VOO': -.30, 'QQQ': -.40, 'SCHD': -.30, 'BONDS': -.10, 'CASH': 0., 'COHR': -.55, 'MSFT': -.40, 'AAPL': -.35, 'NVDA': -.60},
  'turnover_used': 0, 'classification': 'User-reported starting allocation; not independently verified brokerage holdings'},
 'proposal': {'ticker': 'MSFT', 'source': 'QQQ', 'amount': .04},
 'policy': {'owner': 'Codex-authored demonstration; analyst adoption pending', 'classification': 'research preset', 'confirmed_by_analyst': False,
  'max_direct_stock_weight': .30, 'min_cash_weight': .0, 'max_equity_weight': 1., 'turnover_budget': .15,
  'max_scenario_loss': .40, 'concentration_target': {'weight': .30, 'owner': 'Nicolas Cerioni', 'classification': 'analyst long-term target', 'confirmed': True, 'rule': 'No additions when at or above target; existing overweight positions may remain while new money diversifies; additions below target must not cross it.'}, 'minimum_margin_of_safety': .15, 'max_data_age_days': 30},
 'goal': {'provenance': 'Nicolas Cerioni supplied nominal target, starting balance and contribution estimates on 2026-12-10. June 2027 month-end start is the explicit implementation assumption after May graduation. Future pay raises are estimates, not guaranteed.', 'target': 5000000, 'target_date': '2064-08-24', 'start_date': '2026-12-10', 'starting_balance': 5000,
  'contribution_start': '2027-06-01', 'phases': [{'months': 60, 'monthly_amount': 500}, {'months': 120, 'monthly_amount': 1000}, {'months': None, 'monthly_amount': 2000}], 'funding_confirmed': True, 'target_basis': 'nominal dollars — analyst supplied target', 'inflation': .025},
 'monitoring': {'rule_owner': 'Nicolas Cerioni; instruction supplied Dec 10, 2026', 'loss_review_threshold': -.20,
  'year': 2026, 'monthly_returns': [], 'cash_flow_adjusted_confirmed': False}}
(p/'cases/reference.json').write_text(json.dumps(case, indent=2)+'\n')
# A template requiring real financial research rather than a silent ticker API substitute.
(p/'cases/company-input-template.json').write_text(json.dumps(companies['MSFT'], indent=2)+'\n')
print('Wrote explicitly synthetic reference; COHR inherited record remains qualified.')
