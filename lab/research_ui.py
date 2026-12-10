"""SEC research and setup screens. Help works without any AI/model account."""
from copy import deepcopy
from datetime import datetime, timezone, date
import json
from urllib.parse import urlparse
import pandas as pd
import streamlit as st
from .company_scope import SCOPE_NOTICE
from .sec_data import (CUTOFF, COMPARISON, FIELDS, REQUIRED, SourceError, resolve_cik,
                       cik_text, source_links, fetch_company, extract_history, uploaded_fingerprint)
from .market_data import fetch_prices, prices_from_csv
from .proforma import starting_assumptions, project, reverse_dcf, ASSUMPTION_LABELS
from .storage import ROOT, write_case, digest

KNOWN_CIK = {'MSFT': '0000789019', 'AAPL': '0000320193', 'NVDA': '0001045810', 'COHR': '0000820318'}


@st.cache_data(ttl=3600, max_entries=50, show_spinner=False)
def cached_sec(cik):
    return fetch_company(cik)


@st.cache_data(ttl=3600, max_entries=50, show_spinner=False)
def cached_cik(query):
    return resolve_cik(query)


@st.cache_data(ttl=3600, max_entries=50, show_spinner=False)
def cached_prices(ticker):
    return fetch_prices(ticker)


def load_research():
    if 'sec_research' not in st.session_state:
        path = ROOT/'local/sec-research.json'
        try:
            data = json.loads(path.read_text()) if path.exists() else None
            if data and (not isinstance(data, dict) or data.get('analysis_cutoff') != CUTOFF):
                data = None
        except (ValueError, OSError):
            data = None
        st.session_state.sec_research = data
    return st.session_state.sec_research


def save_research(data):
    write_case(data, ROOT/'local/sec-research.json')
    st.session_state.sec_research = data


def download_help(key='help'):
    """Direct websites + actual upload control; no generated instructions needed."""
    data = load_research()
    ticker = st.text_input('Company ticker', value=(data or {}).get('ticker', 'MSFT'), key=key+'_ticker').strip().upper()
    st.link_button('Find company on SEC', 'https://www.sec.gov/edgar/browse/?CIK='+ticker+'&owner=exclude', width='stretch')
    cik = st.text_input('SEC CIK (shown on the company page)', value=(data or {}).get('cik', KNOWN_CIK.get(ticker, '')), key=key+'_cik')
    st.caption('For the four original companies the CIK fills automatically. For another company, copy its CIK from the SEC page; no account or key is needed.')
    if st.button('Load three annual years from SEC', key=key+'_fetch', type='primary'):
        try:
            resolved = cik_text(cik) if cik.strip() else cached_cik(ticker)
            with st.spinner('Loading annual SEC facts filed by October 30…'):
                facts, submissions = cached_sec(resolved)
                imported = extract_history(facts, submissions)
                if ticker and ticker not in imported['tickers']:
                    raise SourceError('Ticker does not match the SEC company details. Use the correct ticker/CIK pair.')
                imported.update(ticker=ticker, input_method='SEC automatic download')
                save_research(imported)
            st.success('SEC history loaded. Review it in SEC company analysis.')
        except (ValueError, KeyError, TypeError) as exc:
            st.error(str(exc))
            st.info('Use the download buttons below, save both JSON files, then upload both together. These instructions do not need an AI connection.')
    with st.container(border=True):
        st.subheader('If SEC automatic loading fails')
        st.write('1. Click SEC financial data JSON below. Press Ctrl+S (Windows) or Command+S (Mac) and save as financials.json. Then open SEC company details JSON and save as company.json. Keep the .json extensions and use the same company for both.')
        if cik.strip():
            try:
                for label, url in source_links(cik).items():
                    st.link_button('Open '+label, url, key=key+'_'+label, width='stretch')
            except SourceError as exc:
                st.warning(str(exc))
        else:
            st.info('Enter the company CIK above to show its two direct JSON download buttons.')
        st.write('2. Return here. Click Browse files below and select both JSON files at once, or drag both files into the box.')
        uploads = st.file_uploader('Add the two downloaded SEC JSON files', type=['json'], accept_multiple_files=True, key=key+'_uploads')
        st.write('3. Click Import SEC files. Then open SEC company analysis to review the extracted statements and edit forecasts.')
        if st.button('Import SEC files', key=key+'_import', disabled=not uploads):
            try:
                if len(uploads) != 2:
                    raise SourceError('Select exactly two files: financial data JSON and company details JSON.')
                if any(u.size > 30_000_000 for u in uploads):
                    raise SourceError('Each SEC file must be smaller than 30 MB.')
                documents = [json.loads(u.getvalue()) for u in uploads]
                facts = next((d for d in documents if isinstance(d, dict) and 'facts' in d), None)
                submissions = next((d for d in documents if isinstance(d, dict) and 'filings' in d), None)
                imported = extract_history(facts, submissions)
                if ticker not in imported['tickers']:
                    raise SourceError('Ticker does not match the uploaded SEC company details.')
                imported.update(ticker=ticker, input_method='User-uploaded SEC JSON',
                                uploaded_files=[{'filename': u.name, 'sha256': uploaded_fingerprint(u.getvalue())} for u in uploads])
                save_research(imported)
                st.success('SEC files imported. Open SEC company analysis in the sidebar.')
            except (ValueError, KeyError, TypeError, StopIteration) as exc:
                st.error('Import stopped: '+str(exc))
        st.caption('Use SEC structured JSON for automatic extraction. PDF, HTML and scanned reports are not automatically parsed. If SEC is also blocked in your browser, obtain the official files on another connection; the app will not invent values.')


