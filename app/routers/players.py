from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from app.database import get_db
from app.schemas.player import PlayerCreate, PlayerUpdate, PlayerResponse
from app.services import player_service

router = APIRouter(prefix="/players", tags=["players"])

DbDep = Annotated[Session, Depends(get_db)]


@router.get("/", response_model=list[PlayerResponse])
def list_players(db: DbDep, team_id: Optional[int] = Query(default=None)):
    if team_id is not None:
        return player_service.get_by_team(db, team_id)
    return player_service.get_all(db)


@router.get("/{player_id}", response_model=PlayerResponse)
def get_player(player_id: int, db: DbDep):
    player = player_service.get_by_id(db, player_id)
    if not player:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player not found")
    return player


@router.post("/", response_model=PlayerResponse, status_code=status.HTTP_201_CREATED)
def create_player(data: PlayerCreate, db: DbDep):
    return player_service.create(db, data)


@router.patch("/{player_id}", response_model=PlayerResponse)
def update_player(player_id: int, data: PlayerUpdate, db: DbDep):
    player = player_service.update(db, player_id, data)
    if not player:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player not found")
    return player


@router.delete("/{player_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_player(player_id: int, db: DbDep):
    if not player_service.delete(db, player_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player not found")
