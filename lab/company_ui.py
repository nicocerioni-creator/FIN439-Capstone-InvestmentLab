"""One company selector, editable forecast assumptions, and inspectable sources."""
from copy import deepcopy
from datetime import datetime,timezone
import pandas as pd
import streamlit as st
from .workspace import workspace,save_workspace,load_bundle
from .proforma import ASSUMPTION_LABELS
from .library_analysis import company_result

LABELS={'period_end':'Period end','revenue':'Revenue','operating_income':'Operating income','pretax_income':'Pretax income',
'income_tax':'Income tax','net_income':'Net income','depreciation_amortization':'D&A / modeled noncash charge','operating_cash_flow':'Operating cash flow',
'capex':'Capital expenditures','cash':'Cash','short_term_investments':'Short-term investments','current_assets':'Current assets',
'current_liabilities':'Current liabilities','assets':'Total assets','liabilities':'Total liabilities','equity':'Total equity / normalized residual capital',
'common_equity':'Common equity','current_debt':'Current debt','noncurrent_debt':'Noncurrent debt','commercial_paper':'Additional short-term borrowing',
'shares':'Common shares (millions)','fcff':'Free cash flow to firm','dividends':'Dividends','change_cash':'Change in cash','delta_nwc':'Change in operating working capital',
'noncurrent_assets':'Noncurrent assets','noncurrent_liabilities':'Noncurrent liabilities','year':'Forecast year'}

@st.cache_data(max_entries=100,show_spinner=False)
def _calculation(company):
    return company_result(company,include_reverse=True)


def _table(rows,keys,index):
    df=pd.DataFrame(rows).set_index(index)
    df=df[[k for k in keys if k in df]].T
    df.index=[LABELS.get(k,k.replace('_',' ').capitalize()) for k in df.index]
    st.dataframe(df.style.format('{:,.1f}'),width='stretch',alt='Financial statement summary in millions')


