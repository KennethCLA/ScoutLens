from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated
from app.database import get_db
from app.schemas.player_match_stat import (
    PlayerMatchStatCreate,
    PlayerMatchStatUpdate,
    PlayerMatchStatResponse,
    PlayerMetrics,
)
from app.services import stat_service, metrics_service

router = APIRouter(tags=["stats"])

DbDep = Annotated[Session, Depends(get_db)]


@router.get("/stats", response_model=list[PlayerMatchStatResponse])
def list_stats(db: DbDep):
    return stat_service.get_all(db)


@router.get("/stats/{stat_id}", response_model=PlayerMatchStatResponse)
def get_stat(stat_id: int, db: DbDep):
    stat = stat_service.get_by_id(db, stat_id)
    if not stat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stat not found")
    return stat


@router.post("/stats", response_model=PlayerMatchStatResponse, status_code=status.HTTP_201_CREATED)
def create_stat(data: PlayerMatchStatCreate, db: DbDep):
    return stat_service.create(db, data)


@router.patch("/stats/{stat_id}", response_model=PlayerMatchStatResponse)
def update_stat(stat_id: int, data: PlayerMatchStatUpdate, db: DbDep):
    stat = stat_service.update(db, stat_id, data)
    if not stat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stat not found")
    return stat


@router.delete("/stats/{stat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stat(stat_id: int, db: DbDep):
    if not stat_service.delete(db, stat_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stat not found")


@router.get("/players/{player_id}/metrics", response_model=PlayerMetrics, tags=["players"])
def get_player_metrics(player_id: int, db: DbDep):
    g90 = metrics_service.goals_per_90(player_id, db)
    a90 = metrics_service.assists_per_90(player_id, db)
    avg_r = metrics_service.average_rating(player_id, db)
    perf = metrics_service.performance_index(player_id, db)
    return PlayerMetrics(
        player_id=player_id,
        goals_per_90=g90,
        assists_per_90=a90,
        avg_rating=avg_r,
        performance_index=perf,
    )