def render_setup():
    st.write('Start with company data. AI is optional for financial calculations and download help. No Purdue account, paid data plan or AI API key is required for the SEC research workflow.')
    with st.container(border=True):
        st.subheader('Optional AI: local Ollama')
        st.write('1. Click Download Ollama, choose your operating system, install it and open it.')
        st.link_button('Download Ollama', 'https://ollama.com/download', width='stretch')
        st.write('2. In Ollama, download a local model. Qwen3 8B is one option (about 5.2 GB); use a smaller local model if your computer cannot run it. Avoid models labeled cloud.')
        st.link_button('Open Qwen3 model page', 'https://ollama.com/library/qwen3:8b', width='stretch')
        st.caption('Terminal alternative: run the following command once. It downloads a model; the app never installs software or starts a paid service for you.')
        st.code('ollama pull qwen3:8b', language='bash')
        st.write('3. Leave Ollama open. In this app choose AI committee assistant → Local Ollama → Find installed local models → Generate committee briefing.')
        st.caption('Local Ollama needs no account or API key. Speed and model quality depend on your hardware. The selected model must pass the same evidence guard. On Linux, run ollama serve if the local service is not running.')
        st.info('Run this app and Ollama on the same computer. A remotely hosted copy cannot reach Ollama on a visitor’s laptop. Manual paste remains available for remote users.')
        st.write('Prefer no installation? Select Manual paste in AI committee assistant, download its exact prompt, use an AI system you already have access to, and paste its actual response. Provider access and free-use limits vary.')
    st.subheader('Get SEC company data')
    download_help('setup')
    st.subheader('Prices without an API key')
    st.write('SEC company analysis has a Load closing prices button. It requests October 30 and December 1 closes from Yahoo Finance without a key. If unavailable, use its historical-price website button and upload a CSV containing Date and Close columns for both dates. The December price stays separate from the historical valuation and AI evidence.')
    st.subheader('Install this app')
    st.link_button('Open project and installation README', 'https://github.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab', width='stretch')
    st.code('python3.11 -m venv .venv\nsource .venv/bin/activate\npython -m pip install -r requirements.lock.txt\npython -m streamlit run streamlit_app.py', language='bash')
    st.caption('Run these commands from the downloaded project folder. Windows activation: .venv\\Scripts\\activate. Initial installation and source downloads need internet. Existing synthetic examples remain labeled software demonstrations.')


