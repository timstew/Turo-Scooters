"""A2UI Component Schema - Pydantic models for all UI components."""

from typing import Literal, Optional, Union
from pydantic import BaseModel


# --- Action Types ---


class ApiAction(BaseModel):
    type: Literal["api"] = "api"
    url: str
    method: str = "POST"
    body: Optional[dict] = None


class NavigateAction(BaseModel):
    type: Literal["navigate"] = "navigate"
    screen: str
    id: Optional[str] = None


class PromptAction(BaseModel):
    type: Literal["prompt"] = "prompt"
    text: str


class SetAction(BaseModel):
    type: Literal["set"] = "set"
    field: str
    value: Optional[str] = None


class FilterAction(BaseModel):
    type: Literal["filter"] = "filter"
    filters: Optional[dict] = None


class DismissAction(BaseModel):
    type: Literal["dismiss"] = "dismiss"


Action = Union[ApiAction, NavigateAction, PromptAction, SetAction, FilterAction, DismissAction]


# --- Content Components ---


class Text(BaseModel):
    type: Literal["Text"] = "Text"
    content: str
    style: Literal["title", "body", "caption", "price"] = "body"


class Image(BaseModel):
    type: Literal["Image"] = "Image"
    src: str
    alt: Optional[str] = None
    size: Literal["sm", "md", "lg", "full"] = "md"


class Card(BaseModel):
    type: Literal["Card"] = "Card"
    title: str
    subtitle: Optional[str] = None
    image: Optional[str] = None
    badge: Optional[str] = None
    action: Optional[Action] = None


class MapMarker(BaseModel):
    id: str
    lat: float
    lng: float
    label: Optional[str] = None


class Map(BaseModel):
    type: Literal["Map"] = "Map"
    center: dict  # {"lat": float, "lng": float}
    markers: list[MapMarker] = []
    onMarkerTap: Optional[Action] = None


# --- Interaction Components ---


class QuickReplyOption(BaseModel):
    label: str
    action: Action


class QuickReplies(BaseModel):
    type: Literal["QuickReplies"] = "QuickReplies"
    options: list[QuickReplyOption]


class Button(BaseModel):
    type: Literal["Button"] = "Button"
    label: str
    style: Literal["primary", "secondary", "danger"] = "primary"
    action: Action


class ChipOption(BaseModel):
    label: str
    value: str


class Chips(BaseModel):
    type: Literal["Chips"] = "Chips"
    label: Optional[str] = None
    multiSelect: bool = False
    options: list[ChipOption]
    action: Optional[Action] = None


class Stepper(BaseModel):
    type: Literal["Stepper"] = "Stepper"
    label: str
    min: int = 1
    max: int = 10
    default: int = 1
    unit: Optional[str] = None
    action: Optional[Action] = None


class TimePicker(BaseModel):
    type: Literal["TimePicker"] = "TimePicker"
    label: str
    default: str = "now"
    options: list[str] = ["now", "+30min", "+1hr", "custom"]


class Input(BaseModel):
    type: Literal["Input"] = "Input"
    label: str
    placeholder: Optional[str] = None
    inputType: Literal["text", "location", "phone"] = "text"
    action: Optional[Action] = None


# --- Feedback Components ---


class Toast(BaseModel):
    type: Literal["Toast"] = "Toast"
    message: str
    style: Literal["success", "error", "info"] = "info"
    duration: int = 3000


class Confirmation(BaseModel):
    type: Literal["Confirmation"] = "Confirmation"
    title: str
    body: Optional[str] = None
    confirm: Button
    cancel: Optional[Button] = None


# --- Layout Components ---


Component = Union[
    Text, Image, Card, Map, QuickReplies, Button, Chips,
    Stepper, TimePicker, Input, Toast, Confirmation,
    "Carousel", "Container", "Message", "Screen"
]


class Carousel(BaseModel):
    type: Literal["Carousel"] = "Carousel"
    children: list[Card] = []


class Container(BaseModel):
    type: Literal["Container"] = "Container"
    direction: Literal["row", "column"] = "column"
    gap: Literal["sm", "md", "lg"] = "md"
    children: list[Component] = []


class Message(BaseModel):
    type: Literal["Message"] = "Message"
    role: Literal["assistant", "user", "system"] = "assistant"
    content: Optional[str] = None
    children: list[Component] = []


class Typing(BaseModel):
    type: Literal["Typing"] = "Typing"
    duration: int = 1500


class Screen(BaseModel):
    type: Literal["Screen"] = "Screen"
    children: list[Component] = []
    background: Literal["default", "highlight", "dark"] = "default"


# Update forward references
Container.model_rebuild()
Message.model_rebuild()
Screen.model_rebuild()
