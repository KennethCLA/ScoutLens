from sqlalchemy.orm import Session
from app.models.team import Team
from app.schemas.team import TeamCreate, TeamUpdate


def get_all(db: Session) -> list[Team]:
    return db.query(Team).all()


def get_by_id(db: Session, team_id: int) -> Team | None:
    return db.query(Team).filter(Team.id == team_id).first()


def create(db: Session, data: TeamCreate) -> Team:
    team = Team(**data.model_dump())
    db.add(team)
    db.commit()
    db.refresh(team)
    return team


def update(db: Session, team_id: int, data: TeamUpdate) -> Team | None:
    team = get_by_id(db, team_id)
    if not team:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(team, field, value)
    db.commit()
    db.refresh(team)
    return team


def delete(db: Session, team_id: int) -> bool:
    team = get_by_id(db, team_id)
    if not team:
        return False
    db.delete(team)
    db.commit()
    return True
