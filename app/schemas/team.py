from pydantic import BaseModel, ConfigDict
from typing import Optional


class TeamBase(BaseModel):
    name: str
    country: str
    founded_year: Optional[int] = None
    logo_url: Optional[str] = None


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    country: Optional[str] = None
    founded_year: Optional[int] = None
    logo_url: Optional[str] = None


class TeamResponse(TeamBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
