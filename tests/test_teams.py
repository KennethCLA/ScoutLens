import pytest


# ---------------------------------------------------------------------------
# GET /api/v1/teams
# ---------------------------------------------------------------------------

def test_list_teams_empty(client):
    response = client.get("/api/v1/teams/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_teams_returns_all(client, team):
    response = client.get("/api/v1/teams/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "FC Barcelona"


# ---------------------------------------------------------------------------
# GET /api/v1/teams/{id}
# ---------------------------------------------------------------------------

def test_get_team_by_id(client, team):
    response = client.get(f"/api/v1/teams/{team.id}")
    assert response.status_code == 200
    assert response.json()["name"] == "FC Barcelona"
    assert response.json()["country"] == "Spain"


def test_get_team_not_found(client):
    response = client.get("/api/v1/teams/9999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# POST /api/v1/teams
# ---------------------------------------------------------------------------

def test_create_team(client):
    payload = {"name": "Manchester City", "country": "England", "founded_year": 1880}
    response = client.post("/api/v1/teams/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Manchester City"
    assert data["country"] == "England"
    assert "id" in data


def test_create_team_minimal(client):
    payload = {"name": "Test FC", "country": "Testland"}
    response = client.post("/api/v1/teams/", json=payload)
    assert response.status_code == 201
    assert response.json()["founded_year"] is None


def test_create_team_missing_required_field(client):
    response = client.post("/api/v1/teams/", json={"name": "Missing Country"})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /api/v1/teams/{id}
# ---------------------------------------------------------------------------

def test_update_team(client, team):
    response = client.patch(f"/api/v1/teams/{team.id}", json={"founded_year": 1900})
    assert response.status_code == 200
    assert response.json()["founded_year"] == 1900
    assert response.json()["name"] == "FC Barcelona"  # unchanged


def test_update_team_not_found(client):
    response = client.patch("/api/v1/teams/9999", json={"name": "Ghost"})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/v1/teams/{id}
# ---------------------------------------------------------------------------

def test_delete_team(client, team):
    response = client.delete(f"/api/v1/teams/{team.id}")
    assert response.status_code == 204
    # Verify it's gone
    assert client.get(f"/api/v1/teams/{team.id}").status_code == 404


def test_delete_team_not_found(client):
    response = client.delete("/api/v1/teams/9999")
    assert response.status_code == 404
