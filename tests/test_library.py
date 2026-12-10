"""Bundled real-data integrity, cross-component behavior and actual UI controls."""
from copy import deepcopy
import json
import math
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from lab.workspace import load_bundle
from lab.library_analysis import analyze,packet,company_result,DEFAULT_POLICY
from lab.storage import digest

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def state():
    return {'companies':deepcopy(load_bundle()[1]),'current_weights':{'VOO':.5,'QQQ':.3,'SCHD':.2},
      'target_weights':{'VOO':.45,'QQQ':.3,'SCHD':.2,'MSFT':.05},'capital':5000.,'horizon':5,
      'etf_scenarios':{'VOO':.07,'QQQ':.07,'SCHD':.07},'stock_shock':-.4,'etf_shock':-.3,
      'policy':deepcopy(DEFAULT_POLICY),'ai_records':[]}


def test_library_has_ten_three_year_sources_and_valid_models(state):
    assert set(state['companies'])=={'AAPL','NVDA','MSFT','GOOGL','AMZN','AVGO','META','LLY','TSLA','MU'}
    for t,c in state['companies'].items():
        assert len(c['history'])==len(c['filings'])==3,t
        assert all(f['form']=='10-K' and f['filed']<='2026-10-30' and 'sec.gov/' in f['sec_url'] for f in c['filings'])
        for row in c['history']:
            assert row['period_end']<'2026-10-30'
            assert row['assets']==pytest.approx(row['liabilities']+row['equity'],abs=.11)
            for field,value in row.items():
                if field=='period_end':continue
                entries=[s for s in c['sources'] if s['period_end']==row['period_end'] and s['field']==field]
                assert len(entries)==1 and entries[0]['value']==value,(t,field)
                assert entries[0]['filed']<='2026-10-30' and entries[0]['source_url'].startswith('https://')
        r=company_result(c,True)
        assert r['available'] and r['admissible'],(t,r)
        reverse=r['reverse_dcf']
        if reverse['status']=='solved':assert reverse['reproduced_price']==pytest.approx(c['prices']['historical']['price'],abs=1e-6)
        assert c['prices']['historical']['session_date']=='2026-10-30'
        assert c['prices']['comparison']['session_date']=='2026-12-01'
        assert c['historical_performance']['end_date']=='2026-10-30'


def test_rebalance_is_funded_and_consumes_changed_valuation(state):
    before=analyze(state)
    assert sum(r['trade_value'] for r in before['trades'])==pytest.approx(0,abs=1e-8)
    assert before['turnover']==pytest.approx(.05)
    assert any(c['check']=='MSFT margin of safety' for c in before['checks'])
    state['companies']['MSFT']['assumptions']['wacc']=.15
    after=analyze(state)
    assert after['companies']['MSFT']['fair_value']<before['companies']['MSFT']['fair_value']
    assert after['scenario_value']<before['scenario_value']
    assert after['case_hash']!=before['case_hash']
    state['companies']['MSFT']['assumptions']['terminal_growth']=.20
    invalid=analyze(state)
    assert invalid['signal']=='BLOCKED' and invalid['scenario_value'] is None
    assert 'MSFT' in invalid['errors'][0]


def test_december_cannot_change_valuation_hash_or_ai_packet(state):
    r=analyze(state);p=packet(state,r)
    for c in state['companies'].values():c['prices']['comparison']['price']=987654321.
    other=analyze(state)
    assert other['case_hash']==r['case_hash']
    assert packet(state,other)==p
    text=json.dumps(p)
    assert '2026-12-01' not in text and '987654321' not in text


def test_invalid_weights_cannot_produce_valid_scenario(state):
    state['target_weights']['MSFT']=.20
    r=analyze(state)
    assert r['signal']=='BLOCKED' and r['scenario_value'] is None

