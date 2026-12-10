"""Portfolio decisions and Purdue review in a single uncluttered page."""
from copy import deepcopy
from datetime import datetime,timezone
import json
import os
import pandas as pd
import streamlit as st
from .workspace import workspace,save_workspace
from .library_analysis import analyze,packet,addition_price_checks,ETFS,DEFAULT_POLICY
from .portfolio import weights_valid
from .assistant import AIError,call_purdue,build_prompt,make_record,validate_output
from .storage import ROOT


def _weights(editor):
    weights={row['Ticker']:float(row['Weight (%)'])/100 for _,row in editor.iterrows()}
    weights_valid(weights)
    return weights


def _editor(key,weights,tickers):
    frame=pd.DataFrame([{'Ticker':t,'Weight (%)':weights.get(t,0)*100} for t in tickers])
    return st.data_editor(frame,hide_index=True,disabled=['Ticker'],key=key,
          column_config={'Weight (%)':st.column_config.NumberColumn(min_value=0.,max_value=100.,step=1.,format='%.1f')},
          alt='Editable allocation percentages; total must equal one hundred percent',height=530)


def _ai_panel(state,result):
    with st.expander('Purdue AI research review'):
        st.write('Get an evidence-linked supporting case, countercase and questions to investigate. A valid review is required before this app marks the decision packet ready for your review.')
        model=st.session_state.get('purdue_model') or os.getenv('GENAI_MODEL','')
        if not model:
            st.info('Open Help & AI above, connect your Purdue API key and choose a model. Financial models work without AI.')
        else:st.caption('Selected Purdue model: '+model)
        if st.button('Review this allocation with Purdue AI',type='primary',disabled=not bool(model)):
            p=packet(state,result);prompt=build_prompt(p)
            try:
                with st.spinner('Purdue is reviewing the October evidence…'):
                    raw=call_purdue(prompt,model,api_key=st.session_state.get('_purdue_api_key') or None)
                record=make_record(p,prompt,raw,model,'Purdue live API')
                state['ai_records'].append(record);state['ai_records']=state['ai_records'][-12:];save_workspace()
                if not record['validation']['accepted']:st.error('AI output rejected: '+'; '.join(record['validation']['errors']))
            except AIError as exc:st.error(str(exc))
        records=[r for r in state['ai_records'] if r.get('case_hash')==result['case_hash']]
        record=records[-1] if records else None
        if record:
            record['validation']=validate_output(record.get('raw_output',''),packet(state,result))
        if record and record['validation']['accepted']:
            output=record['validation']['output']
            cols=st.columns(2)
            for col,title,field in [(cols[0],'Supporting case','bull_case'),(cols[1],'Countercase','bear_case')]:
                with col:
                    st.markdown('**'+title+'**')
                    for item in output[field]:
                        st.write(item['text']);st.caption('Evidence: '+', '.join(item['evidence_ids']))
            st.markdown('**What to verify next**')
            for item in output['open_questions']:st.write('• '+item)
            with st.expander('Cited facts and assumptions'):
                for fact in output['facts']:st.write(f"{fact['evidence_id']}: {fact['value']} {fact['unit']} — {fact['text']}")
                for assumption in output['assumptions']:st.caption(assumption)
                st.caption(record['validation']['guard_scope'])
            challenge=st.text_area('Your challenge to the AI and what you checked',value=record.get('analyst_challenge',''),key='human_challenge_'+result['case_hash'])
            if st.button('Save my review',disabled=len(challenge.strip())<20):
                record['analyst_challenge']=challenge.strip();record['analyst_reviewed_at_utc']=datetime.now(timezone.utc).isoformat();save_workspace();st.success('Your review is saved with this exact allocation and forecast version.')
            if record.get('analyst_challenge'):
                st.success('Decision packet ready for analyst review. System use remains DEFER; this is not approval to invest.')
            else:st.info('AI evidence checks passed. Add your own challenge before the decision packet is ready.')
        elif record:
            st.warning('The latest AI review failed validation. It cannot mark this allocation ready.')
        else:st.caption('Decision packet pending: no accepted Purdue review for the current assumptions and allocation. Changing inputs makes previous reviews stale.')
        st.caption('Only the October evidence is sent. The guard checks exact figures, references and the current version; it cannot establish that the AI’s interpretation is correct.')


