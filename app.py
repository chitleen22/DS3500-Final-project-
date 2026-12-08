# Main Streamlit page. Run from the repo root: streamlit run app.py
#
# To plug in your feature: make ui/<your_feature>.py with a render() function,
# import it here, and replace your coming_soon(...) entry in TABS.

import streamlit as st

from sections.hidden_gems import show_hidden_gems
from src.match_ui import render_two_viewer_match
from ui import compare, filter_shortlist

st.set_page_config(page_title="Movie Explorer", page_icon="🎬", layout="wide")
st.title("Movie Explorer")
st.caption("Find, compare and share movies from the MovieLens dataset.")


def coming_soon(name):
    def render():
        st.header(name)
        st.info("This feature is still being built.")

    return render


TABS = {
    "Filter & shortlist": filter_shortlist.render,               # A
    "Hidden gems": show_hidden_gems,                 # B
    "Compare movies": compare.render,                          # C
    "Two-viewer match": render_two_viewer_match,       # D
}

for tab, render in zip(st.tabs(list(TABS)), TABS.values()):
    with tab:
        render()
