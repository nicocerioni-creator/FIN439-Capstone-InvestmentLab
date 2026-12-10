"""Integrated financial research app; financial decisions remain deterministic."""
from copy import deepcopy
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path

from dotenv import load_dotenv
import pandas as pd
import streamlit as st
from lab.storage import ROOT, REFERENCE, LOCAL, read_case, write_case, digest
from lab.workflow import run_case
from lab.valuation import sensitivity
from lab.portfolio import contribution_check
from lab.report import markdown_report
from lab.company_scope import SCOPE_NOTICE, COMPANY_TYPES, scope_error
from lab.research_ui import render_setup, render_research
from lab.assistant import (AIError, QUESTION, evidence_packet, build_prompt, list_models,
                           call_purdue, call_local, list_local_models, make_record, validate_output, committee_status)

load_dotenv(ROOT/'.env', override=True)
st.set_page_config(page_title='Investment Research & Portfolio Lab', page_icon=':material/finance:', layout='wide')


def apply(case):
    # Validate before replacing the saved active case; calculations always rerun.
    run_case(case)
    write_case(case)
    st.session_state.case = case
    st.session_state.revision += 1
    st.rerun()


if 'case' not in st.session_state:
    try:
        st.session_state.case = read_case(LOCAL if LOCAL.exists() else REFERENCE)
        run_case(st.session_state.case)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        st.warning(f'Could not restore local case; reference loaded. {exc}')
        st.session_state.case = read_case()
    st.session_state.revision = 0
    st.session_state.ai_records = []
    record_path = ROOT/'local/ai-record-latest.json'
    if record_path.exists():
        try:
            saved_record = json.loads(record_path.read_text())
            if isinstance(saved_record, dict) and all(k in saved_record for k in ('case_hash','validation','raw_output','packet','exact_prompt','mode')):
                saved_record['validation'] = validate_output(saved_record['raw_output'], saved_record['packet'])
                st.session_state.ai_records = [saved_record]
        except (ValueError, OSError, TypeError):
            st.warning('Saved AI record could not be restored; no AI evidence accepted.')
case = st.session_state.case
rev = str(st.session_state.revision)

with st.sidebar:
    st.markdown('### :material/finance: Portfolio Lab')
    st.caption('FIN 43900 · Nicolas Cerioni')
    view = st.radio('Workspace', ['SEC company analysis', 'App AI & downloads', 'Overview', 'Company research', 'Valuation lab', 'Portfolio proposal', 'Personal goal', 'AI committee assistant', 'Evidence & replay'], key='navigation')
    st.divider()
    st.caption('ACTIVE CASE')
    st.write(case['name'])
    st.caption('Decision date: '+case['decision_date'])
    st.caption('Input fingerprint: '+digest(case)[:12])
    if st.button('Restore saved reference', icon=':material/restart_alt:', width='stretch'):
        apply(read_case())
    st.caption('Applied changes save locally and survive refresh. Reference file stays reproducible.')
    st.divider()
    st.caption('Research tool · no trades · no advice')

st.caption('PERSONAL INVESTING / RESEARCH / COMMITTEE REVIEW')
st.title({'SEC company analysis': 'SEC company analysis', 'App AI & downloads': 'App AI Requirements and Download Instructions', 'Overview': 'Investment Research & Portfolio Lab', 'Company research': 'Compare the evidence', 'Valuation lab': 'Test what the price assumes', 'Portfolio proposal': 'From valuation to allocation', 'Personal goal': 'Build toward the long-term goal', 'AI committee assistant': 'Challenge the investment case', 'Evidence & replay': 'Evidence you can reproduce'}[view])
st.warning(SCOPE_NOTICE, title='Ordinary operating companies only')
try:
    result = run_case(case)
except (ValueError, TypeError, KeyError) as exc:
    st.error(f'Active case cannot support a decision: {exc}. Restore the reference or correct the case JSON.')
    st.stop()
inv = result['investment']
packet = evidence_packet(case, result)
for record in st.session_state.ai_records:
    if record.get('case_hash') == result['case_hash']:
        record['validation'] = validate_output(record.get('raw_output', ''), packet)
current_records = [r for r in st.session_state.ai_records if r['case_hash'] == result['case_hash'] and r['validation']['accepted']]
if view not in ('SEC company analysis', 'App AI & downloads'):
    st.warning('Provisional analysis · analyst review pending. The saved reference mixes a dated COHR model with explicitly synthetic company examples. Loading SEC research does not replace the active case until you connect it to this workspace.' if all(c.get('engine') != 'ordinary_proforma' for c in case['companies'].values()) else 'Retrospective SEC-based analysis · analyst review pending. December comparison prices do not enter this historical committee packet.')

