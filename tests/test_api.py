import json
import os
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.models import Scooter, Booking


# Set test database before importing app modules
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

# Now import app modules (they will use the test database)
from app.main import create_app
from app.database import engine, get_session


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Reset database for each test."""
    # Create tables
    SQLModel.metadata.create_all(engine)
    yield
    # Drop all tables after test
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="app")
def app_fixture():
    """Create test app without lifespan."""
    return create_app(use_lifespan=False)


@pytest.fixture(name="client")
def client_fixture(app):
    with TestClient(app) as client:
        yield client


def test_get_scooters_empty(client: TestClient):
    """GET /api/scooters returns empty list when no scooters."""
    response = client.get("/api/scooters")
    assert response.status_code == 200
    assert response.json() == []


def test_get_scooters_with_data(client: TestClient):
    """GET /api/scooters returns list of available scooters."""
    with Session(engine) as session:
        scooter = Scooter(
            name="Segway Ninebot",
            price_per_hour=5.0,
            lat=37.7749,
            lng=-122.4194,
            is_available=True,
        )
        session.add(scooter)
        session.commit()

    response = client.get("/api/scooters")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Segway Ninebot"


def test_get_scooter_by_id(client: TestClient):
    """GET /api/scooter/{id} returns scooter details."""
    with Session(engine) as session:
        scooter = Scooter(
            name="Xiaomi Pro",
            price_per_hour=4.0,
            lat=37.775,
            lng=-122.418,
        )
        session.add(scooter)
        session.commit()
        session.refresh(scooter)
        scooter_id = scooter.id

    response = client.get(f"/api/scooter/{scooter_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Xiaomi Pro"


def test_get_scooter_not_found(client: TestClient):
    """GET /api/scooter/{id} returns 404 for missing scooter."""
    response = client.get("/api/scooter/999")
    assert response.status_code == 404


def test_book_scooter(client: TestClient):
    """POST /api/book/{id} books a scooter and returns success UI."""
    with Session(engine) as session:
        scooter = Scooter(
            name="Test Scooter",
            price_per_hour=5.0,
            lat=0,
            lng=0,
            is_available=True,
        )
        session.add(scooter)
        session.commit()
        session.refresh(scooter)
        scooter_id = scooter.id

    response = client.post(
        f"/api/book/{scooter_id}",
        json={"duration_hours": 2}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "Screen"

    # Verify scooter is now unavailable
    with Session(engine) as session:
        scooter = session.get(Scooter, scooter_id)
        assert scooter.is_available is False


def test_book_unavailable_scooter(client: TestClient):
    """POST /api/book/{id} returns error for unavailable scooter."""
    with Session(engine) as session:
        scooter = Scooter(
            name="Booked Scooter",
            price_per_hour=5.0,
            lat=0,
            lng=0,
            is_available=False,
        )
        session.add(scooter)
        session.commit()
        session.refresh(scooter)
        scooter_id = scooter.id

    response = client.post(
        f"/api/book/{scooter_id}",
        json={"duration_hours": 2}
    )

    assert response.status_code == 400


def test_chat_endpoint(client: TestClient):
    """POST /api/chat returns A2UI response from LLM."""
    with Session(engine) as session:
        scooter = Scooter(
            name="Segway",
            price_per_hour=5.0,
            lat=37.7749,
            lng=-122.4194,
        )
        session.add(scooter)
        session.commit()

    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(text=json.dumps({
            "type": "Screen",
            "children": [
                {"type": "Message", "role": "assistant", "content": "Found scooters!"}
            ]
        }))
    ]

    with patch("app.llm.client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        response = client.post(
            "/api/chat",
            json={"message": "Find a scooter"}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "Screen"