def render_portfolio():
    state=workspace();state.setdefault('policy',deepcopy(DEFAULT_POLICY))
    tickers=list(ETFS)+list(state['companies'])+['CASH']
    with st.expander('Starting portfolio and scenario settings'):
        with st.form('portfolio_settings',border=False):
            cols=st.columns(3)
            capital=cols[0].number_input('Starting portfolio value ($)',min_value=1.,value=float(state['capital']),step=500.)
            horizon=cols[1].number_input('Investment horizon (years)',min_value=1,max_value=30,value=int(state['horizon']))
            max_stock=cols[2].number_input('Maximum direct stock position (%)',min_value=0.,max_value=100.,value=state['policy']['max_stock_weight']*100,step=5.)
            st.caption('Current holdings — edit these to represent your starting account. Nothing here connects to a brokerage.')
            current=_editor('current_allocation_editor',state['current_weights'],tickers)
            st.markdown('**Editable scenario assumptions**')
            c=st.columns(3);rates={}
            for col,t in zip(c,ETFS):rates[t]=col.number_input(t+' annual scenario return (%)',min_value=-99.,max_value=100.,value=state['etf_scenarios'][t]*100,step=1.)/100
            c=st.columns(2)
            stock_shock=c[0].number_input('Simultaneous stock shock (%)',min_value=-100.,max_value=0.,value=state['stock_shock']*100,step=5.)/100
            etf_shock=c[1].number_input('Simultaneous ETF shock (%)',min_value=-100.,max_value=0.,value=state['etf_shock']*100,step=5.)/100
            c=st.columns(3)
            turnover=c[0].number_input('One-way turnover limit (%)',min_value=0.,max_value=100.,value=state['policy']['turnover_budget']*100,step=5.)/100
            loss=c[1].number_input('Scenario loss ceiling (%)',min_value=0.,max_value=100.,value=state['policy']['max_scenario_loss']*100,step=5.)/100
            mos=c[2].number_input('Minimum margin of safety for additions (%)',min_value=-100.,max_value=100.,value=state['policy']['minimum_margin_of_safety']*100,step=5.,help='Negative values permit a premium to DCF value. −50% allows a price up to 150% of DCF value.')/100
            if st.form_submit_button('Save portfolio settings'):
                try:
                    weights=_weights(current)
                    state.update(current_weights=weights,capital=capital,horizon=horizon,etf_scenarios=rates,stock_shock=stock_shock,etf_shock=etf_shock,
                        policy={'max_stock_weight':max_stock/100,'turnover_budget':turnover,'max_scenario_loss':loss,'minimum_margin_of_safety':mos})
                    save_workspace();st.success('Starting holdings and assumptions saved.')
                except ValueError as exc:st.error('Settings not saved: '+str(exc))
            st.caption('Scenario rates and limits are teaching presets, not SEC facts, probabilities or personal investment mandates. Cash earns zero in this scenario.')
            st.caption('A −50% minimum margin of safety permits prices up to 50% above DCF value. It provides no discount cushion.')
    result=analyze(state)
    cols=st.columns(3)
    cols[0].metric('Portfolio value',f"${state['capital']:,.0f}")
    cols[1].metric('Scenario value in '+str(state['horizon'])+' years',f"${result['scenario_value']:,.0f}" if result['scenario_value'] is not None else 'Unavailable')
    cols[2].metric('Scenario annualized return',f"{result['scenario_annualized_return']:.1%}" if result['scenario_annualized_return'] is not None else 'Unavailable')
    st.caption('Illustration: stocks reach their current DCF value at your horizon; ETFs use your assumed returns. This is not a prediction. Change the assumptions under Starting portfolio and scenario settings.')
    left,right=st.columns([1,2],gap='large')
    with left:
        st.subheader('Build your allocation')
        st.caption('Enter percentages totaling 100. Reducing a holding funds the additions. Include CASH for any uninvested balance.')
        with st.form('target_allocation',border=False):
            edited=_editor('target_allocation_editor',state['target_weights'],tickers)
            submit=st.form_submit_button('Analyze allocation',type='primary',width='stretch')
        if submit:
            try:
                state['target_weights']=_weights(edited);save_workspace();st.rerun()
            except ValueError as exc:st.error('Allocation not applied: '+str(exc))
    with right:
        st.subheader('What changes')
        rows=[{'Holding':r['ticker'],'Current %':r['current_weight']*100,'Target %':r['target_weight']*100,
               'Buy / sell $':r['trade_value']} for r in result['trades'] if r['current_weight'] or r['target_weight']]
        st.dataframe(pd.DataFrame(rows).style.format({'Current %':'{:.1f}','Target %':'{:.1f}','Buy / sell $':'{:+,.2f}'}),hide_index=True,alt='Current and proposed allocations with simulated buy and sell amounts')
        st.caption('Positive dollars = buy; negative = sell. Fractional shares assumed. These are hypothetical trades; no orders are sent.')
        chart=pd.DataFrame(rows).set_index('Holding')[['Current %','Target %']]
        st.bar_chart(chart,horizontal=True,stack=False,height=230,alt='Current versus proposed portfolio weights')
        if result['signal']=='PASSES RESEARCH SCREEN':st.success(result['signal'])
        elif result['errors']:st.error(result['signal']+': '+' '.join(result['errors']))
        else:st.warning(result['signal'])
        price_checks = addition_price_checks(state,result)
        if price_checks:
            st.markdown('**Does the price support your stock additions?**')
            comparisons = pd.DataFrame([{
                'Stock': row['ticker'], 'Oct 30 price': row['october_price'],
                'Calculated DCF / share': row['dcf_value'],
                'Maximum buy price': row['maximum_buy_price'],
                'Buy rule': 'Pass' if row['passed'] else 'Needs review',
            } for row in price_checks])
            st.dataframe(comparisons,hide_index=True,column_config={
                name:st.column_config.NumberColumn(format='$%.2f') for name in
                ['Oct 30 price','Calculated DCF / share','Maximum buy price']},
                alt='October 30 stock prices compared with DCF values and maximum prices allowed by your margin-of-safety rule')
            for row in price_checks:
                if row['passed']:st.write(row['explanation'])
                else:st.warning(row['explanation'])
            st.caption('Maximum buy price = DCF value × (1 − required margin of safety). '
                'These are conditional model judgments based on your forecast assumptions. '
                'They do not establish that a stock is objectively a good or bad investment. '
                'Open Company research to inspect the assumptions. December prices do not enter this check.')
        checks=pd.DataFrame(result['checks']);checks['Result']=checks['pass'].map({True:'Pass',False:'Review'})
        st.dataframe(checks[['check','Result','actual','limit']],hide_index=True,column_config={'check':'Research check','actual':st.column_config.NumberColumn('Actual',format='percent'),'limit':st.column_config.NumberColumn('Limit',format='percent')},alt='Valuation and portfolio checks')
        st.caption('Limits apply to direct positions. VOO, QQQ and SCHD also hold stocks indirectly; this model does not calculate combined issuer exposure. Stress is a chosen scenario, not maximum possible loss.')
    st.subheader('The company library')
    rows=[]
    for t,c in state['companies'].items():
        r=result['companies'][t];h=c['historical_performance']
        rows.append({'Company':c['name'],'Ticker':t,'Oct 30 close':c['prices']['historical']['price'],
          'DCF / share':r.get('fair_value'),'DCF upside':r.get('upside'),'Historical annualized return':h['annualized_return'],
          'Model status':'Checks pass' if r['admissible'] else r.get('error','Needs review')})
    st.dataframe(pd.DataFrame(rows),hide_index=True,column_config={
        'Oct 30 close':st.column_config.NumberColumn(format='dollar'),'DCF / share':st.column_config.NumberColumn(format='dollar'),
        'DCF upside':st.column_config.NumberColumn(format='percent'),'Historical annualized return':st.column_config.NumberColumn(format='percent')},
        alt='Ten selected companies, DCF values and separate historical performance')
    st.caption('Historical returns use Yahoo adjusted prices from October 29, 2021 through October 30, 2026, retrieved retrospectively. They are not used as forward return forecasts. Open Company research above to edit any company.')
    _ai_panel(state,result)
    with st.expander('December comparison and price sources'):
        records=[];observed=0.
        for t,w in state['target_weights'].items():
            if not w:continue
            if t=='CASH':observed+=w;continue
            c=state['companies'].get(t)
            if c is None:c=json.loads((ROOT/'cases'/f'{t}-market.json').read_text())
            old=c['prices']['historical'];new=c['prices']['comparison'];change=new['price']/old['price']-1
            records.append({'Holding':t,'October close':old['price'],'December close':new['price'],'Price return':change,'Source':new['source_url'],'Retrieved UTC':new['retrieved_at_utc']})
            observed+=w*(1+change)
        st.metric('Observed price-only return of target allocation',f'{observed-1:+.2%}')
        st.caption('Hypothetical buy-and-hold from the October close to the December close, using the selected weights. Excludes dividends, fees and taxes. This later result is excluded from the historical model and AI review.')
        st.dataframe(pd.DataFrame(records),hide_index=True,column_config={'Source':st.column_config.LinkColumn(),'Price return':st.column_config.NumberColumn(format='percent')},alt='Held-out December prices and market-data provenance')