if view == 'SEC company analysis':
    render_research(case, apply)

elif view == 'App AI & downloads':
    render_setup()

elif view == 'Overview':
    st.write('For a personal long-term investor: compare company assumptions, screen a funded stock addition, and identify what evidence is missing before committing money.')
    a, b, c, d = st.columns(4)
    target = result['companies'][case['proposal']['ticker']]
    a.metric('Companies', len(result['companies']))
    b.metric('Addition', f"{case['proposal']['amount']:.1%}", delta=case['proposal']['ticker'], delta_color='off')
    c.metric('Funding', case['proposal']['source'])
    d.metric('Admitted', sum(r['admissible'] for r in result['companies'].values()))
    left, right = st.columns([1.3, 1])
    with left, st.container(border=True):
        st.subheader('Investment screen')
        st.write(inv['signal'])
        if target['available']:
            st.write(f"{case['proposal']['ticker']}: estimated value ${target['fair_value']:,.2f}; reference ${target['price']:,.2f} ({target['provenance']['data_type']}).")
        st.write('Condition: valid shared inputs, sufficient valuation margin, explicit funding, all allocation checks, and analyst review.')
        for error in inv['errors']:
            st.error(error)
    with right, st.container(border=True):
        st.subheader('System-use judgment')
        st.error('DEFER for live investment decisions')
        st.write('Software demonstration is usable. Current sourced company evidence, an adopted mandate, genuine AI review and personal sign-off remain necessary.')
        st.caption(committee_status(result, st.session_state.ai_records))
    st.subheader('One connected decision')
    st.code('Signed company FCFF → WACC valuation → margin-of-safety screen\n→ funded proposal → allocation constraints → guarded AI briefing\n→ separate analyst investment and system-use judgments', language=None)
    st.subheader('Personal strategy')
    st.write('Long-only stocks and ETFs; diversified growth. Research interests: nuclear energy, space, defense, AI infrastructure, technology, healthcare and robotics. Themes are research leads, not evidence of future returns.')
    st.write('Long-term target: $5 million by August 2064. A calendar-year account loss greater than 20% triggers a human reallocation review; losses are acceptable, and no automatic sale is implied.')
    st.info(result['monitoring']['message'])
    st.caption('This app cannot identify the profit-maximizing future portfolio or establish retirement withdrawal sustainability.')

elif view == 'Company research':
    with st.form('universe'+rev):
        selected = st.multiselect('Research universe', list(case['companies']), default=case['selected'])
        new_tickers = st.text_input('Additional tickers (comma separated; missing data will stay unavailable)')
        if st.form_submit_button('Apply universe'):
            new = deepcopy(case)
            new['selected'] = list(dict.fromkeys(selected+[x.strip().upper() for x in new_tickers.split(',') if x.strip()]))
            try:
                apply(new)
            except ValueError as exc:
                st.error(str(exc))
    table = []
    for ticker, row in result['companies'].items():
        table.append({'Ticker': ticker, 'Data': row.get('provenance', {}).get('data_type', 'unavailable'), 'Reference $': row.get('price'), 'DCF $': row.get('fair_value'),
            'Valuation gap %': row.get('valuation_gap', 0)*100 if row['available'] else None,
            'Admitted': row['admissible'], 'Price date': row.get('provenance', {}).get('price_as_of', '—'), 'Limitations': '; '.join(row['errors'])})
    st.dataframe(pd.DataFrame(table), hide_index=True, alt='Comparison of data availability, valuation diagnostics and input validation')
    ticker = st.selectbox('Inspect company', case['selected'])
    row = result['companies'][ticker]
    if row['available']:
        a, b, c = st.columns(3)
        a.metric('Reference price', f"${row['price']:.2f}")
        b.metric('FCFF value / share', f"${row['fair_value']:.2f}")
        c.metric('Terminal PV / EV', f"{row['valuation']['terminal_share']:.1%}")
        st.caption(row['provenance']['data_type'].upper()+' · '+row['provenance']['limitations'])
        st.json(row['provenance'])
        st.bar_chart(pd.DataFrame({'Year': list(range(1, len(row['fcff_million'])+1)), 'Signed FCFF ($m)': row['fcff_million']}), x='Year', y='Signed FCFF ($m)', alt='Signed annual forecast cash flow, including negative values')
        st.info('Price history is unavailable in this bundled case. No vendor history is fabricated or redistributed. Company risk facts outside the inherited COHR model require sourced analyst research.')
    for err in row['errors']:
        st.error(err)
    with st.expander('Supply or replace company inputs'):
        st.write('Upload one company JSON record based on cases/company-input-template.json. Replace every synthetic input and provenance field; keep assumptions labeled. Supplied inputs are assertions requiring analyst verification.')
        st.download_button('Download input template', (ROOT/'cases/company-input-template.json').read_text(), 'company-input-template.json')
        upload = st.file_uploader('Company JSON', type=['json'])
        category = st.selectbox('Imported company type', list(COMPANY_TYPES), format_func=COMPANY_TYPES.get)
        if upload and st.button('Validate and import company'):
            try:
                if upload.size > 200000:
                    raise ValueError('Company file exceeds 200 KB.')
                record = json.loads(upload.getvalue())
                if category != 'ordinary':
                    raise ValueError('Only ordinary operating companies are supported. Banks, insurers, REITs, funds and other financial businesses cannot be imported for valuation.')
                if record.get('company_type') not in (None, 'unclassified', 'ordinary'):
                    raise ValueError('The uploaded record identifies an excluded company type.')
                record['company_type'] = category
                if problem := scope_error(record):
                    raise ValueError(problem)
                t = record['ticker']
                if not isinstance(t, str) or not t.isascii() or not 1 <= len(t) <= 12:
                    raise ValueError('Use a short ASCII ticker.')
                new = deepcopy(case)
                new['companies'][t] = record
                if t not in new['selected']:
                    new['selected'].append(t)
                new['portfolio']['asset_types'][t] = 'stock'
                # No assumed risk shock: analyst must supply one before proposing it.
                apply(new)
            except (ValueError, KeyError, TypeError) as exc:
                st.error(str(exc))

