import logging

import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records

logger = logging.getLogger(__name__)


def show_hidden_gems():
    st.header("Hidden Gems: highly rated movies most people haven't seen")
    min_rating = st.slider("Minimum average rating", 3.0, 5.0, 4.0, 0.1)
    min_count = st.slider("Minimum number of ratings", 1, 100, 10)
    # Starting this slider at min_count means the range can never be reversed.
    max_count = st.slider("Maximum number of ratings", min_count, 300, max(50, min_count))
    limit = st.slider("Number of movies to show", 5, 50, 20)

    try:
        gems = fetch_records("/hidden-gems", {
            "min_rating": min_rating, "min_count": min_count,
            "max_count": max_count, "limit": limit,
        })
    except requests.RequestException as error:
        logger.warning(f"Cannot retrieve hidden gems: {error}")
        st.error("Cannot load hidden gems. Check that the API is running.")
        return

    if not gems:
        st.info("No hidden gems match these filters. Try loosening them.")
        return

    gems_df = pd.DataFrame(gems)
    st.scatter_chart(gems_df, x="num_ratings", y="avg_rating")
    st.dataframe(gems_df[["title", "year", "avg_rating", "num_ratings"]], hide_index=True)
    logger.info(f"Displayed hidden gems: rows={len(gems_df)}")