def _missing_editor(data):
    missing = []
    for row in data['history']:
        for field in REQUIRED:
            if row.get(field) is None:
                missing.append({'period_end': row['period_end'], 'field': field, 'value_million': None,
                                'SEC_source_URL': '', 'filing_date': '', 'statement_note_or_tag': ''})
    if not missing:
        return False
    st.warning('Some reported items could not be mapped automatically. Enter only values you verified in the SEC filing, including a sourced zero where an item is absent. Missing values are never treated as zero.')
    with st.form('missing_'+digest(data)[:12]):
        filled = st.data_editor(pd.DataFrame(missing), disabled=['period_end', 'field'], hide_index=True,
                                alt='Missing annual SEC fields and required source references')
        if st.form_submit_button('Save verified missing values'):
            try:
                updated = deepcopy(data)
                for item in filled.to_dict('records'):
                    if item['value_million'] is None or pd.isna(item['value_million']):
                        continue
                    value = float(item['value_million'])
                    if not pd.notna(value) or abs(value) == float('inf'):
                        raise SourceError('Use finite numbers only.')
                    url = str(item['SEC_source_URL']).strip()
                    parsed = urlparse(url)
                    filed = str(item['filing_date']).strip()
                    if parsed.scheme != 'https' or parsed.hostname not in ('sec.gov', 'www.sec.gov') or '/Archives/edgar/' not in parsed.path:
                        raise SourceError('Each manual value needs its SEC filing URL under sec.gov/Archives/edgar/.')
                    if date.fromisoformat(filed) >= date.fromisoformat(CUTOFF):
                        raise SourceError('Manual source filing dates must precede October 30. Same-day acceptance requires automatic verification.')
                    if not str(item['statement_note_or_tag']).strip():
                        raise SourceError('Identify the statement, note or XBRL tag for each manual value.')
                    row = next(r for r in updated['history'] if r['period_end'] == item['period_end'])
                    row[item['field']] = value
                    updated['source_ledger'].append({'field': item['field'], 'value': value, 'unit': 'million shares' if item['field'] == 'shares' else 'USD million',
                                                    'period_end': item['period_end'], 'filed': filed, 'source_url': url,
                                                    'tag': item['statement_note_or_tag'], 'method': 'Human-entered missing value; not independently verified by software'})
                updated['missing'] = [r['period_end']+' / '+k for r in updated['history'] for k in REQUIRED if r.get(k) is None]
                updated.pop('calculation', None)
                save_research(updated)
                st.rerun()
            except (ValueError, KeyError, TypeError) as exc:
                st.error(str(exc))
    return True


