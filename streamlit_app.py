"""Two-page investment lab. Finance engines remain reused from the capstone."""
from dotenv import load_dotenv
import streamlit as st
from lab.storage import ROOT

load_dotenv(ROOT/'.env', override=True)
st.set_page_config(page_title='Investment lab', page_icon=':material/query_stats:', layout='wide', initial_sidebar_state='collapsed')
from lab.workspace import initialize_workspace, show_help
initialize_workspace()
page = st.navigation([
    st.Page('app_pages/portfolio.py', title='Portfolio', icon=':material/pie_chart:', default=True),
    st.Page('app_pages/research.py', title='Company research', icon=':material/query_stats:'),
], position='hidden')
with st.container(horizontal=True, vertical_alignment='center'):
    st.caption('INVESTMENT LAB  /  FIN 43900', width='stretch')
    st.page_link('app_pages/portfolio.py', label='Portfolio', icon=':material/pie_chart:')
    st.page_link('app_pages/research.py', label='Company research', icon=':material/query_stats:')
    if st.button('Help & AI', icon=':material/help_outline:', type='tertiary'):
        show_help()
page.run()
st.caption('Education, not investment advice. OpenAI Codex assisted with development; Purdue AI assists research review. The analysis and decisions remain the investor’s. Historical information: Oct 30, 2026 · comparison: Dec 1, 2026.')
