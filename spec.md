1. Project Overview
Build a peer-to-peer electric scooter rental platform ("Turo for Scooters").

Name: ScootShare

Architecture: Server-Driven UI (SDUI) using a "Light" A2UI protocol.

Methodology: Test-Driven Development (TDD). You must write a failing test before writing any application code.

2. Tech Stack
Package Manager: uv (Strict requirement for all dependency management).

Language: Python 3.11+.

Backend: FastAPI.

Database: SQLite (using SQLModel or raw sqlite3).

Testing: pytest (installed via uv add --dev pytest httpx).

Frontend: A simple HTML/JS client that renders JSON components (A2UI) served by the backend.

3. Core Features (MVP)
Listing Feed: A screen displaying available scooters.

Booking Logic: Ability to book a scooter (change status in DB).

Host Listing: Capability to add a new scooter to the DB.

4. A2UI Protocol (The "Contract")
All API endpoints must return valid UI Component Trees, not raw data.

Schema Pattern:

JSON
{
  "type": "Screen",
  "children": [
    { "type": "Card", "title": "Segway Ninebot", "subtitle": "$5/hr", "action": { "url": "/api/book/1", "method": "POST" } }
  ]
}
Supported Components: Screen, Container, Card, Text, Button.

5. Implementation Workflow (Strict TDD)
Follow this exact loop for every feature:

Write Test: Create a test in tests/ asserting the behavior (e.g., calling /api/home returns a JSON with type: "Screen").

Run Test: Execute uv run pytest. It must fail.

Implement: Write the minimum code in app/ to pass the test.

Refactor: Clean up code if necessary.

6. Detailed Step-by-Step Instructions
Step 1: Initialization

Initialize project with uv init.

Install dependencies: fastapi, uvicorn, sqlmodel, python-multipart.

Install dev dependencies: pytest, httpx.

Create app/ and tests/ directories.

Create a conftest.py to set up an in-memory SQLite DB for testing.

Step 2: Feature - The Home Feed

Test: Create tests/test_feed.py. Assert that GET /api/home returns a 200 status and a JSON body containing a list of scooters in A2UI format.

Code: Implement the Scooter model (SQLite) and the FastAPI endpoint to serve the A2UI JSON.

Step 3: Feature - Booking a Scooter

Test: Create tests/test_booking.py. Create a dummy scooter in the DB. Attempt to call POST /api/book/{id}. Assert the response is a UI update (e.g., a success message component) and the DB shows is_available=False.

Code: Implement the booking logic.

Step 4: The Frontend Renderer (The "Host")

Create static/index.html.

Write a vanilla JS script that acts as the A2UI engine:

It fetches JSON from the backend.

It has a render(component) function that switches on component.type (Card, Button, etc.) and appends HTML to the DOM.

It handles interactions by reading the action field in components.

7. Rules
Do not skip TDD. If I ask for the logs, I expect to see failed tests before passing ones.

Keep the frontend logic "dumb". It should not know what a "scooter" is; it only knows what a "Card" is.

Use uv run for all execution commands.