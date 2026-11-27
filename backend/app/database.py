"""Database engine and session dependency (SQLite by default)."""

import os
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.getenv("CORVETTE_DB_URL", "sqlite:///corvette.db")

# check_same_thread=False lets FastAPI's worker threads share the SQLite connection.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
