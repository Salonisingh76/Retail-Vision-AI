
import streamlit as st
from modules.dashboard import render_dashboard

st.set_page_config(
    page_title="Retail Vision AI",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

render_dashboard()
