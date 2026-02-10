"""ScootShare API - FastAPI backend with A2UI responses."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlmodel import Session, select

from app.models import Scooter, Booking
from app.llm import generate_ui
from app.database import get_session, create_db_and_tables, seed_data, get_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with Session(get_engine()) as session:
        seed_data(session)
    yield


# --- Request/Response Models ---

class ChatRequest(BaseModel):
    """Request body for chat endpoint."""
    message: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"message": "Find scooters near me"},
                {"message": "I want to book scooter ID 1 for 2 hours"},
            ]
        }
    }


class BookingRequest(BaseModel):
    """Request body for booking endpoint."""
    duration_hours: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"duration_hours": 1},
                {"duration_hours": 2},
            ]
        }
    }


class ScooterResponse(BaseModel):
    """Scooter information."""
    id: int
    name: str
    price_per_hour: float
    image: str | None = None
    lat: float
    lng: float
    rating: float | None = None
    is_available: bool | None = None


class A2UIComponent(BaseModel):
    """A2UI component tree (Server-Driven UI)."""
    type: str
    children: list | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "type": "Screen",
                    "children": [
                        {
                            "type": "Message",
                            "role": "assistant",
                            "content": "Here are scooters near you!"
                        }
                    ]
                }
            ]
        }
    }


def create_app(use_lifespan: bool = True) -> FastAPI:
    """Create the FastAPI application."""
    application = FastAPI(
        title="ScootShare API",
        description="""
## ScootShare - Peer-to-Peer Scooter Rental API

This API powers a chat-first scooter rental experience where an LLM generates
UI components on the fly using the A2UI (AI-to-UI) protocol.

### Features
- **Chat-based interaction**: Natural language interface for finding and booking scooters
- **Server-Driven UI**: Backend generates UI components as JSON
- **Real-time availability**: Scooter status updates on booking

### A2UI Protocol
Responses from `/api/chat` and `/api/book` return A2UI component trees that the
frontend renders dynamically. Component types include:
- `Screen`, `Message`, `Card`, `Carousel`, `Map`
- `QuickReplies`, `Button`, `Toast`, `Confirmation`
        """,
        version="0.1.0",
        contact={
            "name": "ScootShare Support",
        },
        license_info={
            "name": "MIT",
        },
        lifespan=lifespan if use_lifespan else None
    )

    @application.get(
        "/api/scooters",
        response_model=list[ScooterResponse],
        tags=["Scooters"],
        summary="List available scooters",
        description="Returns all scooters that are currently available for rent."
    )
    def list_scooters(session: Session = Depends(get_session)):
        """List all available scooters."""
        scooters = session.exec(
            select(Scooter).where(Scooter.is_available == True)
        ).all()
        return [
            {
                "id": s.id,
                "name": s.name,
                "price_per_hour": s.price_per_hour,
                "image": s.image,
                "lat": s.lat,
                "lng": s.lng,
                "rating": s.rating,
            }
            for s in scooters
        ]

    @application.get(
        "/api/scooter/{scooter_id}",
        response_model=ScooterResponse,
        tags=["Scooters"],
        summary="Get scooter details",
        description="Returns detailed information about a specific scooter by ID."
    )
    def get_scooter(scooter_id: int, session: Session = Depends(get_session)):
        """Get details for a specific scooter."""
        scooter = session.get(Scooter, scooter_id)
        if not scooter:
            raise HTTPException(status_code=404, detail="Scooter not found")
        return {
            "id": scooter.id,
            "name": scooter.name,
            "price_per_hour": scooter.price_per_hour,
            "image": scooter.image,
            "lat": scooter.lat,
            "lng": scooter.lng,
            "rating": scooter.rating,
            "is_available": scooter.is_available,
        }

    @application.post(
        "/api/book/{scooter_id}",
        response_model=A2UIComponent,
        tags=["Booking"],
        summary="Book a scooter",
        description="Creates a booking for the specified scooter and returns A2UI confirmation screen."
    )
    def book_scooter(
        scooter_id: int,
        request: BookingRequest,
        session: Session = Depends(get_session)
    ):
        """Book a scooter and return success UI."""
        scooter = session.get(Scooter, scooter_id)
        if not scooter:
            raise HTTPException(status_code=404, detail="Scooter not found")

        if not scooter.is_available:
            raise HTTPException(status_code=400, detail="Scooter is not available")

        # Create booking
        booking = Booking(
            scooter_id=scooter_id,
            duration_hours=request.duration_hours,
            status="confirmed",
        )
        session.add(booking)

        # Mark scooter as unavailable
        scooter.is_available = False
        session.commit()

        total_cost = scooter.price_per_hour * request.duration_hours

        # Return A2UI success response
        return {
            "type": "Screen",
            "children": [
                {
                    "type": "Message",
                    "role": "assistant",
                    "content": "You're all set!",
                    "children": [
                        {
                            "type": "Card",
                            "title": scooter.name,
                            "subtitle": f"Booked for {request.duration_hours}hrs - ${total_cost:.2f}",
                            "badge": "Confirmed",
                        },
                        {
                            "type": "Text",
                            "content": "Your scooter is waiting for you. Have a great ride!",
                            "style": "body",
                        },
                        {
                            "type": "QuickReplies",
                            "options": [
                                {"label": "View booking", "action": {"type": "navigate", "screen": "booking", "id": str(booking.id)}},
                                {"label": "Find another", "action": {"type": "prompt", "text": "Find more scooters"}},
                            ]
                        }
                    ]
                }
            ]
        }

    @application.post(
        "/api/chat",
        response_model=A2UIComponent,
        tags=["Chat"],
        summary="Chat with AI assistant",
        description="""
Send a natural language message and receive an A2UI component tree response.

The AI assistant can help users:
- Find available scooters nearby
- View scooter details and prices
- Book scooters for specified durations
- Navigate the app using generated UI components
        """
    )
    def chat(request: ChatRequest, session: Session = Depends(get_session)):
        """Process user message and return A2UI response from LLM."""
        # Get available scooters for context
        scooters = session.exec(
            select(Scooter).where(Scooter.is_available == True)
        ).all()

        context = {
            "scooters": [
                {
                    "id": s.id,
                    "name": s.name,
                    "price_per_hour": s.price_per_hour,
                    "lat": s.lat,
                    "lng": s.lng,
                    "rating": s.rating,
                }
                for s in scooters
            ]
        }

        # Generate UI via LLM
        ui_response = generate_ui(request.message, context)
        return ui_response

    @application.get("/")
    async def root():
        return FileResponse("static/index.html")

    # Mount static files (must be after specific routes)
    if os.path.exists("static"):
        application.mount("/static", StaticFiles(directory="static"), name="static")

    return application


# Create the default app instance
app = create_app()
