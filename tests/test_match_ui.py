"""Exercise the Streamlit form using the real API and a temporary SQLite DB."""

from pathlib import Path
from unittest.mock import Mock

import pytest
import requests
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "match_app.py"


@pytest.fixture
def ui(client, monkeypatch):
    def get(url, **kwargs):
        response = client.get("/match/genres")
        return Mock(ok=response.is_success, json=response.json)

    def post(url, **kwargs):
        assert url.endswith("/match")
        response = client.post("/match", json=kwargs["json"])
        return Mock(ok=response.is_success, json=response.json)

    monkeypatch.setattr("src.match_ui.requests.get", get)
    monkeypatch.setattr("src.match_ui.requests.post", post)
    return AppTest.from_file(str(APP_PATH), default_timeout=15).run()


def test_form_displays_movies_and_explains_both_genre_matches(ui):
    ui.multiselect[0].set_value(["Action"])
    ui.multiselect[1].set_value(["Comedy"])
    ui.button[0].click().run()
    assert not ui.exception
    assert "3 movie(s)" in ui.success[0].value
    table = ui.dataframe[0].value
    assert table["Movie"].tolist() == ["Popular Action Comedy", "Action Comedy", "Another Action Comedy"]
    assert table["Viewer 1 match"].tolist() == ["Action"] * 3
    assert table["Viewer 2 match"].tolist() == ["Comedy"] * 3


def test_form_requires_both_viewers(ui):
    ui.button[0].click().run()
    assert not ui.exception
    assert "Both viewers" in ui.warning[0].value
    assert not ui.dataframe


def test_form_shows_empty_match_message(ui):
    ui.multiselect[0].set_value(["Action"])
    ui.multiselect[1].set_value(["Romance"])
    ui.button[0].click().run()
    assert not ui.exception
    assert "No movies match both viewers" in ui.info[0].value


def test_api_offline_shows_friendly_error(monkeypatch):
    def offline(*args, **kwargs):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr("src.match_ui.requests.get", offline)
    ui = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    assert not ui.exception
    assert "Could not reach the movie API" in ui.error[0].value
