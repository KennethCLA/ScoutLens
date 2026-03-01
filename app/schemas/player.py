from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class PlayerBase(BaseModel):
    name: str
    date_of_birth: Optional[date] = None
    nationality: Optional[str] = None
    position: Optional[str] = None
    preferred_foot: Optional[str] = None
    current_team_id: Optional[int] = None


class PlayerCreate(PlayerBase):
    pass


class PlayerUpdate(BaseModel):
    name: Optional[str] = None
    date_of_birth: Optional[date] = None
    nationality: Optional[str] = None
    position: Optional[str] = None
    preferred_foot: Optional[str] = None
    current_team_id: Optional[int] = None


class PlayerResponse(PlayerBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
