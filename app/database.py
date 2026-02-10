"""Database configuration and session management."""

import os
from sqlmodel import Session, SQLModel, create_engine, select
from app.models import Scooter

# Database setup - can be overridden for testing
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./scootshare.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)


def get_engine():
    """Get the database engine. Can be overridden for testing."""
    return engine


def create_db_and_tables(eng=None):
    """Create database tables."""
    eng = eng or get_engine()
    SQLModel.metadata.create_all(eng)


def get_session():
    """Dependency that yields a database session."""
    with Session(engine) as session:
        yield session


def seed_data(session: Session):
    """Seed initial scooters if database is empty."""
    existing = session.exec(select(Scooter)).first()
    if not existing:
        seed_scooters = [
            Scooter(
                name="Segway Ninebot G30 Max",
                price_per_hour=5.0,
                image="/static/scooters/segway.jpg",
                lat=37.7749,
                lng=-122.4194,
                rating=4.8,
            ),
            Scooter(
                name="Xiaomi Pro 2",
                price_per_hour=4.0,
                image="/static/scooters/xiaomi.jpg",
                lat=37.7751,
                lng=-122.4180,
                rating=4.5,
            ),
            Scooter(
                name="Ninebot Air T15",
                price_per_hour=6.0,
                image="/static/scooters/ninebot.jpg",
                lat=37.7745,
                lng=-122.4200,
                rating=4.9,
            ),
        ]
        for scooter in seed_scooters:
            session.add(scooter)
        session.commit()