elif view == 'Valuation lab':
    ticker = st.selectbox('Company to value', [t for t in case['selected'] if t in case['companies']])
    company = case['companies'][ticker]
    row = result['companies'][ticker]
    if company['engine'] == 'ordinary_proforma':
        st.info('Edit WACC, growth, margins and reinvestment assumptions in SEC company analysis, then reconnect the updated model to this workspace. Reported SEC history remains separate from forecast assumptions.')
        if row['available']:
            st.metric('Historical DCF value / share', f"${row['fair_value']:,.2f}")
            st.dataframe(row['statements'], hide_index=True, alt='Projected ordinary-company statements from the connected SEC model')
        for error in row['errors']:
            st.error(error)
        st.stop()
    st.caption('USD millions; shares in millions; rates entered as percent. Negative forecast FCFF is preserved. Enterprise value is discounted at WACC, then net claims are deducted.')
    with st.form('valuation'+ticker+rev):
        if company['engine'] == 'cohr_project1':
            from legacy.project1.engine import DRIVERS
            controls = {}
            for key, spec in DRIVERS.items():
                controls[key] = st.number_input(key.replace('_', ' ')+f" ({spec['unit']})", min_value=float(spec['min']), max_value=float(spec['max']), value=float(company.get('controls', {}).get(key, spec['base'])), step=float(spec['step']))
            st.caption('Inherited COHR beta is judgment, not a measured regression. This engine retains the September valuation-date stub and equity bridge.')
        else:
            inputs = company['inputs']
            wacc = st.number_input('WACC (%)', value=float(inputs['wacc']*100), min_value=.01, max_value=60., step=.1)
            growth = st.number_input('Terminal growth (%)', value=float(inputs['terminal_growth']*100), min_value=0., max_value=20., step=.1)
            path = st.text_input('Annual signed FCFF ($m), comma separated', value=', '.join(str(x) for x in inputs['fcff_million']))
            shares = st.number_input('Common shares (million)', value=float(inputs['shares_million']), min_value=.000001)
            claims = st.number_input('Net claims ($m): debt + other claims − excess cash', value=float(inputs['net_claims_million']))
        price = st.number_input('Dated reference price ($)', value=float(company['reference_price']), min_value=.000001)
        if st.form_submit_button('Recalculate and save assumptions', type='primary'):
            new = deepcopy(case)
            c = new['companies'][ticker]
            c['reference_price'] = price
            if company['engine'] == 'cohr_project1':
                c['controls'] = controls
            else:
                try:
                    c['inputs'].update(wacc=wacc/100, terminal_growth=growth/100, fcff_million=[float(x.strip()) for x in path.split(',')], shares_million=shares, net_claims_million=claims)
                except ValueError:
                    st.error('Use numeric comma-separated cash flows.')
                    st.stop()
            apply(new)
    if row['available']:
        a, b, c = st.columns(3)
        a.metric('FCFF value / share', f"${row['fair_value']:,.2f}")
        b.metric('Valuation gap: value / price − 1', f"{row['valuation_gap']:.1%}")
        c.metric('Margin of safety: (value − price) / value', f"{row['margin_of_safety']:.1%}" if row['margin_of_safety'] is not None else 'Undefined')
        grid = sensitivity(ticker, company, case['decision_date'], case['policy']['max_data_age_days'])
        grid_df = pd.DataFrame(grid)
        st.subheader('Discount-rate and terminal-growth sensitivity')
        st.dataframe(grid_df.pivot(index='wacc_percent', columns='growth_percent', values='fair_value').round(2), alt='Per-share values across WACC rows and terminal-growth columns')
        vals = [r['fair_value'] for r in grid if r['fair_value'] is not None]
        if vals:
            st.caption(f"Diagnostic grid range: ${min(vals):.2f}–${max(vals):.2f}. WACC ±1 percentage point; growth ±0.5 point. Assumption range, not a probability or confidence interval. Funding and data guards still apply.")
        if row.get('checks'):
            with st.expander('Accounting, FCFF identity and funding checks'):
                st.dataframe(row['checks'], hide_index=True, alt='Inherited financial articulation and funding checks')
        with st.expander('Enterprise-to-equity bridge and limitations'):
            st.json(row['bridge'])
            for limitation in row['limitations']:
                st.write('• '+limitation)
    for error in row['errors']:
        st.error(error)
    st.info('No peer-multiple estimate is adopted. Project 1 had only one verified peer; a second qualifying peer has not been established.')

