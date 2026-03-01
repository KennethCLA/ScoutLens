import pytest


# ---------------------------------------------------------------------------
# GET /api/v1/matches
# ---------------------------------------------------------------------------

def test_list_matches_empty(client):
    response = client.get("/api/v1/matches/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_matches(client, match):
    response = client.get("/api/v1/matches/")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["competition"] == "La Liga"


def test_list_matches_filter_by_home_team(client, match, team):
    response = client.get(f"/api/v1/matches/?team_id={team.id}")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_list_matches_filter_by_away_team(client, match, away_team):
    response = client.get(f"/api/v1/matches/?team_id={away_team.id}")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_list_matches_filter_no_results(client, match):
    response = client.get("/api/v1/matches/?team_id=9999")
    assert response.status_code == 200
    assert response.json() == []


# ---------------------------------------------------------------------------
# GET /api/v1/matches/{id}
# ---------------------------------------------------------------------------

def test_get_match_by_id(client, match):
    response = client.get(f"/api/v1/matches/{match.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["competition"] == "La Liga"
    assert data["home_score"] == 2
    assert data["away_score"] == 1


def test_get_match_not_found(client):
    response = client.get("/api/v1/matches/9999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# POST /api/v1/matches
# ---------------------------------------------------------------------------

def test_create_match(client, team, away_team):
    payload = {
        "home_team_id": team.id,
        "away_team_id": away_team.id,
        "competition": "Champions League",
        "match_date": "2025-11-05",
        "home_score": 1,
        "away_score": 3,
    }
    response = client.post("/api/v1/matches/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["competition"] == "Champions League"
    assert data["home_score"] == 1


def test_create_match_missing_required(client, team):
    # away_team_id is required
    response = client.post("/api/v1/matches/", json={"home_team_id": team.id})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /api/v1/matches/{id}
# ---------------------------------------------------------------------------

def test_update_match(client, match):
    response = client.patch(f"/api/v1/matches/{match.id}", json={"home_score": 3})
    assert response.status_code == 200
    assert response.json()["home_score"] == 3
    assert response.json()["competition"] == "La Liga"


def test_update_match_not_found(client):
    response = client.patch("/api/v1/matches/9999", json={"home_score": 1})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/v1/matches/{id}
# ---------------------------------------------------------------------------

def test_delete_match(client, match):
    response = client.delete(f"/api/v1/matches/{match.id}")
    assert response.status_code == 204
    assert client.get(f"/api/v1/matches/{match.id}").status_code == 404


def test_delete_match_not_found(client):
    response = client.delete("/api/v1/matches/9999")
    assert response.status_code == 404
