"""Headless real Streamlit widgets; isolated saves, no live model calls."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from lab import storage


@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'LOCAL',tmp_path/'active-case.json')
    from lab import research_ui
    monkeypatch.setattr(research_ui, 'ROOT', tmp_path)
    import dotenv
    monkeypatch.setattr(dotenv,'load_dotenv',lambda *a,**k:False)
    a=AppTest.from_file(Path(__file__).resolve().parents[1]/'legacy/capstone_ui.py',default_timeout=30).run()
    assert not a.exception
    return a


def test_all_screens_load(app):
    for name in ['SEC company analysis','App AI & downloads','Company research','Valuation lab','Portfolio proposal','Personal goal','AI committee assistant','Evidence & replay']:
        app.radio(key='navigation').set_value(name).run()
        assert not app.exception, name


def test_invalid_shared_value_visible_after_real_form_submit(app):
    app.radio(key='navigation').set_value('Valuation lab').run()
    app.selectbox[0].set_value('MSFT').run()
    # Force invalid WACC/g pairing using the real form, preserving invalid evidence visibly.
    app.number_input[0].set_value(2.)
    app.number_input[1].set_value(3.)
    next(b for b in app.button if b.label=='Recalculate and save assumptions').click().run()
    assert not app.exception
    assert app.error
    app.radio(key='navigation').set_value('Portfolio proposal').run()
    assert not app.exception
    assert any('Shared valuation' in e.value for e in app.error)


def test_live_missing_key_ui_reports_error(app,monkeypatch):
    # load_dotenv cannot overwrite an explicitly empty environment variable.
    monkeypatch.setenv('GENAI_API_KEY','')
    app.radio(key='navigation').set_value('AI committee assistant').run()
    app.segmented_control(key='ai_access_mode').set_value('Purdue live API').run()
    next(b for b in app.button if b.label=='List models available to my Purdue account').click().run()
    assert not app.exception
    assert any('key missing' in e.value for e in app.error)


def test_setup_contains_download_links_upload_and_no_account_requirement(app):
    app.radio(key='navigation').set_value('App AI & downloads').run()
    assert not app.exception
    assert app.file_uploader
    assert any('No Purdue account' in str(x.value) for x in app.markdown)
    assert any('ordinary operating' in str(x.value).lower() for x in app.warning)
    links = app.get('link_button')
    assert any('ollama.com/download' in str(x.proto.url) for x in links)
    assert any('companyfacts/CIK0000789019.json' in str(x.proto.url) for x in links)


def test_restore_reference_replaces_changed_goal_and_recomputes(app):
    app.radio(key='navigation').set_value('Personal goal').run()
    balance=next(x for x in app.number_input if x.label=='Starting account balance ($)')
    balance.set_value(12345.)
    next(b for b in app.button if b.label=='Calculate and save funding scenarios').click().run()
    assert not app.exception
    assert app.session_state['case']['goal']['starting_balance']==12345.
    next(b for b in app.button if b.label=='Restore saved reference').click().run()
    assert not app.exception
    assert app.session_state['case']['goal']['starting_balance']==5000


def test_imported_single_phase_goal_still_operates(app):
    case=app.session_state['case']
    case['goal']['phases']=[{'months':None,'monthly_amount':1000}]
    app.session_state['case']=case
    app.radio(key='navigation').set_value('Personal goal').run()
    assert not app.exception


def test_sourced_forecast_connects_to_ai_without_december_comparison(app):
    """Artificial reviewed history exercises the actual forecast/connection buttons."""
    import json
    from lab.sec_data import source_links
    from lab.market_data import prices_from_csv
    from lab.assistant import evidence_packet
    from lab.workflow import run_case
    values={'revenue':1000.,'operating_income':200.,'pretax_income':180.,'income_tax':36.,
            'net_income':144.,'depreciation_amortization':40.,'operating_cash_flow':184.,
            'capex':50.,'cash':300.,'short_term_investments':20.,'current_assets':600.,
            'current_liabilities':200.,'assets':1500.,'liabilities':600.,'equity':900.,
            'common_equity':900.,'current_debt':20.,'noncurrent_debt':100.,'commercial_paper':0.,'shares':100.}
    data={'name':'Artificial UI fixture','ticker':'MSFT','cik':'0000001234','sic':'3571',
          'sicDescription':'Electronic Computers','analysis_cutoff':'2026-10-30',
          'history':[dict(values,period_end=f'{y}-12-31') for y in (2023,2024,2025)],
          'source_ledger':[], 'missing':[], 'metadata_note':'Artificial software fixture only',
          'source_links':source_links('1234'),
          'prices':prices_from_csv(b'Date,Close\n2026-10-30,10\n2026-12-01,999999\n','MSFT','https://finance.yahoo.com/quote/MSFT/history/')}
    app.session_state['sec_research']=data
    app.radio(key='navigation').set_value('SEC company analysis').run()
    assert not app.exception
    next(c for c in app.checkbox if c.label.startswith('I reviewed the SEC')).check()
    next(b for b in app.button if b.label=='Calculate DCF and reverse DCF').click().run()
    assert not app.exception
    assert app.session_state['sec_research']['calculation']['all_checks_pass']
    app.number_input(key='sec_stock_shock').set_value(-40.).run()
    next(b for b in app.button if b.label=='Use this company in the portfolio and AI workspace').click().run()
    assert not app.exception
    case=app.session_state['case']
    assert case['companies']['MSFT']['engine']=='ordinary_proforma'
    assert case['decision_date']=='2026-10-30'
    packet=evidence_packet(case,run_case(case))
    def scalars(value):
        if isinstance(value,dict):
            return [x for item in value.values() for x in scalars(item)]
        if isinstance(value,list):
            return [x for item in value for x in scalars(item)]
        return [value]
    assert 999999 not in scalars(packet)
    assert 999999 not in scalars(case)
    assert '2026-12-01' not in scalars(packet)
    assert packet['evidence']['MSFT.price']['historical_quote']['session_date']=='2026-10-30'
    app.radio(key='navigation').set_value('Valuation lab').run()
    assert not app.exception
