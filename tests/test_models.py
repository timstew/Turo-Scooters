from sqlmodel import Session
from app.models import Scooter, Booking


def test_create_scooter(session: Session):
    scooter = Scooter(
        name="Segway Ninebot G30",
        price_per_hour=5.0,
        image="/scooters/segway.jpg",
        lat=37.7749,
        lng=-122.4194,
        is_available=True,
        rating=4.8,
    )
    session.add(scooter)
    session.commit()
    session.refresh(scooter)

    assert scooter.id is not None
    assert scooter.name == "Segway Ninebot G30"
    assert scooter.is_available is True


def test_create_booking(session: Session):
    scooter = Scooter(
        name="Xiaomi Pro 2",
        price_per_hour=4.0,
        lat=37.775,
        lng=-122.418,
    )
    session.add(scooter)
    session.commit()
    session.refresh(scooter)

    booking = Booking(
        scooter_id=scooter.id,
        duration_hours=2,
        status="confirmed",
    )
    session.add(booking)
    session.commit()
    session.refresh(booking)

    assert booking.id is not None
    assert booking.scooter_id == scooter.id
    assert booking.status == "confirmed"


def test_scooter_availability_toggle(session: Session):
    scooter = Scooter(
        name="Test Scooter",
        price_per_hour=5.0,
        lat=0,
        lng=0,
        is_available=True,
    )
    session.add(scooter)
    session.commit()

    scooter.is_available = False
    session.commit()
    session.refresh(scooter)

    assert scooter.is_available is False
