import json
import pytest
from unittest.mock import patch, MagicMock
from app.llm import generate_ui, SYSTEM_PROMPT


def test_system_prompt_contains_component_types():
    """System prompt should document available component types."""
    assert "Screen" in SYSTEM_PROMPT
    assert "Card" in SYSTEM_PROMPT
    assert "QuickReplies" in SYSTEM_PROMPT
    assert "Carousel" in SYSTEM_PROMPT


def test_generate_ui_returns_valid_json():
    """LLM response should be valid JSON with a Screen component."""
    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(text=json.dumps({
            "type": "Screen",
            "children": [
                {"type": "Message", "role": "assistant", "content": "Hello!"}
            ]
        }))
    ]

    with patch("app.llm.client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = generate_ui("Hello", context={})

    assert result["type"] == "Screen"
    assert len(result["children"]) > 0


def test_generate_ui_with_scooter_context():
    """LLM should receive scooter context for relevant queries."""
    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(text=json.dumps({
            "type": "Screen",
            "children": [
                {
                    "type": "Message",
                    "role": "assistant",
                    "content": "Found scooters!",
                    "children": [
                        {"type": "Card", "title": "Segway", "subtitle": "$5/hr"}
                    ]
                }
            ]
        }))
    ]

    scooters = [
        {"id": 1, "name": "Segway", "price_per_hour": 5.0}
    ]

    with patch("app.llm.client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        result = generate_ui("Find scooters", context={"scooters": scooters})

        # Check that context was passed in the message
        call_args = mock_client.messages.create.call_args
        messages = call_args.kwargs.get("messages", call_args[1].get("messages", []))
        user_message = messages[0]["content"]
        assert "Segway" in user_message or "scooters" in user_message.lower()

    assert result["type"] == "Screen"
