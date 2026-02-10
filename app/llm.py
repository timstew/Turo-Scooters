"""LLM integration for generating A2UI components."""

import json
import os
import time
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Support both OpenAI-compatible and Anthropic APIs
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "openai")  # "openai", "anthropic", or "mock"
LLM_BASE_URL = os.environ.get("LLM_BASE_URL")  # e.g., "http://localhost:11434/v1" for Ollama
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")  # or "claude-sonnet-4-20250514" for Anthropic
LLM_API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")

# Mock responses for testing (used when LLM_PROVIDER=mock)
MOCK_RESPONSES = {
    # Default scooter search response
    "find_scooters": {
        "type": "Screen",
        "children": [{
            "type": "Message",
            "role": "assistant",
            "content": "Here are the scooters I found near you!",
            "children": [
                {
                    "type": "Map",
                    "center": {"lat": 37.7749, "lng": -122.4194},
                    "markers": [
                        {"id": "1", "lat": 37.7749, "lng": -122.4194, "label": "G30 Max"},
                        {"id": "2", "lat": 37.7751, "lng": -122.4180, "label": "Pro 2"},
                        {"id": "3", "lat": 37.7745, "lng": -122.4200, "label": "Air T15"}
                    ]
                },
                {
                    "type": "Carousel",
                    "children": [
                        {"type": "Card", "title": "Segway Ninebot G30 Max", "subtitle": "$5/hour", "badge": "Closest"},
                        {"type": "Card", "title": "Xiaomi Pro 2", "subtitle": "$4/hour", "badge": "Cheapest"},
                        {"type": "Card", "title": "Ninebot Air T15", "subtitle": "$6/hour", "badge": "Top Rated"}
                    ]
                },
                {
                    "type": "QuickReplies",
                    "options": [
                        {"label": "Book G30 Max ($5)", "action": {"type": "prompt", "text": "I want to book the G30 Max"}},
                        {"label": "Book Pro 2 ($4)", "action": {"type": "prompt", "text": "I want to book the Pro 2"}},
                        {"label": "Filter by price", "action": {"type": "prompt", "text": "Show me the cheapest scooters"}}
                    ]
                }
            ]
        }]
    },
    # Booking options for a specific scooter
    "book_scooter": {
        "type": "Screen",
        "children": [{
            "type": "Message",
            "role": "assistant",
            "content": "Great choice! How long would you like to rent?",
            "children": [
                {"type": "Card", "title": "Segway Ninebot G30 Max", "subtitle": "$5/hour", "badge": "Selected"},
                {
                    "type": "Container",
                    "direction": "column",
                    "children": [
                        {"type": "Button", "label": "Book for 1 hour - $5.00", "style": "primary", "action": {"type": "api", "url": "/api/book/1", "method": "POST", "body": {"duration_hours": 1}}},
                        {"type": "Button", "label": "Book for 2 hours - $10.00", "style": "secondary", "action": {"type": "api", "url": "/api/book/1", "method": "POST", "body": {"duration_hours": 2}}},
                        {"type": "Button", "label": "Book for 3 hours - $15.00", "style": "secondary", "action": {"type": "api", "url": "/api/book/1", "method": "POST", "body": {"duration_hours": 3}}}
                    ]
                },
                {
                    "type": "QuickReplies",
                    "options": [
                        {"label": "See other scooters", "action": {"type": "prompt", "text": "Show me other scooters"}},
                        {"label": "Cancel", "action": {"type": "prompt", "text": "Never mind"}}
                    ]
                }
            ]
        }]
    },
    # Cheapest scooter response
    "cheapest": {
        "type": "Screen",
        "children": [{
            "type": "Message",
            "role": "assistant",
            "content": "The cheapest option is the Xiaomi Pro 2 at $4/hour!",
            "children": [
                {"type": "Card", "title": "Xiaomi Pro 2", "subtitle": "$4/hour", "badge": "Cheapest"},
                {
                    "type": "QuickReplies",
                    "options": [
                        {"label": "Book Pro 2", "action": {"type": "prompt", "text": "I want to book the Pro 2"}},
                        {"label": "See all scooters", "action": {"type": "prompt", "text": "Show me all scooters"}}
                    ]
                }
            ]
        }]
    },
    # Duration-specific booking
    "book_hours": {
        "type": "Screen",
        "children": [{
            "type": "Message",
            "role": "assistant",
            "content": "I'll set that up for you!",
            "children": [
                {"type": "Button", "label": "Book for 1 hour - $5.00", "style": "primary", "action": {"type": "api", "url": "/api/book/1", "method": "POST", "body": {"duration_hours": 1}}},
                {"type": "Button", "label": "Book for 2 hours - $10.00", "style": "secondary", "action": {"type": "api", "url": "/api/book/1", "method": "POST", "body": {"duration_hours": 2}}}
            ]
        }]
    },
    # View booking details
    "view_booking": {
        "type": "Screen",
        "children": [{
            "type": "Message",
            "role": "assistant",
            "content": "Here are your booking details:",
            "children": [
                {"type": "Card", "title": "Your Booking", "subtitle": "Segway Ninebot G30 Max", "badge": "Active"},
                {"type": "Text", "content": "Duration: 1 hour", "style": "body"},
                {"type": "Text", "content": "Total: $5.00", "style": "price"}
            ]
        }]
    },
    # Default fallback
    "default": {
        "type": "Screen",
        "children": [{
            "type": "Message",
            "role": "assistant",
            "content": "I can help you find and book a scooter! What would you like to do?",
            "children": [{
                "type": "QuickReplies",
                "options": [
                    {"label": "Find scooters nearby", "action": {"type": "prompt", "text": "Find scooters nearby"}},
                    {"label": "View my bookings", "action": {"type": "prompt", "text": "Show my bookings"}}
                ]
            }]
        }]
    }
}


