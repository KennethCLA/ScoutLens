from sqlalchemy.orm import Session
from app.models.player_match_stat import PlayerMatchStat
from app.schemas.player_match_stat import PlayerMatchStatCreate, PlayerMatchStatUpdate


def get_all(db: Session) -> list[PlayerMatchStat]:
    return db.query(PlayerMatchStat).all()


def get_by_id(db: Session, stat_id: int) -> PlayerMatchStat | None:
    return db.query(PlayerMatchStat).filter(PlayerMatchStat.id == stat_id).first()


def get_by_player(db: Session, player_id: int) -> list[PlayerMatchStat]:
    return db.query(PlayerMatchStat).filter(PlayerMatchStat.player_id == player_id).all()


def get_by_match(db: Session, match_id: int) -> list[PlayerMatchStat]:
    return db.query(PlayerMatchStat).filter(PlayerMatchStat.match_id == match_id).all()


def create(db: Session, data: PlayerMatchStatCreate) -> PlayerMatchStat:
    stat = PlayerMatchStat(**data.model_dump())
    db.add(stat)
    db.commit()
    db.refresh(stat)
    return stat


def update(db: Session, stat_id: int, data: PlayerMatchStatUpdate) -> PlayerMatchStat | None:
    stat = get_by_id(db, stat_id)
    if not stat:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(stat, field, value)
    db.commit()
    db.refresh(stat)
    return stat


def delete(db: Session, stat_id: int) -> bool:
    stat = get_by_id(db, stat_id)
    if not stat:
        return False
    db.delete(stat)
    db.commit()
    return True
