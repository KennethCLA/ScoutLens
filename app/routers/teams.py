from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated
from app.database import get_db
from app.schemas.team import TeamCreate, TeamUpdate, TeamResponse
from app.services import team_service

router = APIRouter(prefix="/teams", tags=["teams"])

DbDep = Annotated[Session, Depends(get_db)]


@router.get("/", response_model=list[TeamResponse])
def list_teams(db: DbDep):
    return team_service.get_all(db)


@router.get("/{team_id}", response_model=TeamResponse)
def get_team(team_id: int, db: DbDep):
    team = team_service.get_by_id(db, team_id)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team


@router.post("/", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
def create_team(data: TeamCreate, db: DbDep):
    return team_service.create(db, data)


@router.patch("/{team_id}", response_model=TeamResponse)
def update_team(team_id: int, data: TeamUpdate, db: DbDep):
    team = team_service.update(db, team_id, data)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(team_id: int, db: DbDep):
    if not team_service.delete(db, team_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
