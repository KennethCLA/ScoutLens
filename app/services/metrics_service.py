from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.player_match_stat import PlayerMatchStat


def goals_per_90(player_id: int, db: Session) -> float:
    result = db.query(
        func.sum(PlayerMatchStat.goals),
        func.sum(PlayerMatchStat.minutes_played),
    ).filter(PlayerMatchStat.player_id == player_id).one()
    total_goals, total_minutes = result
    if not total_minutes:
        return 0.0
    return (total_goals or 0) / total_minutes * 90


def assists_per_90(player_id: int, db: Session) -> float:
    result = db.query(
        func.sum(PlayerMatchStat.assists),
        func.sum(PlayerMatchStat.minutes_played),
    ).filter(PlayerMatchStat.player_id == player_id).one()
    total_assists, total_minutes = result
    if not total_minutes:
        return 0.0
    return (total_assists or 0) / total_minutes * 90


def average_rating(player_id: int, db: Session) -> float | None:
    result = db.query(func.avg(PlayerMatchStat.rating)).filter(
        PlayerMatchStat.player_id == player_id,
        PlayerMatchStat.rating.isnot(None),
    ).scalar()
    return float(result) if result is not None else None


def performance_index(player_id: int, db: Session) -> float:
    g90 = goals_per_90(player_id, db)
    a90 = assists_per_90(player_id, db)
    avg_r = average_rating(player_id, db)
    rating_component = (avg_r / 10) if avg_r is not None else 0.0
    return (g90 * 0.4) + (a90 * 0.3) + (rating_component * 0.3)