elif view == 'Portfolio proposal':
    st.write(inv['objective'])
    st.caption(case['portfolio']['classification'])
    with st.form('portfolio'+rev):
        tick = st.selectbox('Candidate', case['selected'], index=case['selected'].index(case['proposal']['ticker']))
        source = st.selectbox('Sell / draw this asset to fund the addition', list(case['portfolio']['weights']), index=list(case['portfolio']['weights']).index(case['proposal']['source']) if case['proposal']['source'] in case['portfolio']['weights'] else 0)
        amount = st.number_input('Added weight (percentage points)', min_value=.01, max_value=100., value=float(case['proposal']['amount']*100))
        st.caption('Edit current weights and assumed simultaneous stress shocks. Weights must sum to exactly 100%. ETF look-through is unknown.')
        entries = [{'Asset': t, 'Weight %': w*100, 'Type': case['portfolio']['asset_types'].get(t, 'stock'), 'Stress %': case['portfolio']['shocks'].get(t, 0)*100} for t, w in case['portfolio']['weights'].items()]
        edited = st.data_editor(pd.DataFrame(entries), num_rows='dynamic', hide_index=True, key='weights'+rev, column_config={'Type': st.column_config.SelectboxColumn('Type', options=['stock','equity ETF','bond ETF','bond','cash'])}, alt='Editable current weights, classifications and hypothetical shocks')
        candidate_shock = st.number_input('Candidate adverse-scenario shock (%)', min_value=-100., max_value=0., value=float(case['portfolio']['shocks'].get(tick, -.4)*100))
        used = st.number_input('One-way turnover already used (%)', min_value=0., max_value=100., value=float(case['portfolio'].get('turnover_used', 0)*100))
        if st.form_submit_button('Evaluate funded proposal', type='primary'):
            try:
                new = deepcopy(case)
                assets = [str(r['Asset']).strip().upper() for _, r in edited.iterrows()]
                if len(set(assets)) != len(assets) or not all(assets):
                    raise ValueError('Asset names must be nonempty and unique.')
                new['portfolio']['weights'] = {t: float(r['Weight %'])/100 for t, (_, r) in zip(assets, edited.iterrows())}
                new['portfolio']['asset_types'].update({t: str(r['Type']) for t, (_, r) in zip(assets, edited.iterrows())})
                new['portfolio']['shocks'].update({t: float(r['Stress %'])/100 for t, (_, r) in zip(assets, edited.iterrows())})
                new['portfolio']['shocks'][tick] = candidate_shock/100
                new['portfolio']['asset_types'][tick] = 'stock'
                new['portfolio']['turnover_used'] = used/100
                new['proposal'].update(ticker=tick, source=source, amount=amount/100)
                apply(new)
            except (ValueError, KeyError, TypeError) as exc:
                st.error(str(exc))
    st.subheader(inv['signal'])
    for error in inv['errors']:
        st.error(error)
    if inv['proposed'] is not None:
        frame = pd.DataFrame({'Before %': inv['before'], 'Proposed diagnostic %': inv['proposed']}).fillna(0)*100
        st.bar_chart(frame, horizontal=True, alt='Before and proposed diagnostic portfolio weights')
        st.caption('A blocked proposal may still show a diagnostic allocation; it is not approved.')
        a, b, c = st.columns(3)
        a.metric('One-way turnover', f"{inv['one_way_turnover']:.1%}")
        b.metric('Before assumed loss', f"{inv['before_scenario_loss']:.1%}")
        c.metric('Proposed assumed loss', f"{inv['proposed_scenario_loss']:.1%}")
    st.dataframe(inv['checks'], hide_index=True, alt='Investment rules, observed values, limits and pass/fail')
    st.caption(inv['scenario_definition'])
    with st.expander('Policy ownership and editable research presets'):
        st.write('Classification: '+case['policy']['classification']+' · '+case['policy']['owner'])
        with st.form('policy'+rev):
            policy_values = {}
            for key in ('max_direct_stock_weight', 'min_cash_weight', 'max_equity_weight', 'turnover_budget', 'max_scenario_loss', 'minimum_margin_of_safety'):
                policy_values[key] = st.number_input(key.replace('_', ' ')+' (%)', min_value=0., max_value=100., value=float(case['policy'][key]*100))/100
            age = st.number_input('Maximum price / assumption age (days)', min_value=0, max_value=3650, value=int(case['policy']['max_data_age_days']))
            classification = st.selectbox('Constraint classification', ['research preset', 'analyst mandate'], index=0 if case['policy']['classification'] == 'research preset' else 1)
            owner = st.text_input('Constraint owner', value=case['policy']['owner'])
            confirmed = st.checkbox('I explicitly adopt these allocation limits as my account mandate', value=case['policy']['confirmed_by_analyst'])
            if st.form_submit_button('Save policy'):
                new = deepcopy(case)
                new['policy'].update(**policy_values, max_data_age_days=age, classification=classification, owner=owner, confirmed_by_analyst=confirmed)
                try:
                    apply(new)
                except ValueError as exc:
                    st.error(str(exc))
    for warning in inv['warnings']:
        st.warning(warning)

