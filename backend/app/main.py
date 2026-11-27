from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import Session

from app.database import create_db_and_tables, engine
from app.routers import generations, trims
from app.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with Session(engine) as session:
        seed_database(session)
    yield


app = FastAPI(
    title="Corvette API",
    description="CRRUD API for Corvette generations and their trims/editions.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(generations.router)
app.include_router(trims.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Corvette API is running. See /docs for the interactive docs."}
