import pytest
import sqlite3
import os
from sqlmodel import SQLModel, Session, create_engine


@pytest.fixture(name="engine")
def engine_fixture():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="session")
def session_fixture(engine):
    """Create a new database session for each test."""
    with Session(engine) as session:
        yield session


def _reset_scooter_availability():
    """Reset all scooters to available state."""
    db_path = os.path.join(os.path.dirname(__file__), "..", "scootshare.db")
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        conn.execute("UPDATE scooter SET is_available = 1")
        conn.commit()
        conn.close()


@pytest.fixture(scope="function")
def reset_scooters():
    """Reset scooter availability before a test."""
    _reset_scooter_availability()
    yield
    # Also reset after test to clean up
    _reset_scooter_availability()


def wait_for_thinking_complete(page, buffer_ms=2000):
    """Wait for the thinking indicator to appear, disappear, then add buffer time.

    Args:
        page: Playwright page object
        buffer_ms: Additional milliseconds to wait after thinking completes (default 2000)
    """
    # Wait for thinking indicator to appear (max 5s)
    try:
        page.wait_for_selector('[data-testid="thinking-indicator"]', timeout=5000)
    except Exception:
        # If it doesn't appear, maybe response was instant
        pass

    # Wait for thinking indicator to disappear (max 30s for LLM response)
    page.wait_for_selector('[data-testid="thinking-indicator"]', state='hidden', timeout=30000)

    # Add buffer time for UI to settle
    page.wait_for_timeout(buffer_ms)