elif view == 'Personal goal':
    st.write('Your objective: diversified long-only growth using stocks and ETFs, toward $5 million by August 2064. No borrowing, options or trading execution.')
    with st.form('goal'+rev):
        goal = case['goal']
        balance = st.number_input('Starting account balance ($)', min_value=0., value=float(goal['starting_balance']))
        st.caption('Contribution phases: enter months per phase; leave only the final duration blank to continue until the goal.')
        phase_frame = pd.DataFrame([{'Months': p['months'], 'Monthly dollars': float(p['monthly_amount'])} for p in goal['phases']])
        phase_editor = st.data_editor(phase_frame, num_rows='dynamic', hide_index=True, key='phase_editor'+rev,
            column_config={'Months': st.column_config.NumberColumn('Months (blank final = until goal)', min_value=1, step=1), 'Monthly dollars': st.column_config.NumberColumn('Monthly contribution ($)', min_value=0.)},
            alt='Editable contribution amounts and phase lengths')
        contribution_start = st.date_input('Contribution start month (deposits at month end)', date.fromisoformat(goal['contribution_start']), min_value=date(2026,1,1), max_value=date(2100,1,1))
        target = st.number_input('Target balance ($ nominal at target date)', min_value=1., value=float(goal['target']))
        start_date = st.date_input('Planning start', date.fromisoformat(goal['start_date']))
        target_date = st.date_input('Goal date', date.fromisoformat(goal['target_date']), min_value=date(2027,1,1), max_value=date(2100,1,1))
        inflation = st.number_input('Annual inflation scenario (%)', min_value=0., max_value=20., value=float(goal['inflation']*100))
        confirmation = st.checkbox('These funding assumptions are mine; calculate scenarios', value=goal['funding_confirmed'])
        if st.form_submit_button('Calculate and save funding scenarios', type='primary'):
            new = deepcopy(case)
            try:
                phases = []
                for _, phase in phase_editor.iterrows():
                    months = phase['Months']
                    if not pd.isna(months) and not float(months).is_integer():
                        raise ValueError('Phase duration must be whole months.')
                    phases.append({'months': None if pd.isna(months) else int(months), 'monthly_amount': float(phase['Monthly dollars'])})
                new['goal'].update(starting_balance=balance, contribution_start=contribution_start.isoformat(), phases=phases, target=target, start_date=start_date.isoformat(), target_date=target_date.isoformat(), inflation=inflation/100, funding_confirmed=confirmation, target_basis='nominal dollars')
                apply(new)
            except ValueError as exc:
                st.error(str(exc))
    g = result['goal']
    if g['status'] == 'needs personal inputs':
        st.info(g['message'])
    else:
        required = g['required_annual_return']
        st.metric('Annual net nominal return hurdle', f'{required:.2%}' if isinstance(required, float) else required)
        st.dataframe(pd.DataFrame(g['rows']).rename(columns={'annual_net_nominal_return_scenario': 'Annual scenario rate', 'final_nominal_balance': 'Final nominal $', 'final_purchasing_power': 'Final $ in starting purchasing power', 'contribution_schedule_multiplier_required': 'Required multiplier of contribution schedule', 'target_met_in_this_path': 'Target met in this scenario'}), hide_index=True, alt='Funding arithmetic under hypothetical constant returns')
        st.line_chart(pd.DataFrame(g['annual_paths']), x='date', y=['4% scenario', '7% scenario', '10% scenario', '12% scenario'], alt='Accumulation scenarios under the personal phased contribution estimates')
        st.caption(f"Deposits: {g['number_of_deposits']} totaling ${g['total_nominal_deposits']:,.0f}, from {g['first_deposit']} to {g['last_deposit']}. Graduation is May 2027; June is the explicit first contribution month assumption.")
        st.warning(g['limitations'])
        st.markdown('Historical context: the [SEC](https://www.sec.gov/investor/pubs/roadmap/risk.htm) describes long-run stock returns around ten percent. That is not a forecast or a matching-horizon backtest of these ETFs. The required hurdle is net of any return drag; taxes and costs are not separately calculated.')
        st.caption('Scenario rates are arbitrary tests, not expected returns, portfolio recommendations or confidence bounds. A real-dollar target must first be inflated into a nominal target consistently.')
    history_path = ROOT/'outputs/historical-context.json'
    if history_path.exists():
        h = json.loads(history_path.read_text())
        st.subheader('Historical benchmark context')
        st.metric('S&P total-return CAGR, 1988–2025', f"{h['derived_cagr']:.2%}")
        windows = h['overlapping_38_year_windows']
        st.caption(f"{windows['count']} overlapping 38-year windows: {windows['minimum']['cagr']:.2%}–{windows['maximum']['cagr']:.2%}. Before personal taxes/ETF costs; not future bounds or this account’s backtest.")
        st.markdown('[Source and derivation](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html) · saved derived statistics: outputs/historical-context.json. Raw history is not bundled.')
    st.subheader('Contribute without adding to overweight positions')
    st.write('Your adopted target: no new money into a stock or ETF at or above 30%. Existing overweight positions may remain. New additions below 30% must remain within the cap after the deposit.')
    with st.form('contributions'+rev):
        account_value = st.number_input('Account value before deposit ($)', min_value=.01, value=float(case['goal']['starting_balance']) or 5000.)
        all_assets = list(dict.fromkeys(list(case['portfolio']['weights'])+case['selected']))
        contribution_rows = st.data_editor(pd.DataFrame([{'Asset': t, 'Add dollars': 0.} for t in all_assets]), num_rows='dynamic', hide_index=True, key='deposit_editor'+rev, alt='Proposed cash contributions by asset')
        if st.form_submit_button('Check deposit allocation'):
            try:
                names = [str(r['Asset']).strip().upper() for _,r in contribution_rows.iterrows()]
                if not all(names) or len(set(names)) != len(names):
                    raise ValueError('Deposit asset names must be nonempty and unique.')
                additions = {t: float(r['Add dollars']) for t,(_,r) in zip(names, contribution_rows.iterrows())}
                funding = contribution_check(case['portfolio']['weights'], account_value, additions, case['policy'].get('concentration_target', {}).get('weight', .30), case['portfolio']['asset_types'])
                (st.success if funding['compliant'] else st.error)('Concentration rule passed' if funding['compliant'] else 'Deposit allocation blocked')
                st.write(funding['errors'])
                st.dataframe(pd.DataFrame({'Before': funding['before'], 'After deposit': funding['after']}).fillna(0), alt='Contribution weights before and after proposed deposit')
                st.caption(funding['limitation'])
            except (ValueError, KeyError, TypeError) as exc:
                st.error(str(exc))
    st.subheader('Calendar-year loss review')
    st.write('Your rule: a cash-flow-adjusted calendar-year loss greater than 20% prompts a human reallocation review. Losses do not imply automatic liquidation.')
    st.info(result['monitoring']['message'])
    with st.expander('Enter account returns for monitoring'):
        with st.form('monitor'+rev):
            year = st.number_input('Calendar year', min_value=2020, max_value=2100, value=int(case['monitoring']['year']))
            monthly = st.text_input('Consecutive January onward monthly account returns (%), comma separated', value=', '.join(str(r['return']*100) for r in case['monitoring']['monthly_returns']))
            adjusted = st.checkbox('These are account returns adjusted for deposits and withdrawals', value=case['monitoring']['cash_flow_adjusted_confirmed'])
            if st.form_submit_button('Evaluate loss-review rule'):
                try:
                    new = deepcopy(case)
                    values = [float(x.strip())/100 for x in monthly.split(',') if x.strip()]
                    new['monitoring'].update(year=year, monthly_returns=[{'month': i+1, 'return': r} for i, r in enumerate(values)], cash_flow_adjusted_confirmed=adjusted)
                    apply(new)
                except ValueError as exc:
                    st.error(str(exc))
    if result['monitoring'].get('calendar_ytd_return') is not None:
        st.metric(result['monitoring']['status'], f"{result['monitoring']['calendar_ytd_return']:.2%}")

