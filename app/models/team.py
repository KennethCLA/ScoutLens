from sqlalchemy import Column, Integer, String, Index
from app.database import Base


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    country = Column(String, nullable=False)
    founded_year = Column(Integer, nullable=True)
    logo_url = Column(String, nullable=True)

    __table_args__ = (Index("ix_teams_name", "name"),)
