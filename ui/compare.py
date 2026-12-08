"""Compare movies tab: pick 2-5 movies and see their stats side by side."""

import altair as alt
import pandas as pd
import requests
import streamlit as st

from ui.config import API_URL

# One color per movie, dark enough that white text reads on top in light and dark mode
BAR_COLORS = ["#4C6EF5", "#E8590C", "#2B8A3E", "#AE3EC9", "#1098AD"]


@st.cache_data(ttl=600)
def fetch_movie_options():
    response = requests.get(f"{API_URL}/movies", timeout=10)
    response.raise_for_status()
    return response.json()


def movie_label(movie):
    return f"{movie['title']} ({movie['year']})" if movie["year"] else movie["title"]


def rating_chart(results):
    """Horizontal bars in the order the user picked, with the rating written on each bar."""
    chart_data = pd.DataFrame(
        {
            "Movie": [movie_label(m) for m in results],
            "Average rating": [m["avg_rating"] for m in results],
        }
    )
    base = alt.Chart(chart_data).encode(
        y=alt.Y(
            "Movie:N",
            sort=None,  # keep the order the user picked
            title=None,
            axis=alt.Axis(labelLimit=400, ticks=False, domain=False,
                          labelPadding=10, labelFontSize=14),
        ),
    )
    bars = base.mark_bar(size=30, cornerRadiusEnd=8).encode(
        x=alt.X("Average rating:Q", scale=alt.Scale(domain=[0, 5]), axis=None),
        color=alt.Color(
            "Movie:N",
            sort=None,
            scale=alt.Scale(range=BAR_COLORS),
            legend=None,
        ),
        tooltip=["Movie", alt.Tooltip("Average rating:Q", format=".2f")],
    )
    values = base.mark_text(align="right", dx=-10, color="white", fontSize=14, fontWeight="bold").encode(
        x=alt.X("Average rating:Q"),
        text=alt.Text("Average rating:Q", format=".2f"),
    )
    return (
        (bars + values)
        .properties(height=55 * len(chart_data))
        .configure_view(stroke=None)
    )


def render():
    st.header("Compare movies")
    st.caption("Pick 2 to 5 movies to see their ratings and genres side by side.")

    try:
        movies = fetch_movie_options()
    except requests.RequestException:
        st.error("Can't reach the API. Start it with: uvicorn src.api:app --reload")
        return

    labels = {movie["movie_id"]: movie_label(movie) for movie in movies}
    chosen_ids = st.multiselect(
        "Movies",
        options=list(labels),
        format_func=labels.get,
        max_selections=5,
        placeholder="Type a title to search",
    )
    if len(chosen_ids) < 2:
        st.info("Pick at least two movies to compare.")
        return

    response = requests.get(
        f"{API_URL}/movies/compare", params={"ids": chosen_ids}, timeout=10
    )
    if response.status_code != 200:
        st.error(response.json().get(
            "detail", "Couldn't load the comparison."))
        return
    results = response.json()

    # One column per movie
    for column, movie in zip(st.columns(len(results)), results):
        with column:
            st.markdown(f"**{movie_label(movie)}**")
            st.metric("Average rating", f"{movie['avg_rating']:.2f} / 5")
            st.metric("Number of ratings", f"{movie['num_ratings']:,}")
            st.caption(movie["genres"] or "No genres listed")

    st.subheader("Average rating out of 5")
    st.altair_chart(rating_chart(results))
