"""Streamlit component that C can place inside the shared app's match tab."""

import os

import pandas as pd
import requests
import streamlit as st


def api_error(response):
    """Show the API's validation/setup message without a traceback."""
    try:
        detail = response.json().get("detail", "The request could not be completed.")
    except ValueError:
        detail = "The API returned an unexpected response. Check the API server."
    if isinstance(detail, list):
        detail = "; ".join(item.get("msg", "Invalid input") for item in detail)
    st.error(str(detail))


def render_two_viewer_match(api_base_url=None):
    base_url = (api_base_url or os.environ.get("MOVIE_API_URL", "http://127.0.0.1:8000")).rstrip("/")
    st.subheader("Find a movie for both of you")
    st.write("Choose each person's favorite genres to find movies that fit both viewers.")
    st.caption("Each movie must match at least one genre from each person. "
               "Results are sorted by average rating, then number of ratings.")

    try:
        response = requests.get(f"{base_url}/match/genres", timeout=10)
        if not response.ok:
            api_error(response)
            return
        genres = response.json()["genres"]
    except requests.RequestException:
        st.error("Could not reach the movie API. Start the API server and try again.")
        return
    except (ValueError, KeyError):
        st.error("The API returned an unexpected genre list. Check the API server.")
        return
    if not genres:
        st.warning("No genres are available yet. Load the MovieLens data first.")
        return

    with st.form("two_viewer_match"):
        left, right = st.columns(2)
        with left:
            viewer1 = st.multiselect("Viewer 1 genres", genres, key="match_viewer1")
        with right:
            viewer2 = st.multiselect("Viewer 2 genres", genres, key="match_viewer2")
        min_rating = st.slider("Minimum average rating", 0.0, 5.0, 3.0, 0.5)
        min_ratings = st.number_input("Minimum number of ratings", min_value=1, value=10, step=1)
        limit = st.number_input("Maximum results", min_value=1, max_value=100, value=10, step=1)
        submitted = st.form_submit_button("Find movies")

    if not submitted:
        return
    if not viewer1 or not viewer2:
        st.warning("Both viewers need to select at least one genre.")
        return
    payload = {"viewer1_genres": viewer1, "viewer2_genres": viewer2,
               "min_rating": min_rating, "min_num_ratings": int(min_ratings), "limit": int(limit)}
    try:
        with st.spinner("Finding movies for both viewers..."):
            response = requests.post(f"{base_url}/match", json=payload, timeout=10)
        if not response.ok:
            api_error(response)
            return
        movies = response.json()["movies"]
    except requests.RequestException:
        st.error("Could not reach the movie API. Check the server and try again.")
        return
    except (ValueError, KeyError):
        st.error("The API returned unexpected movie results. Check the API server.")
        return
    if not movies:
        st.info("No movies match both viewers with these filters. "
                "Try adding genres or lowering the minimum rating or rating count.")
        return

    rows = [{"Movie": movie["title"], "Year": movie["year"],
             "Average rating": movie["avg_rating"], "Ratings": movie["num_ratings"],
             "Genres": ", ".join(movie["genres"]),
             "Viewer 1 match": ", ".join(movie["viewer1_matches"]),
             "Viewer 2 match": ", ".join(movie["viewer2_matches"])} for movie in movies]
    st.success(f"Found {len(rows)} movie(s) that match both viewers.")
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption("Genre matches are a starting point, not a guarantee that both people will enjoy a movie. "
               "Average ratings use MovieLens's 0.5–5 scale.")
