"""
Seed script — run standalone: python scripts/seed.py
Requires DATABASE_URL env var or defaults to Docker Compose target.
"""
import sys
import os
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import SessionLocal, engine, Base
import app.models.team  # noqa: F401
import app.models.player  # noqa: F401
import app.models.match  # noqa: F401
import app.models.player_match_stat  # noqa: F401
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match
from app.models.player_match_stat import PlayerMatchStat

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Teams
    teams = [
        Team(name="FC Barcelona", country="Spain", founded_year=1899, logo_url=None),
        Team(name="Real Madrid", country="Spain", founded_year=1902, logo_url=None),
        Team(name="Manchester City", country="England", founded_year=1880, logo_url=None),
    ]
    db.add_all(teams)
    db.commit()
    for t in teams:
        db.refresh(t)

    barca, real, city = teams

    # Players
    players = [
        Player(name="Lamine Yamal", date_of_birth=date(2007, 7, 13), nationality="Spanish",
               position="RW", preferred_foot="right", current_team_id=barca.id),
        Player(name="Pedri", date_of_birth=date(2002, 11, 25), nationality="Spanish",
               position="CM", preferred_foot="right", current_team_id=barca.id),
        Player(name="Vinicius Jr", date_of_birth=date(2000, 7, 12), nationality="Brazilian",
               position="LW", preferred_foot="right", current_team_id=real.id),
        Player(name="Jude Bellingham", date_of_birth=date(2003, 6, 29), nationality="English",
               position="CM", preferred_foot="right", current_team_id=real.id),
        Player(name="Erling Haaland", date_of_birth=date(2000, 7, 21), nationality="Norwegian",
               position="ST", preferred_foot="left", current_team_id=city.id),
        Player(name="Phil Foden", date_of_birth=date(2000, 5, 28), nationality="English",
               position="CAM", preferred_foot="left", current_team_id=city.id),
    ]
    db.add_all(players)
    db.commit()
    for p in players:
        db.refresh(p)

    yamal, pedri, vini, bellingham, haaland, foden = players

    # Matches
    matches = [
        Match(home_team_id=barca.id, away_team_id=real.id, competition="La Liga",
              match_date=date(2025, 10, 26), home_score=2, away_score=1),
        Match(home_team_id=real.id, away_team_id=city.id, competition="Champions League",
              match_date=date(2025, 11, 5), home_score=1, away_score=3),
        Match(home_team_id=city.id, away_team_id=barca.id, competition="Champions League",
              match_date=date(2025, 11, 26), home_score=2, away_score=2),
        Match(home_team_id=barca.id, away_team_id=city.id, competition="Champions League",
              match_date=date(2025, 12, 10), home_score=3, away_score=1),
    ]
    db.add_all(matches)
    db.commit()
    for m in matches:
        db.refresh(m)

    m1, m2, m3, m4 = matches

    # Player match stats
    stats = [
        # Match 1: Barca vs Real
        PlayerMatchStat(player_id=yamal.id, match_id=m1.id, minutes_played=90, goals=1, assists=1, yellow_cards=0, red_cards=0, rating=8.5),
        PlayerMatchStat(player_id=pedri.id, match_id=m1.id, minutes_played=85, goals=1, assists=0, yellow_cards=1, red_cards=0, rating=7.8),
        PlayerMatchStat(player_id=vini.id, match_id=m1.id, minutes_played=90, goals=1, assists=0, yellow_cards=0, red_cards=0, rating=7.2),
        PlayerMatchStat(player_id=bellingham.id, match_id=m1.id, minutes_played=90, goals=0, assists=1, yellow_cards=0, red_cards=0, rating=7.0),
        # Match 2: Real vs City
        PlayerMatchStat(player_id=vini.id, match_id=m2.id, minutes_played=90, goals=0, assists=0, yellow_cards=1, red_cards=0, rating=6.0),
        PlayerMatchStat(player_id=bellingham.id, match_id=m2.id, minutes_played=90, goals=1, assists=0, yellow_cards=0, red_cards=0, rating=7.5),
        PlayerMatchStat(player_id=haaland.id, match_id=m2.id, minutes_played=90, goals=2, assists=1, yellow_cards=0, red_cards=0, rating=9.2),
        PlayerMatchStat(player_id=foden.id, match_id=m2.id, minutes_played=80, goals=1, assists=1, yellow_cards=0, red_cards=0, rating=8.0),
        # Match 3: City vs Barca
        PlayerMatchStat(player_id=haaland.id, match_id=m3.id, minutes_played=90, goals=1, assists=0, yellow_cards=0, red_cards=0, rating=7.5),
        PlayerMatchStat(player_id=yamal.id, match_id=m3.id, minutes_played=90, goals=1, assists=1, yellow_cards=0, red_cards=0, rating=8.0),
        # Match 4: Barca vs City
        PlayerMatchStat(player_id=yamal.id, match_id=m4.id, minutes_played=90, goals=2, assists=0, yellow_cards=0, red_cards=0, rating=9.0),
        PlayerMatchStat(player_id=haaland.id, match_id=m4.id, minutes_played=90, goals=1, assists=0, yellow_cards=1, red_cards=0, rating=7.0),
    ]
    db.add_all(stats)
    db.commit()

    print("Seed complete.")
    print(f"  Teams:   {len(teams)}")
    print(f"  Players: {len(players)}")
    print(f"  Matches: {len(matches)}")
    print(f"  Stats:   {len(stats)}")

finally:
    db.close()
