"""AI-authored software checks; NOT the personal locked prediction/run."""
from copy import deepcopy
from datetime import date
import math
import pytest
from lab.storage import read_case, write_case, digest
from lab.valuation import dcf, value_company, sensitivity
from lab.workflow import run_case
from lab.portfolio import evaluate, contribution_check, transition_turnover, OBJECTIVE
from lab.goals import future_value, phased_value, contribution_schedule, analyze_goal
from lab.monitoring import monitor
from legacy.project1.engine import run as cohr_run


@pytest.fixture
def case():
    return read_case()


def test_signed_fcff_known_perpetuity_and_equity_bridge(case):
    v = dcf([100]*5, .1, 0, 100)
    assert v['enterprise_value'] == pytest.approx(1000)
    bad = dcf([-100,100,100,100,100], .1, 0, 100)
    assert v['enterprise_value']-bad['enterprise_value'] == pytest.approx(200/1.1)
    company = run_case(case)['companies']['MSFT']
    assert company['fair_value']*company['shares_million']+company['net_claims_million'] == pytest.approx(company['valuation']['enterprise_value'])
    assert cohr_run()['statements'][0]['fcff'] < 0


@pytest.mark.parametrize('path,w,g,terminal,times', [([], .1, .02, 100, []),([100], .03, .03, 100,[1]),([float('nan')],.1,0,100,[1]),([100],.1,0,-1,[1]),([100],.1,0,100,[-1]),([100,100],.1,0,100,[2,1]),([True],.1,0,100,[1])])
def test_invalid_dcf_rejected(path,w,g,terminal,times):
    with pytest.raises(ValueError):
        dcf(path,w,g,terminal,times)


def test_sensitivity_directions_and_terminal_dependence(case):
    c = case['companies']['MSFT']
    rows = sensitivity('MSFT', c, case['decision_date'], 30)
    assert len(rows) == 9
    for growth in {r['growth_percent'] for r in rows}:
        values = sorted([r for r in rows if r['growth_percent'] == growth], key=lambda r:r['wacc_percent'])
        assert values[0]['fair_value'] > values[1]['fair_value'] > values[2]['fair_value']
    for wacc in {r['wacc_percent'] for r in rows}:
        values = sorted([r for r in rows if r['wacc_percent'] == wacc], key=lambda r:r['growth_percent'])
        assert values[0]['fair_value'] < values[1]['fair_value'] < values[2]['fair_value']
    assert .8 < cohr_run()['valuation']['terminal_share'] < 1


def test_actual_valuation_to_investment_flow_and_price_failure(case):
    base = run_case(case)
    assert base['investment']['eligible']
    assert base['investment']['valuation_consumed']['fair_value'] == base['companies']['MSFT']['fair_value']
    # Deliberately synthetic boundary fixture, not the user's designated experiment.
    case['companies']['MSFT']['reference_price'] = 10000
    changed = run_case(case)
    assert changed['companies']['MSFT']['available']
    assert not changed['investment']['eligible']
    assert changed['investment']['signal'] == 'WATCH / DO NOT ADD'


@pytest.mark.parametrize('mutation', ['missing', 'stale', 'lookahead', 'invalid', 'ticker_conflict', 'unverified'])
def test_shared_input_failure_blocks_allocation(case, mutation):
    c = case['companies']['MSFT']
    if mutation == 'missing':
        del c['inputs']['shares_million']
    elif mutation == 'stale':
        c['provenance']['price_as_of'] = '2020-01-01'
    elif mutation == 'lookahead':
        c['provenance']['available_on'] = '2030-01-01'
    elif mutation == 'invalid':
        c['inputs']['terminal_growth'] = c['inputs']['wacc']
    elif mutation == 'ticker_conflict':
        c['ticker'] = 'NVDA'
    else:
        c['provenance']['verified'] = False
    r = run_case(case)
    assert not r['investment']['eligible']
    assert r['investment']['signal'] == 'BLOCKED'
    assert not r['investment']['valuation_consumed']['admissible']


def test_real_inherited_funding_failure_blocks(case):
    case['proposal']['ticker'] = 'COHR'
    c = case['companies']['COHR']
    # Isolate funding guard from stale/source gates in a synthetic test only.
    c['provenance']['verified'] = True
    case['decision_date'] = '2026-09-16'
    c['controls']['growth_shift_pp'] = 5
    row = value_company('COHR', c, case['decision_date'], 30)
    assert row['available'] and not row['admissible']
    assert any(not r['pass'] and 'cash_floor_shortfall' in r['check'] for r in row['checks'])
    assert not evaluate(case, row)['eligible']


def test_independent_components_ticker_contradiction_blocks(case):
    v = run_case(case)['companies']['AAPL']
    r = evaluate(case,v)
    assert not r['eligible'] and any('contradiction' in e for e in r['errors'])


