import pytest


# ---------------------------------------------------------------------------
# GET /api/v1/stats
# ---------------------------------------------------------------------------

def test_list_stats_empty(client):
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    assert response.json() == []


def test_list_stats(client, stat):
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["goals"] == 1
    assert response.json()[0]["assists"] == 1


# ---------------------------------------------------------------------------
# GET /api/v1/stats/{id}
# ---------------------------------------------------------------------------

def test_get_stat_by_id(client, stat):
    response = client.get(f"/api/v1/stats/{stat.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["minutes_played"] == 90
    assert data["rating"] == 8.5


def test_get_stat_not_found(client):
    response = client.get("/api/v1/stats/9999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# POST /api/v1/stats
# ---------------------------------------------------------------------------

def test_create_stat(client, player, match):
    payload = {
        "player_id": player.id,
        "match_id": match.id,
        "minutes_played": 75,
        "goals": 2,
        "assists": 0,
        "yellow_cards": 1,
        "red_cards": 0,
        "rating": 7.5,
    }
    response = client.post("/api/v1/stats", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["goals"] == 2
    assert data["minutes_played"] == 75
    assert "id" in data


def test_create_stat_missing_required(client, player):
    # match_id is required
    response = client.post("/api/v1/stats", json={"player_id": player.id})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /api/v1/stats/{id}
# ---------------------------------------------------------------------------

def test_update_stat(client, stat):
    response = client.patch(f"/api/v1/stats/{stat.id}", json={"goals": 3, "rating": 9.0})
    assert response.status_code == 200
    data = response.json()
    assert data["goals"] == 3
    assert data["rating"] == 9.0
    assert data["minutes_played"] == 90  # unchanged


def test_update_stat_not_found(client):
    response = client.patch("/api/v1/stats/9999", json={"goals": 1})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/v1/stats/{id}
# ---------------------------------------------------------------------------

def test_delete_stat(client, stat):
    response = client.delete(f"/api/v1/stats/{stat.id}")
    assert response.status_code == 204
    assert client.get(f"/api/v1/stats/{stat.id}").status_code == 404


def test_delete_stat_not_found(client):
    response = client.delete("/api/v1/stats/9999")
    assert response.status_code == 404
