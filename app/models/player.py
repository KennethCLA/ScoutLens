from sqlalchemy import Column, Integer, String, Date, ForeignKey, Index
from app.database import Base


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    nationality = Column(String, nullable=True)
    position = Column(String, nullable=True)
    preferred_foot = Column(String, nullable=True)
    current_team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)

    __table_args__ = (Index("ix_players_current_team_id", "current_team_id"),)