def render_research(case, apply_case):
    st.write('Load three annual years, review their SEC sources, edit forecast assumptions, and calculate an October 30 valuation. The December 1 close is a separate later comparison.')
    data = load_research()
    with st.expander('Load another company / SEC download and upload help', expanded=data is None):
        download_help('research')
    data = load_research()
    if not data:
        st.info('Load a company above. No synthetic financial history is filled in.')
        return
    st.subheader(data['name']+' ('+data['ticker']+')')
    st.caption('Information cutoff: October 30, 2026, 4:00 PM Eastern. November 1 is Sunday. This is a retrospective valuation prepared now, not a prediction actually published in October.')
    groups = {
        'Income statements': ['revenue', 'operating_income', 'pretax_income', 'income_tax', 'net_income'],
        'Balance sheets': ['cash', 'short_term_investments', 'current_assets', 'current_liabilities', 'assets', 'liabilities', 'equity', 'current_debt', 'noncurrent_debt', 'commercial_paper', 'shares'],
        'Cash-flow statements — selected reported lines': ['operating_cash_flow', 'depreciation_amortization', 'capex'],
    }
    for title, fields in groups.items():
        with st.expander(title, expanded=True):
            table = pd.DataFrame(data['history']).set_index('period_end')[fields].T
            st.dataframe(table, alt='Three annual years of '+title.lower()+', in millions; shares in million shares')
    st.caption('These are normalized selected statement lines, not a reproduction of every line in the filing. Blank entries need sourced review; custom XBRL tags may require manual mapping.')
    with st.expander('Exact sources and original units'):
        st.dataframe(pd.DataFrame(data['source_ledger']), hide_index=True, alt='SEC facts with tags, periods, filing dates, original units and source URLs')
        st.write(data['metadata_note'])
    if _missing_editor(data):
        st.info('Complete the missing annual values before creating the forecast.')
        return
    st.subheader('Closing prices')
    url = 'https://finance.yahoo.com/quote/'+data['ticker'].replace('.', '-')+'/history/'
    if st.button('Load closing prices — no key', type='primary'):
        try:
            updated = deepcopy(data)
            with st.spinner('Requesting the two exact closing prices…'):
                updated['prices'] = cached_prices(data['ticker'])
            updated.pop('calculation', None)
            save_research(updated)
            st.rerun()
        except SourceError as exc:
            st.error(str(exc))
    with st.expander('Price download failed? Add a CSV'):
        st.link_button('Open Yahoo historical prices', url, width='stretch')
        st.write('Choose a date range covering October 30 through December 1, 2026. If a CSV download is available, save it and upload it below. If the provider requires a subscription to download, do not pay: copy the two displayed Date and Close rows into the free template below, save as CSV, and cite the page.')
        st.download_button('Download price CSV template', 'Date,Close\n2026-10-30,\n2026-12-01,\n', 'closing-prices-template.csv', 'text/csv')
        uploaded = st.file_uploader('Upload historical-price CSV', type=['csv'], key='prices_csv')
        source = st.text_input('Price source website URL', value=url)
        if st.button('Import price CSV', disabled=uploaded is None):
            try:
                if uploaded.size > 1_000_000:
                    raise SourceError('Price CSV must be smaller than 1 MB.')
                updated = deepcopy(data)
                updated['prices'] = prices_from_csv(uploaded.getvalue(), data['ticker'], source)
                updated.pop('calculation', None)
                save_research(updated)
                st.rerun()
            except SourceError as exc:
                st.error(str(exc))
    prices = data.get('prices')
    if not prices:
        st.info('Load the two prices before running the valuation.')
        return
    st.metric('Historical close — October 30', f"${prices['historical']['price']:,.2f}")
    st.caption('The December 1 comparison price is hidden until after the historical valuation is calculated. It is not sent to the analyst AI.')
    with st.expander('Historical quote source and timestamp'):
        st.json(prices['historical'])
    st.subheader('Edit forecast assumptions')
    try:
        defaults = data.get('assumptions') or starting_assumptions(data['history'])
    except (ValueError, TypeError, KeyError) as exc:
        st.error(str(exc))
        return
    st.caption('Starting ratios use the latest annual statements; revenue growth uses the CAGR between the oldest and newest annual observations. WACC 10%, terminal growth 2.5% and zero payout are editable software presets awaiting your judgment, not sourced company forecasts. Other claims start from reported total less common equity where available; review preferred stock and leases. Ratios use an aggregate model, not a detailed operating-segment forecast.')
    with st.form('forecast_'+digest(data['history'])[:12]):
        assumptions = {}
        for field, label in ASSUMPTION_LABELS.items():
            assumptions[field] = st.number_input(label, value=float(defaults[field]*100), key='forecast_'+field)/100
        assumptions['years'] = st.number_input('Forecast years', min_value=3, max_value=10, value=int(defaults['years']))
        assumptions['other_claims_million'] = st.number_input('Additional net claims ($m): preferred stock, NCI, leases/other claims not already in debt', value=float(defaults['other_claims_million']))
        reviewed = st.checkbox('I reviewed the SEC mappings, debt components, common-share split basis, excess-cash assumption and forecast assumptions')
        if st.form_submit_button('Calculate DCF and reverse DCF', type='primary'):
            if not reviewed:
                st.error('Review the inputs and check the confirmation before calculating.')
            else:
                try:
                    updated = deepcopy(data)
                    calculated = project(data['history'], assumptions, CUTOFF)
                    calculated['reverse_dcf'] = reverse_dcf(data['history'], assumptions, prices['historical']['price'], CUTOFF)
                    updated.update(assumptions=assumptions, calculation=calculated,
                                   calculated_at_utc=datetime.now(timezone.utc).isoformat())
                    save_research(updated)
                    st.rerun()
                except (ValueError, KeyError, TypeError, OverflowError) as exc:
                    st.error('Valuation stopped: '+str(exc))
    calculated = data.get('calculation')
    if not calculated:
        return
    st.subheader('Historical valuation and later comparison')
    st.metric('DCF intrinsic value per share — as of October 30', f"${calculated['valuation']['per_share']:,.2f}")
    st.metric('Current price as of December 1, 2026 — comparison', f"${prices['comparison']['price']:,.2f}")
    st.caption('December comparison is labeled current as of December 1, 2026; it is not a live quote. One month of price movement does not establish DCF accuracy.')
    reverse = calculated['reverse_dcf']
    if reverse['status'] == 'solved':
        st.metric('October price implies annual revenue growth of', f"{reverse['implied_revenue_growth']:.2%}")
        if not reverse['funding_checks_pass']:
            st.warning('Reverse-DCF solution requires a forecast that fails funding/balance checks. It is diagnostic only.')
    else:
        st.warning('Reverse DCF: '+reverse['status'])
    for check in calculated['checks']:
        (st.success if check['pass'] else st.error)(check['check'])
    st.dataframe(pd.DataFrame(calculated['statements']), hide_index=True, alt='Editable-assumption forecast of income, balance sheets, cash flows and FCFF, in USD millions')
    for limitation in calculated['limitations']:
        st.caption(limitation)
    st.download_button('Download sourced research and actual results', json.dumps(data, indent=2, allow_nan=False), data['ticker']+'-sec-research.json', 'application/json')
    shock = st.number_input('Hypothetical adverse stock shock for portfolio checks (%)', min_value=-100., max_value=0., value=None, placeholder='Enter your scenario assumption', key='sec_stock_shock')
    st.caption('This is a user-supplied stress scenario, not a historical return or a prediction. It is required only to connect the stock to the portfolio workspace.')
    if st.button('Use this company in the portfolio and AI workspace', disabled=not calculated['all_checks_pass'] or shock is None):
        updated_case = deepcopy(case)
        latest = data['history'][-1]
        company = {'ticker': data['ticker'], 'name': data['name'], 'company_type': 'ordinary',
                   'sic': data['sic'], 'sicDescription': data['sicDescription'],
                   'currency': 'USD', 'units': 'millions', 'engine': 'ordinary_proforma',
                   'reference_price': prices['historical']['price'],
                   'model': {'history': data['history'], 'assumptions': data['assumptions'], 'cutoff': CUTOFF},
                   'source_ledger': data['source_ledger'], 'historical_quote': prices['historical'],
                   'provenance': {'source': 'SEC annual facts plus reviewed analyst forecast; historical Yahoo/user-supplied quote',
                                  'source_url': data['source_links']['Company filings'], 'observed_on': date.today().isoformat(),
                                  'available_on': CUTOFF, 'price_as_of': CUTOFF, 'financial_as_of': latest['period_end'],
                                  'assumptions_as_of': CUTOFF, 'data_type': 'historical', 'verified': True,
                                  'assumptions_authored_at_utc': data['calculated_at_utc'],
                                  'terms': 'SEC financial facts with original sources; single-price research observations. Raw vendor history is not redistributed.',
                                  'limitations': 'Retrospective assumptions authored and reviewed now, not published in October. Latest annual statements only; no later quarterly updates. '+ ' '.join(calculated['limitations'])}}
        updated_case['companies'][data['ticker']] = company
        updated_case['selected'] = [data['ticker']]
        updated_case['decision_date'] = CUTOFF
        updated_case['proposal']['ticker'] = data['ticker']
        updated_case['portfolio']['asset_types'][data['ticker']] = 'stock'
        updated_case['portfolio']['shocks'][data['ticker']] = shock/100
        apply_case(updated_case)
