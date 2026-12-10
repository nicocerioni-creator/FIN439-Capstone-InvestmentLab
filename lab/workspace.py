"""Shared state for the two-page app; bundled facts never depend on live SEC access."""
from copy import deepcopy
import json
import os
from pathlib import Path
import streamlit as st
from .storage import ROOT, write_case, digest
from .proforma import project, reverse_dcf
from .assistant import AIError, list_models
from .library_analysis import DEFAULT_POLICY

WORKSPACE_PATH = ROOT/'local/investment-workspace.json'


def load_bundle():
    manifest_path = ROOT/'cases/sp500-universe.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {'companies': [], 'selection_status': 'Source verification in progress'}
    companies = {}
    for item in manifest['companies']:
        p = ROOT/item['file']
        if p.is_file():
            data = json.loads(p.read_text())
            companies[data['ticker']] = data
    return manifest, companies


def initialize_workspace():
    manifest, bundle = load_bundle()
    if 'investment_workspace' not in st.session_state:
        path = WORKSPACE_PATH
        try:
            saved = json.loads(path.read_text()) if path.exists() else {}
        except (ValueError, OSError):
            saved = {}
        st.session_state.investment_workspace = {
            'schema_version': 1, 'companies': deepcopy(bundle),
            'current_weights': {'VOO': .5, 'QQQ': .3, 'SCHD': .2},
            'target_weights': {'VOO': .5, 'QQQ': .3, 'SCHD': .2},
            'capital': 5000., 'horizon': 5, 'ai_records': [],
            'etf_scenarios': {'VOO': .07, 'QQQ': .07, 'SCHD': .07},
            'stock_shock': -.4, 'etf_shock': -.3,
            **saved,
        }
        # Reload immutable facts from the checked library. Only the user's
        # explicitly authored assumptions survive a library refresh.
        state = st.session_state.investment_workspace
        previous = state.get('companies', {})
        state['companies'] = deepcopy(bundle)
        for ticker, company in state['companies'].items():
            prior = previous.get(ticker, {})
            if prior.get('assumptions_authored_at_utc'):
                company['assumptions'] = prior['assumptions']
                company['assumptions_authored_at_utc'] = prior['assumptions_authored_at_utc']
    # Bring in newly verified bundled names without resetting user assumptions.
    state = st.session_state.investment_workspace
    if state.get('policy_defaults_version',1) < 2:
        state.setdefault('policy',deepcopy(DEFAULT_POLICY))
        if state['policy'].get('minimum_margin_of_safety') == 0.:
            state['policy']['minimum_margin_of_safety'] = DEFAULT_POLICY['minimum_margin_of_safety']
        state['policy_defaults_version'] = 2
        write_case(state, WORKSPACE_PATH)
    state.pop('custom_company', None)
    state['companies'] = {ticker: data for ticker, data in state['companies'].items() if ticker in bundle}
    for ticker, data in bundle.items():
        state['companies'].setdefault(ticker, deepcopy(data))
    st.session_state.universe_manifest = manifest


def workspace():
    return st.session_state.investment_workspace


def save_workspace():
    write_case(workspace(), WORKSPACE_PATH)


def calculate(company):
    result = project(company['history'], company['assumptions'], '2026-10-30')
    result['reverse_dcf'] = reverse_dcf(company['history'], company['assumptions'], company['prices']['historical']['price'])
    return result


@st.dialog('Help & Purdue AI', width='medium')
def show_help():
    st.subheader('Start here')
    st.write('Portfolio lets you change allocations. Company research lets you select one of the preloaded companies and edit its forecasts. Your edits save on this computer.')
    st.subheader('Connect Purdue AI')
    st.link_button('Open Purdue GenAI Studio', 'https://genai.rcac.purdue.edu/', width='stretch')
    st.write('In Studio: avatar → Settings → Account → API Keys. Copy your key into the password box below. It stays in this browser session; it is never included in downloads or source files.')
    key = st.text_input('Purdue API key', type='password', key='purdue_session_key')
    st.caption('An existing private GENAI_API_KEY in .env also works. Do not paste a key into chat.')
    if st.button('Connect and find models', type='primary'):
        try:
            st.session_state.purdue_models = list_models(api_key=key or None)
            st.session_state['_purdue_api_key'] = key
            if not st.session_state.get('purdue_model'):
                st.session_state.purdue_model = 'gpt-oss:120b' if 'gpt-oss:120b' in st.session_state.purdue_models else st.session_state.purdue_models[0]
            st.success('Connected. Choose a model below.')
        except AIError as exc:
            st.error(str(exc))
    models = st.session_state.get('purdue_models', [])
    if models:
        selected = st.selectbox('Purdue model', models, index=models.index(st.session_state.get('purdue_model')) if st.session_state.get('purdue_model') in models else 0, key='purdue_selected_model')
        st.session_state.purdue_model = selected
    st.subheader('The company library')
    st.write('Choose from the ten bundled companies. Their historical financials and dated prices are included; no filing downloads, uploads, or SEC connection are required to use them.')
    st.caption('This model covers ordinary operating companies. Banks, insurers, REITs and funds are excluded from company valuation.')
