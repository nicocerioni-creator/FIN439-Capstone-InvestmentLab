"""Selection, editable forecasts and sources for the ten bundled companies."""
import streamlit as st
from lab.workspace import workspace
st.title('Company research')
st.caption('Historical financials → editable forecasts → intrinsic value → portfolio decision.')
st.caption('Ordinary operating companies only. Banks, insurers, REITs and funds require different valuation models and are excluded.')
state = workspace()
if not state['companies']:
    st.info('The verified company library is being prepared. No invented company data is displayed.')
else:
    from lab.company_ui import render_company
    render_company()
