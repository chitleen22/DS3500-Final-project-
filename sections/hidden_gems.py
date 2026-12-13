import logging

import altair as alt
import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records

logger = logging.getLogger(__name__)


def gems_chart(gems_df):
    """Scatter plot where hovering a dot shows the movie's title, year, rating and count."""
    # Leave a little room above and below so dots on the edge aren't cut off.
    y_min = gems_df["avg_rating"].min() - 0.05
    y_max = min(gems_df["avg_rating"].max() + 0.05, 5.0)
    return alt.Chart(gems_df).mark_circle(size=90, opacity=0.8).encode(
        x=alt.X("num_ratings:Q", title="Number of ratings (fewer = more hidden)",
                scale=alt.Scale(domain=[0, gems_df["num_ratings"].max() + 3], nice=False)),
        y=alt.Y("avg_rating:Q", title="Average rating",
                scale=alt.Scale(domain=[y_min, y_max], nice=False)),
        tooltip=[
            alt.Tooltip("title:N", title="Movie"),
            alt.Tooltip("year:Q", title="Year", format="d"),
            alt.Tooltip("avg_rating:Q", title="Average rating", format=".2f"),
            alt.Tooltip("num_ratings:Q", title="Ratings"),
        ],
    ).interactive()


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
    st.success(f"Found {len(gems_df)} hidden gem(s).")
    st.caption("Each dot is a movie. Hover over one to see it. The best gems are high up and far left.")
    st.altair_chart(gems_chart(gems_df), width="stretch")

    table = gems_df[["title", "year", "avg_rating", "num_ratings"]].rename(columns={
        "title": "Movie", "year": "Year", "avg_rating": "Average rating", "num_ratings": "Ratings",
    })
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        height=(len(table) + 1) * 35 + 3,
        column_config={
            "Year": st.column_config.NumberColumn(format="%d"),
            "Average rating": st.column_config.NumberColumn(format="%.2f"),
        },
    )
    st.caption("Sorted by average rating, best first. Click a column header to re-sort. "
               "Averages from only a few ratings are less reliable.")
    logger.info(f"Displayed hidden gems: rows={len(gems_df)}")