elif view == 'AI committee assistant':
    st.write('The assistant produces an evidence-grounded bull/bear briefing and committee questions. A valid briefing is required for the committee packet to be ready for analyst review. It cannot change calculations, clear failed constraints or approve a real trade.')
    st.caption('Only the bounded evidence packet below is sent. Financial narrative remains unverified until you challenge it.')
    mode = st.segmented_control('Access mode', ['Local Ollama', 'Manual paste', 'Purdue live API'], default='Local Ollama', key='ai_access_mode') or 'Local Ollama'
    st.caption('No Purdue account is needed for Local Ollama or Manual paste. For install buttons and SEC upload help, open App AI & downloads.')
    question = st.text_area('Question sent with the evidence', value=QUESTION, max_chars=2000, key='ai_question')
    prompt = build_prompt(packet, question)
    with st.expander('Exact prompt and evidence sent to AI'):
        st.code(prompt, language='text')
    st.download_button('Download exact prompt for either AI system', prompt, 'same-task-prompt.txt', 'text/plain')
    if mode == 'Purdue live API':
        st.caption('Credentials load only from local GENAI_API_KEY. Never enter your key into chat or company data.')
        if st.button('List models available to my Purdue account'):
            try:
                st.session_state.models = list_models()
            except AIError as exc:
                st.error(str(exc))
        models = st.session_state.get('models', [])
        model = st.selectbox('Available model ID', models) if models else st.text_input('Account model ID (verify in Purdue Studio)', value=os.getenv('GENAI_MODEL', ''))
        if followup := st.chat_input('Ask a follow-up grounded in this case'):
            question = followup
            prompt = build_prompt(packet, question)
            st.session_state.pending_question = followup
            try:
                with st.spinner('Requesting Purdue research synthesis…'):
                    raw = call_purdue(prompt, model)
                record = make_record(packet, prompt, raw, model, mode)
                st.session_state.ai_records.append(record)
                write_case(record, ROOT/'local/ai-record-latest.json')
            except AIError as exc:
                st.error(str(exc))
        if st.button('Generate committee briefing', type='primary'):
            try:
                with st.spinner('Requesting Purdue research synthesis…'):
                    raw = call_purdue(prompt, model)
                record = make_record(packet, prompt, raw, model, mode)
                st.session_state.ai_records.append(record)
                write_case(record, ROOT/'local/ai-record-latest.json')
            except AIError as exc:
                st.error(str(exc))
    elif mode == 'Local Ollama':
        st.info('Runs on this computer through Ollama. No API key, Purdue account or paid cloud fallback. Keep Ollama open; setup is in App AI & downloads.')
        if st.button('Find installed local models'):
            try:
                st.session_state.local_models = list_local_models()
            except AIError as exc:
                st.error(str(exc))
        local_models = st.session_state.get('local_models', [])
        model = st.selectbox('Installed local model', local_models) if local_models else None
        if st.button('Generate committee briefing', type='primary', disabled=model is None):
            try:
                with st.spinner('Generating the briefing locally…'):
                    raw = call_local(prompt, model)
                record = make_record(packet, prompt, raw, 'Local Ollama / '+model, mode)
                st.session_state.ai_records.append(record)
                write_case(record, ROOT/'local/ai-record-latest.json')
            except AIError as exc:
                st.error(str(exc))
    else:
        st.info('Manual mode: use the exact prompt in an actual AI system, then paste its genuine output. This will not be recorded as a live Purdue API call.')
        model = st.text_input('Provider and model as actually displayed')
        raw = st.text_area('Paste actual model response', height=240)
        if st.button('Apply the same guard', type='primary'):
            if not model.strip():
                st.error('Identify the actual provider/model.')
            else:
                record = make_record(packet, prompt, raw, model, mode)
                st.session_state.ai_records.append(record)
                write_case(record, ROOT/'local/ai-record-latest.json')
    if st.button('Restore latest saved AI evidence'):
        try:
            saved = json.loads((ROOT/'local/ai-record-latest.json').read_text())
            saved['validation'] = validate_output(saved['raw_output'], packet)
            st.session_state.ai_records.append(saved)
        except (ValueError, KeyError, OSError, TypeError):
            st.error('No usable saved AI record found; no briefing accepted.')
    records = st.session_state.ai_records
    if records:
        latest = records[-1]
        with st.chat_message('assistant'):
            if latest['case_hash'] != result['case_hash']:
                st.error('Earlier briefing refers to a different case. Generate a new briefing before using it.')
            elif latest['validation']['accepted']:
                st.success('Guard accepted · human semantic check still required')
                data = latest['validation']['output']
                display_facts = [{**fact, 'value': json.dumps(fact['value'], ensure_ascii=False)} for fact in data['facts']]
                st.dataframe(display_facts, hide_index=True, alt='Guarded AI claims and evidence references; values shown as JSON text')
                for field in ('bull_case', 'bear_case', 'assumptions', 'open_questions'):
                    st.markdown('**'+field.replace('_', ' ').capitalize()+'**')
                    for item in data[field]:
                        st.text('• '+(item['text'] if isinstance(item, dict) else item))
            else:
                st.error('Briefing rejected; committee packet remains incomplete. Calculations and constraints are unchanged.')
                st.write(latest['validation']['errors'])
        with st.expander('Raw response and full validation evidence'):
            st.json(latest)
        with st.form('human_challenge'):
            claim = st.text_area('Exact claim I challenged (my words or a short quote)')
            check = st.text_area('My actual check, supporting calculation/source and conclusion')
            disposition = st.selectbox('My disposition', ['qualified', 'corrected', 'rejected', 'accepted after challenge'])
            if st.form_submit_button('Save my actual challenge record'):
                if claim.strip() and check.strip():
                    latest['human_challenge'] = {'claim': claim, 'check': check, 'disposition': disposition, 'recorded_at_utc': datetime.now(timezone.utc).isoformat(), 'authorship': 'Entered by the human app user; not independently verified by software'}
                    write_case(latest, ROOT/'local/ai-record-latest.json')
                    st.success('Saved locally. Review and download the record for your evidence package.')
                else:
                    st.error('Both the actual claim and your check are required.')
        st.download_button('Download genuine AI evidence record', json.dumps(latest, indent=2), 'ai-evidence-record.json', 'application/json')
    else:
        st.info('No genuine AI response recorded. Synthetic guard fixtures are tests, not evidence of a model interaction.')

