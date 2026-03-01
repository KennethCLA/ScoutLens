from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class MatchBase(BaseModel):
    home_team_id: int
    away_team_id: int
    competition: Optional[str] = None
    match_date: Optional[date] = None
    home_score: Optional[int] = None
    away_score: Optional[int] = None


class MatchCreate(MatchBase):
    pass


class MatchUpdate(BaseModel):
    home_team_id: Optional[int] = None
    away_team_id: Optional[int] = None
    competition: Optional[str] = None
    match_date: Optional[date] = None
    home_score: Optional[int] = None
    away_score: Optional[int] = None


class MatchResponse(MatchBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
