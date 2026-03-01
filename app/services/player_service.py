from sqlalchemy.orm import Session
from app.models.player import Player
from app.schemas.player import PlayerCreate, PlayerUpdate


def get_all(db: Session) -> list[Player]:
    return db.query(Player).all()


def get_by_id(db: Session, player_id: int) -> Player | None:
    return db.query(Player).filter(Player.id == player_id).first()


def get_by_team(db: Session, team_id: int) -> list[Player]:
    return db.query(Player).filter(Player.current_team_id == team_id).all()


def create(db: Session, data: PlayerCreate) -> Player:
    player = Player(**data.model_dump())
    db.add(player)
    db.commit()
    db.refresh(player)
    return player


def update(db: Session, player_id: int, data: PlayerUpdate) -> Player | None:
    player = get_by_id(db, player_id)
    if not player:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(player, field, value)
    db.commit()
    db.refresh(player)
    return player


def delete(db: Session, player_id: int) -> bool:
    player = get_by_id(db, player_id)
    if not player:
        return False
    db.delete(player)
    db.commit()
    return True
