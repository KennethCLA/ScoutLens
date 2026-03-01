"""
Shared fixtures for the ScoutLens test suite.

All tests run against an in-memory SQLite database — no PostgreSQL required.
Each test function receives a fresh database transaction that is rolled back
after the test completes, keeping tests fully isolated.
"""
import pytest
from datetime import date
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match
from app.models.player_match_stat import PlayerMatchStat

# ---------------------------------------------------------------------------
# Engine (session-scoped — created once for the entire test run)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def engine():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    # Enable FK enforcement in SQLite (off by default)
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, _):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


# ---------------------------------------------------------------------------
# Database session (function-scoped — rolled back after each test)
# ---------------------------------------------------------------------------

@pytest.fixture
def db(engine):
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


# ---------------------------------------------------------------------------
# FastAPI TestClient with overridden get_db dependency
# ---------------------------------------------------------------------------

@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Reusable entity fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def team(db):
    t = Team(name="FC Barcelona", country="Spain", founded_year=1899)
    db.add(t)
    db.flush()
    return t


@pytest.fixture
def away_team(db):
    t = Team(name="Real Madrid", country="Spain", founded_year=1902)
    db.add(t)
    db.flush()
    return t


@pytest.fixture
def player(db, team):
    p = Player(
        name="Lamine Yamal",
        date_of_birth=date(2007, 7, 13),
        nationality="Spanish",
        position="RW",
        preferred_foot="right",
        current_team_id=team.id,
    )
    db.add(p)
    db.flush()
    return p


@pytest.fixture
def match(db, team, away_team):
    m = Match(
        home_team_id=team.id,
        away_team_id=away_team.id,
        competition="La Liga",
        match_date=date(2025, 10, 26),
        home_score=2,
        away_score=1,
    )
    db.add(m)
    db.flush()
    return m


@pytest.fixture
def stat(db, player, match):
    s = PlayerMatchStat(
        player_id=player.id,
        match_id=match.id,
        minutes_played=90,
        goals=1,
        assists=1,
        yellow_cards=0,
        red_cards=0,
        rating=8.5,
    )
    db.add(s)
    db.flush()
    return s
