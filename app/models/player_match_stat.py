from sqlalchemy import Column, Integer, Float, ForeignKey, Index
from app.database import Base


class PlayerMatchStat(Base):
    __tablename__ = "player_match_stats"

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    minutes_played = Column(Integer, nullable=True)
    goals = Column(Integer, nullable=True, default=0)
    assists = Column(Integer, nullable=True, default=0)
    yellow_cards = Column(Integer, nullable=True, default=0)
    red_cards = Column(Integer, nullable=True, default=0)
    rating = Column(Float, nullable=True)

    __table_args__ = (
        Index("ix_player_match_stats_player_id", "player_id"),
        Index("ix_player_match_stats_match_id", "match_id"),
        Index("ix_player_match_stats_player_match", "player_id", "match_id"),
    )
