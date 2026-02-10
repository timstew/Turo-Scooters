"""Pytest configuration for E2E tests."""

import pytest
import subprocess
import time
import socket
import sqlite3
import os


def reset_scooter_availability():
    """Reset all scooters to available state."""
    db_path = os.path.join(os.path.dirname(__file__), "..", "scootshare.db")
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        conn.execute("UPDATE scooter SET is_available = 1")
        conn.commit()
        conn.close()


def is_port_in_use(port: int) -> bool:
    """Check if a port is already in use."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0


@pytest.fixture(scope="session")
def server():
    """Start the FastAPI server for E2E tests.

    This fixture starts the server once per test session.
    If the server is already running on port 8000, it will use that instead.
    """
    if is_port_in_use(8000):
        # Server already running, use it
        yield "http://localhost:8000"
        return

    # Start the server
    process = subprocess.Popen(
        ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # Wait for server to start
    max_wait = 10
    while not is_port_in_use(8000) and max_wait > 0:
        time.sleep(0.5)
        max_wait -= 0.5

    if not is_port_in_use(8000):
        process.terminate()
        pytest.fail("Server failed to start")

    yield "http://localhost:8000"

    # Cleanup
    process.terminate()
    process.wait()


@pytest.fixture(scope="function")
def page_with_server(server, page):
    """Provide a page with the server running."""
    page.goto(server)
    return page


@pytest.fixture(scope="function")
def reset_scooters():
    """Reset scooter availability before a test."""
    reset_scooter_availability()
    yield
    # Also reset after test to clean up
    reset_scooter_availability()
