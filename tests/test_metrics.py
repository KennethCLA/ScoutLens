"""
Tests for Phase 2 analytics — metrics_service and the /metrics endpoint.
Uses the db fixture directly for unit-level testing of service functions,
and the client fixture for endpoint-level integration testing.
"""
import pytest
from datetime import date

from app.models.team import Team
from app.models.player import Player
from app.models.match import Match
from app.models.player_match_stat import PlayerMatchStat
from app.services import metrics_service


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _seed_player_with_stats(db, goals_list, assists_list, minutes_list, ratings):
    """Insert a player with multiple match stat rows and return the player."""
    team = Team(name="Test Team", country="Test")
    db.add(team)
    db.flush()

    opp = Team(name="Opponent", country="Test")
    db.add(opp)
    db.flush()

    player = Player(name="Test Player", current_team_id=team.id)
    db.add(player)
    db.flush()

    for goals, assists, minutes, rating in zip(goals_list, assists_list, minutes_list, ratings):
        match = Match(
            home_team_id=team.id,
            away_team_id=opp.id,
            match_date=date(2025, 1, 1),
        )
        db.add(match)
        db.flush()
        stat = PlayerMatchStat(
            player_id=player.id,
            match_id=match.id,
            minutes_played=minutes,
            goals=goals,
            assists=assists,
            rating=rating,
        )
        db.add(stat)
        db.flush()

    return player


# ---------------------------------------------------------------------------
# Unit tests — metrics_service functions
# ---------------------------------------------------------------------------

class TestGoalsPer90:
    def test_basic_calculation(self, db):
        player = _seed_player_with_stats(db, [1], [0], [90], [7.0])
        assert metrics_service.goals_per_90(player.id, db) == pytest.approx(1.0)

    def test_multiple_matches(self, db):
        # 3 goals across 270 minutes → 1.0 per 90
        player = _seed_player_with_stats(db, [1, 1, 1], [0, 0, 0], [90, 90, 90], [7.0, 7.0, 7.0])
        assert metrics_service.goals_per_90(player.id, db) == pytest.approx(1.0)

    def test_no_minutes_returns_zero(self, db):
        player = _seed_player_with_stats(db, [0], [0], [0], [None])
        assert metrics_service.goals_per_90(player.id, db) == 0.0

    def test_no_stats_returns_zero(self, db):
        team = Team(name="Empty Team", country="Nowhere")
        db.add(team)
        db.flush()
        player = Player(name="No Stats", current_team_id=team.id)
        db.add(player)
        db.flush()
        assert metrics_service.goals_per_90(player.id, db) == 0.0

    def test_partial_minutes(self, db):
        # 1 goal in 45 minutes → 2.0 per 90
        player = _seed_player_with_stats(db, [1], [0], [45], [7.0])
        assert metrics_service.goals_per_90(player.id, db) == pytest.approx(2.0)


class TestAssistsPer90:
    def test_basic_calculation(self, db):
        player = _seed_player_with_stats(db, [0], [1], [90], [7.0])
        assert metrics_service.assists_per_90(player.id, db) == pytest.approx(1.0)

    def test_zero_assists(self, db):
        player = _seed_player_with_stats(db, [1], [0], [90], [7.0])
        assert metrics_service.assists_per_90(player.id, db) == 0.0

    def test_no_minutes_returns_zero(self, db):
        player = _seed_player_with_stats(db, [0], [2], [0], [None])
        assert metrics_service.assists_per_90(player.id, db) == 0.0


class TestAverageRating:
    def test_single_rating(self, db):
        player = _seed_player_with_stats(db, [0], [0], [90], [8.0])
        assert metrics_service.average_rating(player.id, db) == pytest.approx(8.0)

    def test_multiple_ratings_averaged(self, db):
        player = _seed_player_with_stats(db, [0, 0], [0, 0], [90, 90], [7.0, 9.0])
        assert metrics_service.average_rating(player.id, db) == pytest.approx(8.0)

    def test_null_ratings_excluded(self, db):
        # One rated match (8.0), one unrated — avg should be 8.0 not (8.0+None)/2
        player = _seed_player_with_stats(db, [0, 0], [0, 0], [90, 90], [8.0, None])
        assert metrics_service.average_rating(player.id, db) == pytest.approx(8.0)

    def test_all_null_ratings_returns_none(self, db):
        player = _seed_player_with_stats(db, [0], [0], [90], [None])
        assert metrics_service.average_rating(player.id, db) is None


class TestPerformanceIndex:
    def test_formula_correctness(self, db):
        # 1 goal/90min, 1 assist/90min, avg rating 10.0
        # index = (1.0 * 0.4) + (1.0 * 0.3) + (10.0/10 * 0.3) = 0.4 + 0.3 + 0.3 = 1.0
        player = _seed_player_with_stats(db, [1], [1], [90], [10.0])
        assert metrics_service.performance_index(player.id, db) == pytest.approx(1.0)

    def test_no_stats_returns_zero(self, db):
        team = Team(name="Ghost Team", country="Nowhere")
        db.add(team)
        db.flush()
        player = Player(name="Ghost Player", current_team_id=team.id)
        db.add(player)
        db.flush()
        assert metrics_service.performance_index(player.id, db) == pytest.approx(0.0)

    def test_no_rating_component_excluded(self, db):
        # 1 goal/90, 0 assists/90, no rating
        # index = (1.0 * 0.4) + (0.0 * 0.3) + (0.0 * 0.3) = 0.4
        player = _seed_player_with_stats(db, [1], [0], [90], [None])
        assert metrics_service.performance_index(player.id, db) == pytest.approx(0.4)


# ---------------------------------------------------------------------------
# Integration tests — GET /api/v1/players/{id}/metrics endpoint
# ---------------------------------------------------------------------------

class TestMetricsEndpoint:
    def test_returns_all_fields(self, client, db):
        player = _seed_player_with_stats(db, [1], [1], [90], [8.5])
        response = client.get(f"/api/v1/players/{player.id}/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "goals_per_90" in data
        assert "assists_per_90" in data
        assert "avg_rating" in data
        assert "performance_index" in data
        assert data["player_id"] == player.id

    def test_values_are_correct(self, client, db):
        # 2 goals, 1 assist, 90 min, rating 9.0
        player = _seed_player_with_stats(db, [2], [1], [90], [9.0])
        response = client.get(f"/api/v1/players/{player.id}/metrics")
        data = response.json()
        assert data["goals_per_90"] == pytest.approx(2.0)
        assert data["assists_per_90"] == pytest.approx(1.0)
        assert data["avg_rating"] == pytest.approx(9.0)

    def test_player_with_no_stats(self, client, db):
        team = Team(name="Test Team", country="Test")
        db.add(team)
        db.flush()
        player = Player(name="No Stats Player", current_team_id=team.id)
        db.add(player)
        db.flush()

        response = client.get(f"/api/v1/players/{player.id}/metrics")
        assert response.status_code == 200
        data = response.json()
        assert data["goals_per_90"] == 0.0
        assert data["assists_per_90"] == 0.0
        assert data["avg_rating"] is None
        assert data["performance_index"] == 0.0
