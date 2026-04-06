from datetime import date
from sqlalchemy import func
from app.extensions import db
from app.models import Tour, TourAvailability


def get_filtered_tours(category=None, sort_by='title', min_price=None, max_price=None, available_only=False):
    """Get active tours with optional filtering and sorting."""
    query = Tour.query.filter_by(is_active=True)

    if category:
        query = query.filter(Tour.category == category)

    if min_price is not None:
        query = query.filter(Tour.price >= min_price)

    if max_price is not None:
        query = query.filter(Tour.price <= max_price)

    if available_only:
        query = query.filter(
            Tour.id.in_(
                db.session.query(TourAvailability.tour_id).filter(
                    TourAvailability.date >= date.today(),
                    TourAvailability.spots_remaining > 0
                )
            )
        )

    sort_options = {
        'title': Tour.title.asc(),
        'price_low': Tour.price.asc(),
        'price_high': Tour.price.desc(),
        'duration': Tour.duration.asc(),
    }
    query = query.order_by(sort_options.get(sort_by, Tour.title.asc()))

    return query.all()


def get_categories():
    """Get distinct categories from active tours."""
    return [r[0] for r in db.session.query(Tour.category).filter_by(is_active=True).distinct().order_by(Tour.category).all()]


def get_available_dates(tour_id):
    """Get future dates with available spots for a tour."""
    return TourAvailability.query.filter(
        TourAvailability.tour_id == tour_id,
        TourAvailability.date >= date.today(),
        TourAvailability.spots_remaining > 0
    ).order_by(TourAvailability.date).all()
