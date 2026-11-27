"""SQLModel tables plus the Pydantic schemas used for validation/serialization.

Two related models:
  Generation (C1-C8)  --one-to-many-->  Trim (a sub-trim / edition with stats)
"""

from typing import Optional

from pydantic import model_validator
from sqlmodel import Field, Relationship, SQLModel

FIRST_CORVETTE_YEAR = 1953


# ---------------------------------------------------------------- Generation
class GenerationBase(SQLModel):
    code: str = Field(min_length=2, max_length=4, index=True, unique=True)
    nickname: str = Field(min_length=1, max_length=60)
    year_start: int = Field(ge=FIRST_CORVETTE_YEAR, le=2100)
    year_end: Optional[int] = Field(default=None, ge=FIRST_CORVETTE_YEAR, le=2100)
    description: str = Field(default="", max_length=1000)


class Generation(GenerationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    trims: list["Trim"] = Relationship(
        back_populates="generation",
        cascade_delete=True,
        sa_relationship_kwargs={"order_by": "Trim.model_year, Trim.horsepower"},
    )


class GenerationCreate(GenerationBase):
    @model_validator(mode="after")
    def check_years(self):
        if self.year_end is not None and self.year_end < self.year_start:
            raise ValueError("year_end must be the same as or later than year_start")
        return self


class GenerationUpdate(SQLModel):
    code: Optional[str] = Field(default=None, min_length=2, max_length=4)
    nickname: Optional[str] = Field(default=None, min_length=1, max_length=60)
    year_start: Optional[int] = Field(default=None, ge=FIRST_CORVETTE_YEAR, le=2100)
    year_end: Optional[int] = Field(default=None, ge=FIRST_CORVETTE_YEAR, le=2100)
    description: Optional[str] = Field(default=None, max_length=1000)


# ---------------------------------------------------------------------- Trim
class TrimBase(SQLModel):
    name: str = Field(min_length=1, max_length=80)
    model_year: int = Field(ge=FIRST_CORVETTE_YEAR, le=2100)
    engine: str = Field(min_length=1, max_length=100)
    horsepower: int = Field(gt=0, le=3000)
    torque_lb_ft: int = Field(gt=0, le=3000)
    zero_to_sixty: Optional[float] = Field(default=None, gt=0, lt=30)
    notes: str = Field(default="", max_length=1000)


class Trim(TrimBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", index=True)
    generation: Optional[Generation] = Relationship(back_populates="trims")


class TrimCreate(TrimBase):
    generation_id: int


class TrimUpdate(SQLModel):
    generation_id: Optional[int] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=80)
    model_year: Optional[int] = Field(default=None, ge=FIRST_CORVETTE_YEAR, le=2100)
    engine: Optional[str] = Field(default=None, min_length=1, max_length=100)
    horsepower: Optional[int] = Field(default=None, gt=0, le=3000)
    torque_lb_ft: Optional[int] = Field(default=None, gt=0, le=3000)
    zero_to_sixty: Optional[float] = Field(default=None, gt=0, lt=30)
    notes: Optional[str] = Field(default=None, max_length=1000)


class TrimRead(TrimBase):
    id: int
    generation_id: int


# ------------------------------------------------------------ Read schemas
class GenerationRead(GenerationBase):
    id: int


class GenerationReadWithTrims(GenerationRead):
    trims: list[TrimRead] = []
