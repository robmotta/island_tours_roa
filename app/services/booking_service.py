from sqlalchemy import text
from app.extensions import db
from app.models import Tour, Booking


def create_booking(tour_id, booking_date, guest_count, customer_name, email, phone):
    """
    Atomically decrement spots_remaining and create booking.
    Returns (booking, None) on success or (None, error_message) on failure.
    """
    tour = db.session.get(Tour, tour_id)
    if not tour:
        return None, "Tour not found."

    if not tour.is_active:
        return None, "This tour is not currently available."

    if guest_count < 1:
        return None, "Guest count must be at least 1."

    # Atomic UPDATE: only succeeds if enough spots remain
    result = db.session.execute(
        text("""
            UPDATE tour_availability
            SET spots_remaining = spots_remaining - :count
            WHERE tour_id = :tour_id
              AND date = :date
              AND spots_remaining >= :count
        """),
        {'count': guest_count, 'tour_id': tour_id, 'date': str(booking_date)}
    )

    if result.rowcount == 0:
        db.session.rollback()
        return None, "Not enough spots available for this date."

    booking = Booking(
        tour_id=tour_id,
        customer_name=customer_name,
        email=email,
        phone=phone,
        booking_date=booking_date,
        guest_count=guest_count,
        total_price=float(tour.price) * guest_count,
        status='confirmed'
    )
    db.session.add(booking)
    db.session.commit()
    return booking, None