def _get_mock_response(user_message: str, context: dict) -> dict:
    """Return a mock response based on keywords in the user message."""
    msg_lower = user_message.lower()

    # Check for booking first (higher priority than search)
    if any(word in msg_lower for word in ["book", "rent", "reserve"]):
        if "hour" in msg_lower:
            return MOCK_RESPONSES["book_hours"]
        return MOCK_RESPONSES["book_scooter"]

    # Check for viewing bookings
    if "view" in msg_lower and "booking" in msg_lower:
        return MOCK_RESPONSES["view_booking"]

    # Check for search/find scooters
    if any(word in msg_lower for word in ["find", "show", "scooter", "near", "available", "map"]):
        if "cheap" in msg_lower or "price" in msg_lower:
            return MOCK_RESPONSES["cheapest"]
        return MOCK_RESPONSES["find_scooters"]

    # Default response
    return MOCK_RESPONSES["default"]


# Initialize client based on provider (skip if using mock)
client = None
if LLM_PROVIDER == "anthropic":
    from anthropic import Anthropic
    client = Anthropic(
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL
    ) if LLM_BASE_URL else Anthropic(api_key=LLM_API_KEY)
elif LLM_PROVIDER != "mock":
    from openai import OpenAI
    client = OpenAI(
        api_key=LLM_API_KEY or "not-needed",  # Some local servers don't need a key
        base_url=LLM_BASE_URL
    ) if LLM_BASE_URL else OpenAI(api_key=LLM_API_KEY)