def render_company():
    state=workspace();companies=state['companies']
    ticker=st.selectbox('Company',list(companies),format_func=lambda t:f"{companies[t]['name']} · {t}",key='selected_company')
    company=companies[ticker]
    st.caption(f"Three annual 10-K filings · latest fiscal year ended {company['history'][-1]['period_end']} · USD millions unless shown per share")
    view=st.segmented_control('Research view',['Forecast & valuation','Historical financials','Sources & methodology'],default='Forecast & valuation',key='company_view')
    if view=='Historical financials':
        st.subheader('Three years of reported financials')
        st.caption('Aggregate statement summaries. Source filings contain the full audited statements and notes. Historical facts stay separate from editable forecasts.')
        for title,keys in [('Income statement',['revenue','operating_income','pretax_income','income_tax','net_income']),
            ('Balance sheet',['cash','short_term_investments','current_assets','assets','current_debt','commercial_paper','current_liabilities','noncurrent_debt','liabilities','equity','common_equity','shares']),
            ('Cash-flow inputs',['operating_cash_flow','depreciation_amortization','capex'])]:
            st.markdown('**'+title+'**');_table(company['history'],keys,'period_end')
        st.caption('Cash-flow inputs summarize the items used by this model; they are not a complete GAAP cash-flow statement. Any normalized or derived mappings are identified in Sources & methodology.')
        return
    if view=='Sources & methodology':
        st.subheader('Trace the numbers')
        for f in company['filings']:
            with st.container(horizontal=True,vertical_alignment='center'):
                st.markdown('10-K · filed '+f['filed'],width='stretch')
                st.link_button('SEC filing',f['sec_url'])
                if f['source_url']!=f['sec_url']:st.link_button('Issuer copy',f['source_url'])
        for note in company['source_notes']:st.caption(note)
        ledger=[{'Period':s['period_end'],'Input':LABELS.get(s['field'],s['field']),'Value':s['value'],'Units':s['units'],
          'Type':s['classification'],'Source':s['source_url'],'Locator / derivation':s.get('derivation',s.get('tag',s.get('locator','')))} for s in company['sources']]
        st.dataframe(pd.DataFrame(ledger),hide_index=True,column_config={'Source':st.column_config.LinkColumn('Source')},alt='Per-input source ledger',height=420)
        st.markdown('**Forecast starting values**');st.write(company['assumption_policy'])
        st.caption('Forecast inputs recorded at '+company.get('assumptions_authored_at_utc', company['created_at_utc'])+'; prepared retrospectively, not backdated to October.')
        st.markdown('**Price provenance**')
        for label,key in [('Historical input','historical'),('Later comparison only','comparison')]:
            q=company['prices'][key]
            st.write(f"{label}: ${q['price']:.2f} · {q['session_close']}")
            st.caption(f"{q['source']} · retrieved {q['retrieved_at_utc']} · {q['price_type']}")
            st.link_button(label+' source',q['source_url'])
        st.caption('Data was retrieved after the cutoff. This is a retrospective exercise, not proof of a forecast locked before December. Only October inputs go to Purdue AI.')
        return
    left,right=st.columns([1,2],gap='large')
    with left:
        st.subheader('Your assumptions')
        a=deepcopy(company['assumptions'])
        with st.form('assumptions_'+ticker,border=False):
            for key in ['revenue_growth','operating_margin','wacc','terminal_growth','tax_rate']:
                low=-89.9 if key=='revenue_growth' else -100. if key=='operating_margin' else 0.
                a[key]=st.number_input(ASSUMPTION_LABELS[key],min_value=low,max_value=100.,value=float(a[key]*100),step=.5,key=ticker+'_'+key)/100
            with st.expander('Reinvestment and other inputs'):
                for key in ['da_ratio','capex_ratio','noncash_current_assets_ratio','nondebt_current_liabilities_ratio','payout_ratio']:
                    a[key]=st.number_input(ASSUMPTION_LABELS[key],min_value=0.,max_value=100. if key=='payout_ratio' else 500.,value=float(a[key]*100),step=.5,key=ticker+'_'+key)/100
                a['other_claims_million']=st.number_input('Other claims on enterprise value ($m)',value=float(a['other_claims_million']),min_value=0.,step=100.,key=ticker+'_claims')
                a['years']=st.number_input('Explicit forecast years',min_value=3,max_value=10,value=int(a['years']),key=ticker+'_years')
            submitted=st.form_submit_button('Recalculate & save',type='primary',width='stretch')
        if submitted:
            company['assumptions']=a;company['assumptions_authored_at_utc']=datetime.now(timezone.utc).isoformat();save_workspace()
        if st.button('Reset this forecast',type='tertiary'):
            company['assumptions']=deepcopy(load_bundle()[1][ticker]['assumptions'])
            company['assumptions_authored_at_utc']=datetime.now(timezone.utc).isoformat()
            for key in list(st.session_state):
                if key.startswith(ticker+'_'):del st.session_state[key]
            save_workspace();st.rerun()
        st.caption('Starting values are editable teaching assumptions, not an analyst consensus forecast. WACC must exceed terminal growth.')
    with right:
        result=_calculation(company)
        if not result['available']:
            st.error(result['error']);st.info('Change the assumptions and recalculate. No earlier valuation is substituted.');return
        price=result['price'];fair=result['fair_value']
        cols=st.columns(3)
        cols[0].metric('Oct 30 close',f'${price:,.2f}')
        cols[1].metric('DCF value / share',f'${fair:,.2f}',f"{result['upside']:+.1%} vs October")
        cols[2].metric('Margin of safety',f"{result['margin_of_safety']:.1%}" if fair>0 else 'Unavailable')
        st.caption('DCF estimates intrinsic value from the annual-only model as of October 30. It does not predict the December closing price.')
        if not result['all_checks_pass']:
            st.warning('Forecast needs revision: '+', '.join(c['check'] for c in result['checks'] if not c['pass']))
        reverse=result['reverse_dcf']
        if reverse['status']=='solved':
            st.markdown(f"**Reverse DCF:** the October price implies **{reverse['implied_revenue_growth']:.1%} annual revenue growth**, holding your other assumptions fixed.")
            if not reverse['funding_checks_pass']:st.warning('The reverse-DCF solution fails funding or balance-sheet feasibility checks.')
        else:st.info('Reverse DCF: '+reverse['status']+'. Try different margin, reinvestment or discount-rate assumptions.')
        chart=pd.DataFrame([{'Year':'Year '+str(r['year']),'Revenue':r['revenue'],'FCFF':r['fcff']} for r in result['statements']]).set_index('Year')
        st.line_chart(chart,alt='Forecast revenue and free cash flow in USD millions',height=260)
        st.caption('Rolling 12-month forecast years from the valuation date; annual balances are carried forward without an interim-quarter bridge.')
        statement=st.selectbox('Projected statement',['Income statement','Balance sheet','Cash flow'])
        keys={'Income statement':['revenue','operating_income','pretax_income','income_tax','net_income'],
              'Balance sheet':['cash','short_term_investments','noncurrent_assets','assets','current_debt','noncurrent_liabilities','liabilities','equity'],
              'Cash flow':['net_income','depreciation_amortization','delta_nwc','operating_cash_flow','capex','dividends','change_cash','fcff']}[statement]
        _table(result['statements'],keys,'year')
        with st.expander('December comparison and model limits'):
            q=company['prices']['comparison'];change=q['price']/price-1
            st.metric('Current as of Dec 1, 2026 close',f"${q['price']:,.2f}",f'{change:+.1%} since October close')
            st.caption('Observed later price return; excludes dividends. Held out of DCF, reverse DCF and the historical AI packet.')
            for line in result['limitations']:st.caption(line)
