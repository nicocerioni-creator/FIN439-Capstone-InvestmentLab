"""Portfolio page; the investment engine is shared with the original capstone."""
import streamlit as st
from lab.workspace import workspace

st.title('Your portfolio')
st.caption('Understand the businesses. Test the allocation. Make your decision.')
state = workspace()
if not state['companies']:
    st.info('The verified company library is being prepared. Your existing portfolio remains saved.')
else:
    from lab.portfolio_ui import render_portfolio
    render_portfolio()
