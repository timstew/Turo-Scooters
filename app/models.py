from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Scooter(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    price_per_hour: float
    image: Optional[str] = None
    lat: float
    lng: float
    is_available: bool = True
    rating: Optional[float] = None


class Booking(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    scooter_id: int = Field(foreign_key="scooter.id")
    start_time: datetime = Field(default_factory=datetime.utcnow)
    duration_hours: int
    status: str = "pending"  # pending, confirmed, completed, cancelled
