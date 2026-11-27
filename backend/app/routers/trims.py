from typing import Optional

from fastapi import APIRouter, HTTPException, Response, status
from sqlmodel import select

from app.database import SessionDep
from app.models import Generation, Trim, TrimCreate, TrimRead, TrimUpdate

router = APIRouter(prefix="/trims", tags=["Trims"])


def _get_or_404(session, trim_id: int) -> Trim:
    trim = session.get(Trim, trim_id)
    if trim is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trim not found")
    return trim


def _require_generation(session, generation_id: int) -> None:
    if session.get(Generation, generation_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Generation not found")


@router.post("", response_model=TrimRead, status_code=status.HTTP_201_CREATED)
def create_trim(data: TrimCreate, session: SessionDep):
    _require_generation(session, data.generation_id)
    trim = Trim.model_validate(data)
    session.add(trim)
    session.commit()
    session.refresh(trim)
    return trim


@router.get("", response_model=list[TrimRead])
def read_trims(session: SessionDep, generation_id: Optional[int] = None):
    query = select(Trim).order_by(Trim.model_year, Trim.horsepower)
    if generation_id is not None:
        query = query.where(Trim.generation_id == generation_id)
    return session.exec(query).all()


@router.get("/{trim_id}", response_model=TrimRead)
def read_trim(trim_id: int, session: SessionDep):
    return _get_or_404(session, trim_id)


@router.put("/{trim_id}", response_model=TrimRead)
def update_trim(trim_id: int, data: TrimUpdate, session: SessionDep):
    trim = _get_or_404(session, trim_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("generation_id") is not None:
        _require_generation(session, changes["generation_id"])
    trim.sqlmodel_update(changes)
    session.add(trim)
    session.commit()
    session.refresh(trim)
    return trim


@router.delete("/{trim_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trim(trim_id: int, session: SessionDep):
    session.delete(_get_or_404(session, trim_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