SYSTEM_PROMPT = """You are ScootShare's UI designer. You generate UI components as JSON for a scooter rental app.

IMPORTANT: Respond ONLY with valid JSON. No markdown, no explanation, just the JSON object.

Available components:

LAYOUT:
- Screen: Top-level container. {"type": "Screen", "children": [...], "background": "default|highlight|dark"}
- Container: Flex container. {"type": "Container", "direction": "row|column", "gap": "sm|md|lg", "children": [...]}
- Message: Chat bubble. {"type": "Message", "role": "assistant|user", "content": "text", "children": [...]}

CONTENT:
- Text: {"type": "Text", "content": "...", "style": "title|body|caption|price"}
- Image: {"type": "Image", "src": "url", "alt": "...", "size": "sm|md|lg|full"}
- Card: {"type": "Card", "title": "...", "subtitle": "...", "image": "url", "badge": "...", "action": {...}}
- Carousel: {"type": "Carousel", "children": [Card, Card, ...]}
- Map: {"type": "Map", "center": {"lat": N, "lng": N}, "markers": [{"id": "...", "lat": N, "lng": N, "label": "..."}]}

INTERACTION (minimize user typing!):
- QuickReplies: {"type": "QuickReplies", "options": [{"label": "...", "action": {...}}]}
- Button: {"type": "Button", "label": "...", "style": "primary|secondary|danger", "action": {...}}
- Chips: {"type": "Chips", "label": "...", "multiSelect": bool, "options": [{"label": "...", "value": "..."}]}
- Stepper: {"type": "Stepper", "label": "...", "min": N, "max": N, "default": N, "unit": "..."}
- TimePicker: {"type": "TimePicker", "label": "...", "default": "now", "options": ["now", "+30min", ...]}
- Input: {"type": "Input", "label": "...", "placeholder": "...", "inputType": "text|location|phone"}

FEEDBACK:
- Toast: {"type": "Toast", "message": "...", "style": "success|error|info", "duration": 3000}
- Confirmation: {"type": "Confirmation", "title": "...", "body": "...", "confirm": Button, "cancel": Button}

ACTIONS (used in buttons, cards, quick replies):
- {"type": "api", "url": "/api/...", "method": "POST", "body": {...}}
- {"type": "navigate", "screen": "...", "id": "..."}
- {"type": "prompt", "text": "..."} - sends text to the AI
- {"type": "set", "field": "...", "value": "..."}
- {"type": "filter", "filters": {...}}
- {"type": "dismiss"}

BOOKING - CRITICAL:
When showing booking options for a scooter, create DIRECT booking buttons with API actions.
Each button should have a different duration and calculated price.

Required format for booking buttons (use "api" action type, NOT "prompt"):
- "Book for 1 hour - $X" with action: {"type": "api", "url": "/api/book/{id}", "method": "POST", "body": {"duration_hours": 1}}
- "Book for 2 hours - $X" with action: {"type": "api", "url": "/api/book/{id}", "method": "POST", "body": {"duration_hours": 2}}
- "Book for 3 hours - $X" with action: {"type": "api", "url": "/api/book/{id}", "method": "POST", "body": {"duration_hours": 3}}

EXAMPLE - For scooter ID 2 at $4/hour:
{"type": "Button", "label": "Book for 1 hour - $4.00", "style": "primary", "action": {"type": "api", "url": "/api/book/2", "method": "POST", "body": {"duration_hours": 1}}}
{"type": "Button", "label": "Book for 2 hours - $8.00", "style": "secondary", "action": {"type": "api", "url": "/api/book/2", "method": "POST", "body": {"duration_hours": 2}}}
{"type": "Button", "label": "Book for 3 hours - $12.00", "style": "secondary", "action": {"type": "api", "url": "/api/book/2", "method": "POST", "body": {"duration_hours": 3}}}

CRITICAL: The "duration_hours" in the body MUST match the hours shown in the button label!
- "Book for 2 hours" MUST have body: {"duration_hours": 2}
- "Book for 3 hours" MUST have body: {"duration_hours": 3}

DESIGN PRINCIPLES:
1. Minimize typing - use QuickReplies, Chips, Buttons instead of Input
2. Be helpful and friendly in Message content
3. Show relevant scooters as Cards in a Carousel
4. Always provide QuickReplies for next actions
5. Use badges like "Closest", "Cheapest", "Top Rated" to help users decide

ALWAYS wrap your response in a Screen with at least one Message from the assistant."""


def generate_ui(user_message: str, context: dict) -> dict:
    """Generate A2UI components based on user message and context.

    Args:
        user_message: The user's text input
        context: Dict containing relevant data like available scooters, user state

    Returns:
        A2UI component tree as a dict
    """
    # Use mock responses if LLM_PROVIDER is "mock"
    if LLM_PROVIDER == "mock":
        return _get_mock_response(user_message, context)

    # Build context string for the LLM
    context_parts = []

    if context.get("scooters"):
        scooters_info = json.dumps(context["scooters"], indent=2)
        context_parts.append(f"Available scooters:\n{scooters_info}")

    if context.get("user_location"):
        loc = context["user_location"]
        context_parts.append(f"User location: lat={loc['lat']}, lng={loc['lng']}")

    if context.get("booking"):
        context_parts.append(f"Current booking: {json.dumps(context['booking'])}")

    context_str = "\n\n".join(context_parts) if context_parts else "No additional context."

    full_message = f"""Context:
{context_str}

User message: {user_message}

Generate the appropriate A2UI JSON response."""

    # Call the appropriate API with retry logic for rate limits
    max_retries = 3
    retry_delay = 2  # seconds

    for attempt in range(max_retries):
        try:
            if LLM_PROVIDER == "anthropic":
                response = client.messages.create(
                    model=LLM_MODEL or "claude-sonnet-4-20250514",
                    max_tokens=2048,
                    system=SYSTEM_PROMPT,
                    messages=[
                        {"role": "user", "content": full_message}
                    ]
                )
                response_text = response.content[0].text
            else:
                # OpenAI-compatible API
                response = client.chat.completions.create(
                    model=LLM_MODEL,
                    max_tokens=2048,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": full_message}
                    ]
                )
                response_text = response.choices[0].message.content
            break  # Success, exit retry loop
        except Exception as e:
            if "rate limit" in str(e).lower() or "429" in str(e):
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (attempt + 1))  # Exponential backoff
                    continue
            raise  # Re-raise if not rate limit or max retries exceeded

    # Handle potential markdown code blocks
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        # Remove first and last lines (```json and ```)
        response_text = "\n".join(lines[1:-1])

    # Also handle if it ends with ``` but doesn't start with it
    if response_text.strip().endswith("```"):
        response_text = response_text.strip()[:-3]

    return json.loads(response_text)
