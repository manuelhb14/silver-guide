from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Creator
from schemas.schemas import CreatorCreate, CreatorResponse

router = APIRouter()

MAX_LIMIT = 1000000


@router.post(
    "/",
    response_model=CreatorResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_creator(
    payload: CreatorCreate,
    db: Annotated[Session, Depends(get_db)],
):
    creator = Creator(**payload.model_dump())
    db.add(creator)
    try:
        db.commit()
        db.refresh(creator)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A creator with this username already exists.",
        )
    return creator


@router.get("/", response_model=list[CreatorResponse])
async def list_creators(
    db: Annotated[Session, Depends(get_db)],
    limit: int = 50,
    offset: int = 0,
):
    if offset < 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="offset must be >= 0",
        )
    limit = min(max(limit, 1), MAX_LIMIT)
    stmt = select(Creator).offset(offset).limit(limit)
    rows = db.scalars(stmt).all()
    return list(rows)