@pytest.fixture
def app(tmp_path,monkeypatch):
    import lab.workspace as ws
    import dotenv
    monkeypatch.setattr(ws,'WORKSPACE_PATH',tmp_path/'workspace.json')
    monkeypatch.setattr(dotenv,'load_dotenv',lambda *a,**k:False)
    monkeypatch.setenv('GENAI_MODEL','')
    monkeypatch.setenv('GENAI_API_KEY','')
    at=AppTest.from_file(ROOT/'streamlit_app.py',default_timeout=30).run()
    assert not at.exception
    return at


def test_main_has_no_uploader_and_all_ten_switch_cleanly(app):
    assert not app.file_uploader
    assert app.title[0].value=='Your portfolio'
    app.switch_page('app_pages/research.py').run()
    assert len(app.selectbox(key='selected_company').options)==10
    for ticker in load_bundle()[1]:
        app.selectbox(key='selected_company').set_value(ticker).run()
        assert not app.exception and not app.error,ticker
    for name in ['Historical financials','Sources & methodology']:
        app.segmented_control(key='company_view').set_value(name).run()
        assert not app.exception,name
        assert not app.file_uploader


def test_real_assumption_form_invalidates_portfolio_model(app):
    app.switch_page('app_pages/research.py').run()
    app.selectbox(key='selected_company').set_value('MSFT').run()
    app.number_input(key='MSFT_wacc').set_value(2.)
    app.number_input(key='MSFT_terminal_growth').set_value(3.)
    next(b for b in app.button if b.label=='Recalculate & save').click().run()
    assert app.error and not app.exception
    state=app.session_state['investment_workspace']
    state['target_weights']={'VOO':.45,'QQQ':.3,'SCHD':.2,'MSFT':.05}
    app.switch_page('app_pages/portfolio.py').run()
    assert not app.exception
    assert any('BLOCKED' in e.value for e in app.error)


def test_help_has_purdue_and_fixed_library_no_upload(app,monkeypatch):
    next(b for b in app.button if b.label=='Help & AI').click().run()
    assert not app.exception and not app.file_uploader
    assert any('ten bundled companies' in x.value for x in app.markdown)
    next(b for b in app.button if b.label=='Connect and find models').click().run()
    assert not app.exception
    assert any('key missing' in e.value for e in app.error)


def test_saved_forecast_survives_reload_but_raw_facts_do_not(app,tmp_path):
    import lab.workspace as ws
    state=app.session_state['investment_workspace']
    state['companies']['AAPL']['assumptions']['wacc']=.12
    state['companies']['AAPL']['assumptions_authored_at_utc']='2026-12-10T18:00:00+00:00'
    state['companies']['AAPL']['history'][-1]['revenue']=999999.
    state['companies']['EXTRA']={'name':'Removed custom company'}
    state['custom_company']='EXTRA'
    state['target_weights']={'VOO':.5,'QQQ':.3,'SCHD':.2}
    ws.WORKSPACE_PATH.write_text(json.dumps(state))
    reloaded=AppTest.from_file(ROOT/'streamlit_app.py',default_timeout=30).run()
    assert not reloaded.exception
    saved=reloaded.session_state['investment_workspace']
    assert saved['companies']['AAPL']['assumptions']['wacc']==.12
    assert saved['companies']['AAPL']['history'][-1]['revenue']==load_bundle()[1]['AAPL']['history'][-1]['revenue']
    assert 'EXTRA' not in saved['companies'] and 'custom_company' not in saved


def test_reset_forecast_persists_after_new_session(app):
    import lab.workspace as ws
    app.switch_page('app_pages/research.py').run()
    app.number_input(key='AAPL_wacc').set_value(12.)
    next(b for b in app.button if b.label=='Recalculate & save').click().run()
    assert app.session_state['investment_workspace']['companies']['AAPL']['assumptions']['wacc']==.12
    next(b for b in app.button if b.label=='Reset this forecast').click().run()
    assert not app.exception
    reloaded=AppTest.from_file(ROOT/'streamlit_app.py',default_timeout=30).run()
    assert reloaded.session_state['investment_workspace']['companies']['AAPL']['assumptions']['wacc']==.1


