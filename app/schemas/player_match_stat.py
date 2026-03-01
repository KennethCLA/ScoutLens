from pydantic import BaseModel, ConfigDict
from typing import Optional


class PlayerMatchStatBase(BaseModel):
    player_id: int
    match_id: int
    minutes_played: Optional[int] = None
    goals: Optional[int] = 0
    assists: Optional[int] = 0
    yellow_cards: Optional[int] = 0
    red_cards: Optional[int] = 0
    rating: Optional[float] = None


class PlayerMatchStatCreate(PlayerMatchStatBase):
    pass


class PlayerMatchStatUpdate(BaseModel):
    player_id: Optional[int] = None
    match_id: Optional[int] = None
    minutes_played: Optional[int] = None
    goals: Optional[int] = None
    assists: Optional[int] = None
    yellow_cards: Optional[int] = None
    red_cards: Optional[int] = None
    rating: Optional[float] = None


class PlayerMatchStatResponse(PlayerMatchStatBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class PlayerMetrics(BaseModel):
    player_id: int
    goals_per_90: float
    assists_per_90: float
    avg_rating: Optional[float]
    performance_index: float
