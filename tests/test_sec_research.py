"""Artificial SEC-shaped fixtures; no invented facts are presented as real filings."""
from copy import deepcopy
from datetime import date
import json
import pytest
from lab.sec_data import extract_history, FIELDS, SourceError, CUTOFF
from lab.company_scope import scope_error
from lab.market_data import prices_from_csv
from lab.proforma import starting_assumptions, project, reverse_dcf
from lab.storage import read_case
from lab.workflow import run_case


@pytest.fixture
def sec_files():
    facts = {'cik': 1234, 'entityName': 'Artificial operating-company fixture', 'facts': {'us-gaap': {}}}
    values = {'revenue': 1000, 'operating_income': 200, 'pretax_income': 180, 'income_tax': 36,
              'net_income': 144, 'depreciation_amortization': 40, 'operating_cash_flow': 184,
              'capex': 50, 'cash': 300, 'short_term_investments': 20,
              'current_assets': 600, 'current_liabilities': 200, 'assets': 1500,
              'liabilities': 600, 'equity': 900, 'common_equity': 900,
              'current_debt': 20, 'noncurrent_debt': 100, 'commercial_paper': 0, 'shares': 100}
    for field, aliases in FIELDS.items():
        unit = 'shares' if field == 'shares' else 'USD'
        rows = []
        for year in (2023, 2024, 2025):
            row = {'end': f'{year}-12-31', 'filed': f'{year+1}-02-01',
                   'form': '10-K', 'accn': f'0000001234-{str(year+1)[2:]}-000001',
                   'val': values[field]*1e6}
            if field in list(FIELDS)[:8]:
                row['start'] = f'{year}-01-01'
            rows.append(row)
        facts['facts']['us-gaap'][aliases[0]] = {'units': {unit: rows}}
    submissions = {'cik': '1234', 'name': 'Artificial operating-company fixture', 'tickers': ['FIXTURE'],
                   'sic': '3571', 'sicDescription': 'Electronic Computers', 'filings': {'recent': {}}}
    return facts, submissions


def test_three_annual_periods_units_and_exact_source_ledger(sec_files):
    company = extract_history(*sec_files)
    assert [r['period_end'] for r in company['history']] == ['2023-12-31', '2024-12-31', '2025-12-31']
    assert not company['missing']
    assert company['history'][-1]['revenue'] == 1000
    assert company['history'][-1]['shares'] == 100
    assert all(r['filed'] <= CUTOFF and r['source_url'].startswith('https://www.sec.gov/Archives/') for r in company['source_ledger'])


def test_later_restatement_and_quarterly_facts_never_leak(sec_files):
    facts, submissions = sec_files
    rows = facts['facts']['us-gaap'][FIELDS['revenue'][0]]['units']['USD']
    rows.append({**rows[-1], 'filed': '2026-11-01', 'val': 999999e6})
    rows.append({**rows[-2], 'form': '10-Q', 'start': '2025-10-01', 'filed': '2026-02-02', 'val': 999e6})
    assert extract_history(facts, submissions)['history'][-1]['revenue'] == 1000


@pytest.mark.parametrize('accepted,expected', [('2026-10-30T19:00:00Z', 1234), ('2026-10-30T21:00:00Z', 1000), ('', 1000)])
def test_same_day_filing_requires_preclose_acceptance(sec_files, accepted, expected):
    facts, submissions = sec_files
    rows = facts['facts']['us-gaap'][FIELDS['revenue'][0]]['units']['USD']
    rows.append({**rows[-1], 'filed': CUTOFF, 'accn': 'cutoff-filing', 'val': 1234e6})
    submissions['filings']['recent'] = {'accessionNumber': ['cutoff-filing'], 'acceptanceDateTime': [accepted]}
    assert extract_history(facts, submissions)['history'][-1]['revenue'] == expected


def test_missing_values_are_not_zero_and_mismatched_uploads_fail(sec_files):
    facts, submissions = sec_files
    del facts['facts']['us-gaap'][FIELDS['capex'][0]]
    company = extract_history(facts, submissions)
    assert company['history'][-1]['capex'] is None
    assert any('capex' in k for k in company['missing'])
    submissions['cik'] = 9999
    with pytest.raises(SourceError, match='different companies'):
        extract_history(facts, submissions)


