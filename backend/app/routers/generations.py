from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.database import SessionDep
from app.models import (
    Generation,
    GenerationCreate,
    GenerationRead,
    GenerationReadWithTrims,
    GenerationUpdate,
)

router = APIRouter(prefix="/generations", tags=["Generations"])


def _get_or_404(session, generation_id: int) -> Generation:
    generation = session.get(Generation, generation_id)
    if generation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Generation not found")
    return generation


def _commit_unique(session, code: str) -> None:
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"A generation with code '{code}' already exists"
        ) from exc


@router.post("", response_model=GenerationRead, status_code=status.HTTP_201_CREATED)
def create_generation(data: GenerationCreate, session: SessionDep):
    generation = Generation.model_validate(data)
    session.add(generation)
    _commit_unique(session, data.code)
    session.refresh(generation)
    return generation


@router.get("", response_model=list[GenerationRead])
def read_generations(session: SessionDep):
    return session.exec(select(Generation).order_by(Generation.year_start)).all()


@router.get("/{generation_id}", response_model=GenerationReadWithTrims)
def read_generation(generation_id: int, session: SessionDep):
    return _get_or_404(session, generation_id)


@router.put("/{generation_id}", response_model=GenerationRead)
def update_generation(generation_id: int, data: GenerationUpdate, session: SessionDep):
    generation = _get_or_404(session, generation_id)
    changes = data.model_dump(exclude_unset=True)

    start = changes.get("year_start", generation.year_start)
    end = changes.get("year_end", generation.year_end)
    if end is not None and end < start:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "year_end must be the same as or later than year_start",
        )

    generation.sqlmodel_update(changes)
    session.add(generation)
    _commit_unique(session, changes.get("code", generation.code))
    session.refresh(generation)
    return generation


@router.delete("/{generation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_generation(generation_id: int, session: SessionDep):
    generation = _get_or_404(session, generation_id)
    session.delete(generation)  # trims are removed too (cascade)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