def test_addition_explanations_show_actual_price_value_and_rule(state):
    from lab.library_analysis import addition_price_checks
    state['policy']['minimum_margin_of_safety']=0.
    state['target_weights']={'VOO':.3,'QQQ':.3,'SCHD':.2,'NVDA':.1,'GOOGL':.1}
    result=analyze(state)
    comparisons=addition_price_checks(state,result)
    assert {r['ticker'] for r in comparisons}=={'NVDA','GOOGL'}
    for row in comparisons:
        assert not row['passed']
        assert row['maximum_buy_price']==row['dcf_value']
        assert f"${row['october_price']:,.2f}" in row['explanation']
        assert f"${row['dcf_value']:,.2f}" in row['explanation']
        assert 'above the calculated DCF value' in row['explanation']
    # A price below DCF can still fail a positive required safety buffer.
    state['policy']['minimum_margin_of_safety']=.2
    state['companies']['NVDA']['prices']['historical']['price']=result['companies']['NVDA']['fair_value']*.9
    second=addition_price_checks(state,analyze(state))
    nvda=next(r for r in second if r['ticker']=='NVDA')
    assert not nvda['passed'] and 'discount is smaller' in nvda['explanation']
    assert nvda['maximum_buy_price']==pytest.approx(nvda['dcf_value']*.8)
    state['companies']['NVDA']['prices']['historical']['price']=nvda['dcf_value']*.7
    assert next(r for r in addition_price_checks(state,analyze(state)) if r['ticker']=='NVDA')['passed']


def test_portfolio_visibly_explains_nvda_and_googl_review(app):
    state=app.session_state['investment_workspace']
    state['target_weights']={'VOO':.3,'QQQ':.3,'SCHD':.2,'NVDA':.1,'GOOGL':.1}
    app.run()
    assert not app.exception
    frames=[e.value for e in app.dataframe if 'Calculated DCF / share' in e.value.columns]
    assert len(frames)==1 and set(frames[0]['Stock'])=={'NVDA','GOOGL'}
    assert any('NVDA: the October 30 price of $204.64' in w.value for w in app.warning)
    assert any('GOOGL: the October 30 price of $279.84' in w.value for w in app.warning)


def test_negative_safety_margin_allows_premium_and_still_enforces_ceiling(state):
    from lab.library_analysis import addition_price_checks
    state['target_weights']={'VOO':.45,'QQQ':.3,'SCHD':.2,'MSFT':.05}
    assert state['policy']['minimum_margin_of_safety']==-.5
    original=analyze(state)
    fair=original['companies']['MSFT']['fair_value']
    original_hash=original['case_hash']
    for multiple,passed in [(1.4,True),(1.5,True),(1.51,False)]:
        state['companies']['MSFT']['prices']['historical']['price']=fair*multiple
        result=analyze(state)
        check=next(c for c in result['checks'] if c['check']=='MSFT margin of safety')
        comparison=addition_price_checks(state,result)[0]
        assert check['pass'] is passed
        assert comparison['passed'] is passed
        assert comparison['maximum_buy_price']==pytest.approx(fair*1.5)
        assert 'allows a price up to 50% above DCF value' in comparison['explanation']
        assert result['case_hash']!=original_hash
    state['policy']['max_stock_weight']=-.5
    assert analyze(state)['signal']=='BLOCKED'


def test_negative_margin_is_visible_and_editable_without_reset_on_rerun(app):
    margin=next(n for n in app.number_input if n.label=='Minimum margin of safety for additions (%)')
    assert margin.value==-50.
    margin.set_value(-25.)
    next(b for b in app.button if b.label=='Save portfolio settings').click().run()
    assert not app.exception
    assert app.session_state['investment_workspace']['policy']['minimum_margin_of_safety']==-.25
    app.run()
    assert app.session_state['investment_workspace']['policy']['minimum_margin_of_safety']==-.25