@pytest.mark.parametrize('sic', ['6021', '6311', '6798', '6211', '6726'])
def test_excluded_industries_cannot_load_or_enter_valuation(sec_files, sic):
    facts, submissions = sec_files
    submissions['sic'] = sic
    with pytest.raises(SourceError, match='Unsupported'):
        extract_history(facts, submissions)
    case = read_case()
    case['companies']['MSFT']['sic'] = sic
    case['companies']['MSFT']['company_type'] = 'ordinary'
    result = run_case(case)
    assert not result['companies']['MSFT']['available']
    assert result['investment']['signal'] == 'BLOCKED'


def test_proforma_articulation_signed_fcff_and_reverse_recovery(sec_files):
    history = extract_history(*sec_files)['history']
    assumptions = starting_assumptions(history)
    assumptions['revenue_growth'] = .07
    assumptions['payout_ratio'] = .2
    result = project(history, assumptions)
    assert result['all_checks_pass']
    assert all(abs(r['assets']-r['liabilities']-r['equity']) < 1e-8 for r in result['statements'])
    assert result['valuation']['discount_times'] == [1., 2., 3., 4., 5.]
    assert result['valuation']['dcf_cash_flows'][0] == pytest.approx(result['statements'][0]['fcff']*result['first_year_fraction'])
    reversed_result = reverse_dcf(history, assumptions, result['valuation']['per_share'])
    assert reversed_result['status'] == 'solved'
    assert reversed_result['implied_revenue_growth'] == pytest.approx(.07, abs=1e-7)
    assumptions['capex_ratio'] = .12
    assumptions['noncash_current_assets_ratio'] = 1.1
    stressed = project(history, assumptions)
    assert stressed['statements'][0]['fcff'] < 0
    assert not stressed['all_checks_pass']
    assumptions['capex_ratio'] = .5
    with pytest.raises(ValueError, match='terminal FCFF'):
        project(history, assumptions)


def test_bridge_counts_commercial_paper_once(sec_files):
    history = extract_history(*sec_files)['history']
    history[-1]['commercial_paper'] = 10
    a = starting_assumptions(history)
    r = project(history, a)
    assert r['net_claims_million'] == 20+100+10-300-20
    assert r['all_checks_pass']


def test_price_csv_exact_dates_sources_and_no_adjusted_close_substitution():
    data = prices_from_csv(b'Date,Close,Adj Close\n2026-10-30,100,90\n2026-12-01,110,99\n', 'MSFT', 'https://finance.yahoo.com/quote/MSFT/history/')
    assert data['historical']['price'] == 100
    assert data['comparison']['price'] == 110
    assert data['historical']['session_close'].endswith('-04:00')
    assert data['comparison']['session_close'].endswith('-05:00')
    assert data['comparison_is_holdout']
    with pytest.raises(SourceError, match='both'):
        prices_from_csv(b'Date,Close\n2026-10-29,100\n2026-12-01,110\n', 'MSFT', 'https://example.com')
    with pytest.raises(SourceError, match='Adj Close'):
        prices_from_csv(b'Date,Adj Close\n2026-10-30,100\n2026-12-01,110\n', 'MSFT', 'https://example.com')


def test_ordinary_model_flows_to_portfolio_and_date_changes_block(sec_files):
    history = extract_history(*sec_files)['history']
    assumptions = starting_assumptions(history)
    company = {'ticker': 'MSFT', 'company_type': 'ordinary', 'engine': 'ordinary_proforma', 'currency': 'USD', 'units': 'millions',
               'name': 'Artificial software fixture', 'reference_price': 1,
               'model': {'history': history, 'assumptions': assumptions, 'cutoff': CUTOFF},
               'provenance': {'source': 'Artificial test fixture', 'source_url': 'https://www.sec.gov/', 'observed_on': '2026-12-10',
                              'available_on': CUTOFF, 'price_as_of': CUTOFF, 'financial_as_of': '2025-12-31',
                              'assumptions_as_of': CUTOFF, 'data_type': 'historical', 'verified': True,
                              'terms': 'Artificial software test', 'limitations': 'Not actual financial data'}}
    case = read_case()
    case['companies']['MSFT'] = company
    case['decision_date'] = CUTOFF
    r = run_case(case)
    assert r['companies']['MSFT']['available']
    assert r['investment']['valuation_consumed']['fair_value'] == r['companies']['MSFT']['fair_value']
    case['decision_date'] = '2026-10-31'
    assert not run_case(case)['companies']['MSFT']['available']
