import pytest


# ---------------------------------------------------------------------------
# GET /api/v1/players
# ---------------------------------------------------------------------------

def test_list_players_empty(client):
    response = client.get("/api/v1/players/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_players(client, player):
    response = client.get("/api/v1/players/")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Lamine Yamal"


def test_list_players_filter_by_team(client, player, team, away_team, db):
    from app.models.player import Player

    other = Player(name="Vinicius Jr", nationality="Brazilian", current_team_id=away_team.id)
    db.add(other)
    db.flush()

    response = client.get(f"/api/v1/players/?team_id={team.id}")
    assert response.status_code == 200
    names = [p["name"] for p in response.json()]
    assert "Lamine Yamal" in names
    assert "Vinicius Jr" not in names


def test_list_players_filter_no_results(client, player, team):
    response = client.get("/api/v1/players/?team_id=9999")
    assert response.status_code == 200
    assert response.json() == []


# ---------------------------------------------------------------------------
# GET /api/v1/players/{id}
# ---------------------------------------------------------------------------

def test_get_player_by_id(client, player):
    response = client.get(f"/api/v1/players/{player.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Lamine Yamal"
    assert data["position"] == "RW"


def test_get_player_not_found(client):
    response = client.get("/api/v1/players/9999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# POST /api/v1/players
# ---------------------------------------------------------------------------

def test_create_player(client, team):
    payload = {
        "name": "Pedri",
        "nationality": "Spanish",
        "position": "CM",
        "preferred_foot": "right",
        "current_team_id": team.id,
    }
    response = client.post("/api/v1/players/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Pedri"
    assert data["current_team_id"] == team.id


def test_create_player_missing_name(client):
    response = client.post("/api/v1/players/", json={"nationality": "Spanish"})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /api/v1/players/{id}
# ---------------------------------------------------------------------------

def test_update_player(client, player):
    response = client.patch(f"/api/v1/players/{player.id}", json={"position": "LW"})
    assert response.status_code == 200
    assert response.json()["position"] == "LW"
    assert response.json()["name"] == "Lamine Yamal"


def test_update_player_not_found(client):
    response = client.patch("/api/v1/players/9999", json={"position": "ST"})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/v1/players/{id}
# ---------------------------------------------------------------------------

def test_delete_player(client, player):
    response = client.delete(f"/api/v1/players/{player.id}")
    assert response.status_code == 204
    assert client.get(f"/api/v1/players/{player.id}").status_code == 404


def test_delete_player_not_found(client):
    response = client.delete("/api/v1/players/9999")
    assert response.status_code == 404
