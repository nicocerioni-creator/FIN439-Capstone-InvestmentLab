"""Single deterministic research pipeline. Recompute; never trust uploaded output."""
from .storage import digest
from .valuation import value_company
from .portfolio import evaluate
from .goals import analyze_goal
from .monitoring import monitor


def run_case(case):
    if case.get('schema_version') != 1:
        raise ValueError('Unsupported case version.')
    goal = case.get('goal', {})
    required = {'target','target_date','start_date','starting_balance','contribution_start','phases','funding_confirmed','inflation'}
    if not isinstance(goal, dict) or not required.issubset(goal):
        raise ValueError('Complete case requires the goal fields from cases/reference.json, even if funding is unconfirmed.')
    if not isinstance(case.get('monitoring'), dict) or not {'year','monthly_returns','cash_flow_adjusted_confirmed'}.issubset(case['monitoring']):
        raise ValueError('Complete case requires monitoring fields from cases/reference.json.')
    selected = case.get('selected', [])
    if not selected or len(selected) > 20 or len(set(selected)) != len(selected):
        raise ValueError('Select 1–20 unique tickers.')
    target = case['proposal']['ticker']
    if target not in selected:
        raise ValueError('Proposal must be in the selected research universe.')
    companies = {t: value_company(t, case.get('companies', {}).get(t), case['decision_date'], case['policy']['max_data_age_days']) for t in selected}
    return {'case_name': case['name'], 'case_hash': digest(case), 'decision_date': case['decision_date'],
            'companies': companies, 'investment': evaluate(case, companies[target]),
            'goal': analyze_goal(case.get('goal', {})), 'monitoring': monitor(case.get('monitoring', {})), 'analyst_review': 'Pending; provisional software output, not adopted personal judgment.'}
