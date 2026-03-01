from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.match import Match
from app.schemas.match import MatchCreate, MatchUpdate


def get_all(db: Session) -> list[Match]:
    return db.query(Match).all()


def get_by_id(db: Session, match_id: int) -> Match | None:
    return db.query(Match).filter(Match.id == match_id).first()


def get_by_team(db: Session, team_id: int) -> list[Match]:
    return db.query(Match).filter(
        or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
    ).all()


def create(db: Session, data: MatchCreate) -> Match:
    match = Match(**data.model_dump())
    db.add(match)
    db.commit()
    db.refresh(match)
    return match


def update(db: Session, match_id: int, data: MatchUpdate) -> Match | None:
    match = get_by_id(db, match_id)
    if not match:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(match, field, value)
    db.commit()
    db.refresh(match)
    return match


def delete(db: Session, match_id: int) -> bool:
    match = get_by_id(db, match_id)
    if not match:
        return False
    db.delete(match)
    db.commit()
    return True
