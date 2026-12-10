"""Headless real Streamlit widgets; isolated saves, no live model calls."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from lab import storage


@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'LOCAL',tmp_path/'active-case.json')
    import dotenv
    monkeypatch.setattr(dotenv,'load_dotenv',lambda *a,**k:False)
    a=AppTest.from_file(Path(__file__).resolve().parents[1]/'streamlit_app.py',default_timeout=30).run()
    assert not a.exception
    return a


def test_all_screens_load(app):
    for name in ['Company research','Valuation lab','Portfolio proposal','Personal goal','AI committee assistant','Evidence & replay']:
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
    next(b for b in app.button if b.label=='List models available to my Purdue account').click().run()
    assert not app.exception
    assert any('key missing' in e.value for e in app.error)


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