elif view == 'Evidence & replay':
    st.write('Download the exact inputs and generated output. Importing a case always recalculates the financial results; uploaded outputs cannot override the engine.')
    st.download_button('Download active case', json.dumps(case, indent=2), 'research-case.json', 'application/json')
    st.download_button('Download executed report', markdown_report(case, result), 'executed-research-report.md', 'text/markdown')
    st.download_button('Download deterministic result', json.dumps(result, indent=2), 'research-result.json', 'application/json')
    uploaded = st.file_uploader('Restore a complete saved case', type=['json'])
    if uploaded and st.button('Validate, recalculate and restore'):
        try:
            if uploaded.size > 1000000:
                raise ValueError('Case exceeds 1 MB.')
            new = json.loads(uploaded.getvalue())
            apply(new)
        except (ValueError, KeyError, TypeError) as exc:
            st.error('Import rejected; active case preserved. '+str(exc))
    with st.form('date'+rev):
        decision = st.date_input('Decision date for data-freshness checks', date.fromisoformat(case['decision_date']))
        if st.form_submit_button('Apply decision date'):
            new = deepcopy(case)
            new['decision_date'] = decision.isoformat()
            apply(new)
    st.subheader('Reproduction commands')
    st.code('python scripts/reproduce.py\npython -m pytest -q\npython -m streamlit run streamlit_app.py', language='bash')
    st.write('Saved executed reference: outputs/reference-report.md and outputs/reference-result.json. Current browser edits save to ignored local/active-case.json; the committed reference stays unchanged.')
    st.subheader('Required human evidence')
    st.write('The personal locked prediction, the AI-off run, genuine two-provider comparison, analyst adoption, three recordings and corrected actual transcripts cannot be generated by this app. See WORKING-CHECKLIST.md and docs/recording-guide.md.')
    st.info('Locked experiment: disable AI before choosing the material input or writing the prediction. Commit AND push your original prediction before running. Do not use this assistant to develop the prediction. The exact protocol is in docs/locked-experiment-protocol.md.')
    st.subheader('AI disclosure')
    st.write('OpenAI Codex (GPT-6-based coding agent) assisted with adaptation, implementation, tests and document drafting. Actual Purdue/provider/model interactions are recorded only after genuine calls or manual pastes. Analysis and final decisions require Nicolas Cerioni’s own review. Education, not investment advice.')
