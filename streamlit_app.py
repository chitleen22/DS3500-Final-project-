import logging

import streamlit as st

from sections.hidden_gems import show_hidden_gems

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)

st.title("Movie Night Finder")

# Each feature lives in its own file in sections/ and is called here.
show_hidden_gems()
