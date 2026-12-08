import logging

import streamlit as st

from sections.hidden_gems import show_hidden_gems
from src.match_ui import render_two_viewer_match
from ui.filter_shortlist import render as render_filter_shortlist

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)

st.title("Movie Night Finder")

# Each feature's section is called here. C can turn these into tabs.
show_hidden_gems()
st.divider()
render_two_viewer_match()

st.divider()
render_filter_shortlist()
