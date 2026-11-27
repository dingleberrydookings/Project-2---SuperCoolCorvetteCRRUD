"""CRRUD tests. Every test checks the status code AND the returned data.

Each test gets a brand-new in-memory SQLite database, so tests never touch
corvette.db and never depend on each other.
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app
from app.models import Generation
from app.seed import seed_database

C5 = {
    "code": "C5",
    "nickname": "LS1 Generation",
    "year_start": 1997,
    "year_end": 2004,
    "description": "Aluminum LS1 era.",
}
C8 = {
    "code": "C8",
    "nickname": "Mid-Engine",
    "year_start": 2020,
    "year_end": None,
    "description": "Engine behind the driver.",
}
Z06 = {
    "name": "Z06 405 hp",
    "model_year": 2002,
    "engine": "346 cu in LS6 V8",
    "horsepower": 405,
    "torque_lb_ft": 400,
    "zero_to_sixty": 3.9,
    "notes": "Hardtop.",
}


@pytest.fixture(name="engine")
def engine_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="client")
def client_fixture(engine):
    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    yield TestClient(app)
    app.dependency_overrides.clear()


def make_generation(client, payload=C5):
    response = client.post("/generations", json=payload)
    assert response.status_code == 201
    return response.json()


def make_trim(client, generation_id, payload=Z06):
    response = client.post("/trims", json={**payload, "generation_id": generation_id})
    assert response.status_code == 201
    return response.json()


# ============================================================ Generations
class TestGenerations:
    def test_create(self, client):
        response = client.post("/generations", json=C5)
        assert response.status_code == 201
        body = response.json()
        assert body["id"] >= 1
        assert {k: body[k] for k in C5} == C5

    def test_read_all(self, client):
        make_generation(client, C8)
        make_generation(client, C5)
        response = client.get("/generations")
        assert response.status_code == 200
        body = response.json()
        assert [g["code"] for g in body] == ["C5", "C8"]  # ordered by year_start
        assert body[1]["year_end"] is None

    def test_read_one(self, client):
        created = make_generation(client)
        trim = make_trim(client, created["id"])
        response = client.get(f"/generations/{created['id']}")
        assert response.status_code == 200
        body = response.json()
        assert body["code"] == "C5"
        assert body["nickname"] == "LS1 Generation"
        assert [t["id"] for t in body["trims"]] == [trim["id"]]
        assert body["trims"][0]["horsepower"] == 405

    def test_read_one_not_found(self, client):
        response = client.get("/generations/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Generation not found"

    def test_update(self, client):
        created = make_generation(client)
        response = client.put(
            f"/generations/{created['id']}", json={"nickname": "The LS1 Years", "year_end": 2005}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["nickname"] == "The LS1 Years"
        assert body["year_end"] == 2005
        assert body["code"] == "C5"  # untouched fields are preserved
        assert body["year_start"] == 1997

        fetched = client.get(f"/generations/{created['id']}").json()
        assert fetched["nickname"] == "The LS1 Years"  # change was persisted

    def test_update_can_clear_year_end(self, client):
        created = make_generation(client)
        response = client.put(f"/generations/{created['id']}", json={"year_end": None})
        assert response.status_code == 200
        assert response.json()["year_end"] is None

    def test_delete(self, client):
        created = make_generation(client)
        response = client.delete(f"/generations/{created['id']}")
        assert response.status_code == 204
        assert response.content == b""
        assert client.get(f"/generations/{created['id']}").status_code == 404
        assert client.get("/generations").json() == []

    def test_delete_cascades_to_trims(self, client):
        created = make_generation(client)
        trim = make_trim(client, created["id"])
        assert client.delete(f"/generations/{created['id']}").status_code == 204
        assert client.get(f"/trims/{trim['id']}").status_code == 404

    def test_duplicate_code_conflict(self, client):
        make_generation(client)
        response = client.post("/generations", json=C5)
        assert response.status_code == 409
        assert "C5" in response.json()["detail"]

    def test_year_end_before_start_rejected(self, client):
        response = client.post("/generations", json={**C5, "year_end": 1990})
        assert response.status_code == 422

    def test_update_year_end_before_start_rejected(self, client):
        created = make_generation(client)
        response = client.put(f"/generations/{created['id']}", json={"year_end": 1990})
        assert response.status_code == 422

    def test_missing_field_rejected(self, client):
        response = client.post("/generations", json={"code": "C9"})
        assert response.status_code == 422


# ================================================================== Trims
class TestTrims:
    def test_create(self, client):
        gen = make_generation(client)
        response = client.post("/trims", json={**Z06, "generation_id": gen["id"]})
        assert response.status_code == 201
        body = response.json()
        assert body["id"] >= 1
        assert body["generation_id"] == gen["id"]
        assert {k: body[k] for k in Z06} == Z06

    def test_read_all_and_filter_by_generation(self, client):
        c5 = make_generation(client, C5)
        c8 = make_generation(client, C8)
        make_trim(client, c5["id"])
        make_trim(client, c8["id"], {**Z06, "name": "Z06", "model_year": 2023, "horsepower": 670})

        everything = client.get("/trims")
        assert everything.status_code == 200
        assert [t["model_year"] for t in everything.json()] == [2002, 2023]

        only_c8 = client.get("/trims", params={"generation_id": c8["id"]})
        assert only_c8.status_code == 200
        body = only_c8.json()
        assert len(body) == 1
        assert body[0]["name"] == "Z06"
        assert body[0]["horsepower"] == 670

    def test_read_one(self, client):
        trim = make_trim(client, make_generation(client)["id"])
        response = client.get(f"/trims/{trim['id']}")
        assert response.status_code == 200
        assert response.json() == trim

    def test_read_one_not_found(self, client):
        response = client.get("/trims/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Trim not found"

    def test_update(self, client):
        trim = make_trim(client, make_generation(client)["id"])
        response = client.put(
            f"/trims/{trim['id']}", json={"horsepower": 410, "zero_to_sixty": 3.8}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["horsepower"] == 410
        assert body["zero_to_sixty"] == 3.8
        assert body["name"] == "Z06 405 hp"  # untouched fields are preserved

        fetched = client.get(f"/trims/{trim['id']}").json()
        assert fetched["horsepower"] == 410  # change was persisted

    def test_delete(self, client):
        trim = make_trim(client, make_generation(client)["id"])
        response = client.delete(f"/trims/{trim['id']}")
        assert response.status_code == 204
        assert client.get(f"/trims/{trim['id']}").status_code == 404
        assert client.get("/trims").json() == []

    def test_create_with_unknown_generation(self, client):
        response = client.post("/trims", json={**Z06, "generation_id": 999})
        assert response.status_code == 404
        assert response.json()["detail"] == "Generation not found"

    def test_negative_horsepower_rejected(self, client):
        gen = make_generation(client)
        response = client.post("/trims", json={**Z06, "horsepower": -5, "generation_id": gen["id"]})
        assert response.status_code == 422

    def test_zero_to_sixty_is_optional(self, client):
        gen = make_generation(client)
        payload = {k: v for k, v in Z06.items() if k != "zero_to_sixty"}
        response = client.post("/trims", json={**payload, "generation_id": gen["id"]})
        assert response.status_code == 201
        assert response.json()["zero_to_sixty"] is None


# ================================================================== Seed
def test_seed_fills_empty_database_once(engine):
    with Session(engine) as session:
        seed_database(session)
        seed_database(session)  # second call must not duplicate anything
        codes = [g.code for g in session.exec(select(Generation).order_by(Generation.year_start))]
    assert codes == ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]
