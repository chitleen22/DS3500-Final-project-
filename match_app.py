"""Standalone demo for D's feature. Run: streamlit run match_app.py."""

import streamlit as st

from src.match_ui import render_two_viewer_match

st.set_page_config(page_title="Movie Night Match", page_icon="🎬", layout="wide")
st.title("Movie Night Match")
render_two_viewer_match()