def test_mandates_presets_and_personal_target_not_confused(case):
    r = run_case(case)['investment']
    assert r['policy_classification'] == 'research preset'
    assert r['personal_concentration_target']['classification'] == 'analyst long-term target'
    assert r['personal_concentration_target']['confirmed']
    assert any('hypothetical research presets' in w for w in r['warnings'])
    assert any('VOO' in w for w in r['warnings'])
    case['policy']['classification'] = 'analyst mandate'
    with pytest.raises(ValueError,match='confirmation'):
        run_case(case)


def test_weights_source_of_funds_and_objective(case):
    r = run_case(case)['investment']
    assert r['proposed']['QQQ'] == pytest.approx(.26)
    assert r['proposed']['MSFT'] == pytest.approx(.04)
    assert sum(r['proposed'].values()) == pytest.approx(1)
    assert r['one_way_turnover'] == pytest.approx(.04)
    assert r['objective'] == OBJECTIVE
    assert 'no return-target or Sharpe optimization' in OBJECTIVE
    case['proposal']['amount'] = .9
    assert run_case(case)['investment']['signal'] == 'BLOCKED'
    case['portfolio']['weights']['VOO'] = .9
    with pytest.raises(ValueError,match='sum'):
        run_case(case)


def test_user_contribution_cap_boundaries_and_dilution(case):
    weights = case['portfolio']['weights']
    assert not contribution_check(weights,5000,{'VOO':500})['compliant']
    assert not contribution_check(weights,5000,{'QQQ':500})['compliant']
    okay = contribution_check(weights,5000,{'SCHD':500})
    assert okay['compliant'] and okay['after']['SCHD'] == pytest.approx(1500/5500)
    assert okay['after']['VOO'] < .5
    assert not contribution_check(weights,5000,{'SCHD':2000})['compliant']
    diluted = {'VOO':.29,'QQQ':.29,'SCHD':.22,'CASH':.20}
    assert contribution_check(diluted,5000,{'VOO':50})['compliant']
    assert not contribution_check(diluted,5000,{'VOO':500})['compliant']


def test_unknown_company_and_missing_scenario_not_filled(case):
    case['selected'].append('UNKNOWN')
    assert not run_case(case)['companies']['UNKNOWN']['available']
    del case['portfolio']['shocks']['MSFT']
    with pytest.raises(ValueError,match='Missing adverse'):
        run_case(case)


def test_saved_case_restoration_and_repeated_run(case,tmp_path):
    p=tmp_path/'case.json'
    write_case(case,p)
    restored=read_case(p)
    assert digest(restored) == digest(case)
    assert run_case(restored) == run_case(case)
    run_case(deepcopy(case))
    assert run_case(case) == run_case(restored)


def test_goal_known_answers_phases_and_hurdle(case):
    assert future_value(100,10,1,0) == pytest.approx(220)
    g = case['goal']
    schedule = contribution_schedule(g)
    assert schedule[0] == (date(2027,6,30),500)
    assert schedule[59] == (date(2032,5,31),500)
    assert schedule[60] == (date(2032,6,30),1000)
    assert schedule[179] == (date(2042,5,31),1000)
    assert schedule[180] == (date(2042,6,30),2000)
    assert schedule[-1] == (date(2064,7,31),2000)
    assert phased_value(g,0) == pytest.approx(g['starting_balance']+sum(v for _,v in schedule))
    r = analyze_goal(g)
    assert phased_value(g,r['required_annual_return']) == pytest.approx(g['target'])
    assert .10 < r['required_annual_return'] < .11
    g['funding_confirmed'] = False
    assert analyze_goal(g)['status'] == 'needs personal inputs'


def test_calendar_year_review_requires_adjusted_returns():
    assert monitor({})['status'] == 'UNAVAILABLE'
    with pytest.raises(ValueError,match='deposits'):
        monitor({'year':2026,'monthly_returns':[{'month':1,'return':-.21}]})
    assert monitor({'year':2026,'cash_flow_adjusted_confirmed':True,'monthly_returns':[{'month':1,'return':-.21}]})['status'] == 'REVIEW REALLOCATION'
    assert monitor({'year':2026,'cash_flow_adjusted_confirmed':True,'monthly_returns':[{'month':1,'return':-.20}]})['status'] == 'NO TRIGGER'
    with pytest.raises(ValueError,match='January'):
        monitor({'year':2026,'cash_flow_adjusted_confirmed':True,'monthly_returns':[{'month':3,'return':-.1}]})


def test_unknown_asset_class_not_silently_excluded_from_equity(case):
    case['portfolio']['asset_types']['VOO']='misspelled category'
    with pytest.raises(ValueError,match='Unrecognized asset classification'):
        run_case(case)


def test_security_contribution_cap_does_not_treat_cash_as_etf():
    weights={'CASH':.6,'VOO':.4}
    r=contribution_check(weights,5000,{'CASH':500},asset_types={'CASH':'cash','VOO':'equity ETF'})
    assert r['compliant'] and 'CASH' not in r['no_additions_to']


def test_unconfirmed_personal_rule_not_labeled_as_adopted(case):
    case['policy']['concentration_target']['confirmed']=False
    with pytest.raises(ValueError,match='explicit analyst'):
        run_case(case)
