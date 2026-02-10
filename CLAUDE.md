# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ScootShare is a peer-to-peer electric scooter rental platform using Server-Driven UI (SDUI) with an expanded A2UI protocol. The backend (FastAPI + Claude) generates UI component trees as JSON, and a Lit-based frontend renders them. The LLM designs the UI on-the-fly based on user intent.

## Commands

```bash
# Install dependencies
uv add fastapi uvicorn sqlmodel python-multipart anthropic
uv add --dev pytest httpx

# Run tests (always use uv run)
uv run pytest

# Run single test file
uv run pytest tests/test_api.py

# Run single test
uv run pytest tests/test_api.py::test_book_scooter

# Run server
uv run uvicorn app.main:app --reload
```

## Architecture

### A2UI Protocol (LLM-Generated UI)
The Claude LLM generates UI component trees based on user messages and context:

```
User: "Find a scooter nearby"
     ↓
Backend: Calls Claude with scooter data context
     ↓
Claude: Returns A2UI JSON
{
  "type": "Screen",
  "children": [
    {
      "type": "Message",
      "role": "assistant",
      "content": "Found 3 scooters!",
      "children": [
        { "type": "Carousel", "children": [Card, Card, Card] },
        { "type": "QuickReplies", "options": [...] }
      ]
    }
  ]
}
     ↓
Frontend: Lit components render the JSON
```

### Supported Components
- **Layout**: Screen, Container, Message
- **Content**: Text, Image, Card, Carousel, Map
- **Interaction**: QuickReplies, Button, Chips, Stepper, TimePicker, Input
- **Feedback**: Toast, Confirmation

### Project Structure
```
app/
  main.py         # FastAPI app, endpoints
  models.py       # SQLModel: Scooter, Booking
  database.py     # Engine, session management
  llm.py          # Claude integration, system prompt
  components.py   # Pydantic models for A2UI components
static/
  index.html      # Lit-based A2UI renderer
tests/
  test_api.py     # API endpoint tests
  test_llm.py     # LLM response tests
  test_models.py  # Database model tests
```

### API Endpoints
- `POST /api/chat` - Send message, get A2UI response from LLM
- `GET /api/scooters` - List available scooters
- `GET /api/scooter/{id}` - Get scooter details
- `POST /api/book/{id}` - Book a scooter (returns A2UI confirmation)

## Development Methodology

**Strict TDD is required.** For every feature:
1. Write a failing test in `tests/`
2. Run `uv run pytest` - it must fail
3. Implement minimum code in `app/` to pass
4. Refactor if needed

## Testing Notes

- Tests use `DATABASE_URL=sqlite:///./test.db` environment variable
- The `setup_database` fixture creates/drops tables for each test
- LLM calls are mocked in tests using `unittest.mock.patch`
