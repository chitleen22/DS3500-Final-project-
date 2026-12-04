def test_genres(client):
    response = client.get("/genres")
    assert response.status_code == 200
    assert response.json() == ["Action", "Comedy", "Drama", "Horror"]


def test_hidden_gems_filters_and_sorts(client):
    response = client.get("/hidden-gems", params={"min_rating": 4.0, "min_count": 10, "max_count": 50})
    assert response.status_code == 200
    assert [gem["title"] for gem in response.json()] == ["Hidden Gem A", "Hidden Gem B"]


def test_hidden_gems_limit(client):
    response = client.get("/hidden-gems", params={"limit": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_hidden_gems_no_matches(client):
    response = client.get("/hidden-gems", params={"min_rating": 5.0, "min_count": 10})
    assert response.status_code == 200
    assert response.json() == []


def test_hidden_gems_reversed_range_returns_400(client):
    response = client.get("/hidden-gems", params={"min_count": 100, "max_count": 10})
    assert response.status_code == 400


def test_hidden_gems_invalid_limit_returns_422(client):
    response = client.get("/hidden-gems", params={"limit": 0})
    assert response.status_code == 422
