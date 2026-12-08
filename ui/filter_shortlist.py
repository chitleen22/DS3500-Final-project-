"""Filter + shortlist tab: pick genre, years and minimum rating to see the top movies."""

import pandas as pd
import requests
import streamlit as st

from ui.config import API_URL


def api_error(response):
    """Show the API's error message without a traceback."""
    try:
        detail = response.json().get("detail", "The request could not be completed.")
    except ValueError:
        detail = "The API returned an unexpected response. Check the API server."
    if isinstance(detail, list):
        detail = "; ".join(item.get("msg", "Invalid input") for item in detail)
    st.error(str(detail))


def render():
    st.header("Filter + shortlist")
    st.caption("Pick a genre, a range of years, and a minimum rating to see the top movies. "
               "Results are sorted by average rating, then number of ratings. "
               "Ratings use MovieLens's 0.5-5 scale.")

    try:
        response = requests.get(f"{API_URL}/search/genres", timeout=10)
        if not response.ok:
            api_error(response)
            return
        genres = response.json()
    except requests.RequestException:
        st.error("Can't reach the API. Start it with: uvicorn main:app --reload")
        return
    except ValueError:
        st.error("The API returned an unexpected genre list. Check the API server.")
        return

    with st.form("filter_shortlist"):
        left, right = st.columns(2)
        with left:
            genre = st.selectbox("Genre", ["Any"] + genres)
        with right:
            min_rating = st.slider("Minimum average rating", 0.5, 5.0, 3.5, 0.5)
        year_min, year_max = st.slider("Release years", 1900, 2020, (1990, 2018))
        min_ratings = st.number_input("Minimum number of ratings", min_value=1, value=50, step=1)
        limit = st.number_input("Maximum results", min_value=1, max_value=100, value=10, step=1)
        submitted = st.form_submit_button("Search")

    if not submitted:
        return

    params = {"year_min": year_min, "year_max": year_max, "min_rating": min_rating,
              "min_ratings": int(min_ratings), "limit": int(limit)}
    if genre != "Any":
        params["genre"] = genre

    try:
        with st.spinner("Searching..."):
            response = requests.get(f"{API_URL}/search", params=params, timeout=10)
        if not response.ok:
            api_error(response)
            return
        results = response.json()["results"]
    except requests.RequestException:
        st.error("Can't reach the API. Start it with: uvicorn main:app --reload")
        return
    except (ValueError, KeyError):
        st.error("The API returned unexpected results. Check the API server.")
        return

    if not results:
        st.info("No movies match those filters. Try a wider year range, a lower rating, "
                "or a lower minimum number of ratings.")
        return

    rows = [{"Movie": m["title"], "Year": m["year"],
             "Average rating": m["avg_rating"], "Ratings": m["num_ratings"]} for m in results]
    st.success(f"Found {len(rows)} movie(s).")
    st.dataframe(pd.DataFrame(rows), hide_index=True)