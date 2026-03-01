from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from app.database import get_db
from app.schemas.match import MatchCreate, MatchUpdate, MatchResponse
from app.services import match_service

router = APIRouter(prefix="/matches", tags=["matches"])

DbDep = Annotated[Session, Depends(get_db)]


@router.get("/", response_model=list[MatchResponse])
def list_matches(db: DbDep, team_id: Optional[int] = Query(default=None)):
    if team_id is not None:
        return match_service.get_by_team(db, team_id)
    return match_service.get_all(db)


@router.get("/{match_id}", response_model=MatchResponse)
def get_match(match_id: int, db: DbDep):
    match = match_service.get_by_id(db, match_id)
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found")
    return match


@router.post("/", response_model=MatchResponse, status_code=status.HTTP_201_CREATED)
def create_match(data: MatchCreate, db: DbDep):
    return match_service.create(db, data)


@router.patch("/{match_id}", response_model=MatchResponse)
def update_match(match_id: int, data: MatchUpdate, db: DbDep):
    match = match_service.update(db, match_id, data)
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found")
    return match


@router.delete("/{match_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_match(match_id: int, db: DbDep):
    if not match_service.delete(db, match_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found")
