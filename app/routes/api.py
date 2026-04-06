from datetime import date
from flask import Blueprint, request, render_template
from app.models import Tour, TourAvailability
from app.services.tour_service import get_filtered_tours, get_categories, get_available_dates

bp = Blueprint('api', __name__)


@bp.route('/tours/filter')
def filter_tours():
    category = request.args.get('category', '')
    sort_by = request.args.get('sort', 'title')
    tours = get_filtered_tours(category=category or None, sort_by=sort_by)
    return render_template('partials/tour_cards.html', tours=tours)


@bp.route('/tours/<int:id>/dates')
def tour_dates(id):
    available = get_available_dates(id)
    return render_template('partials/availability_dates.html', availability=available, context='public')


@bp.route('/tours/<int:id>/spots')
def tour_spots(id):
    date_str = request.args.get('date', '')
    if not date_str:
        return '<span class="text-gray-500">Select a date</span>'

    try:
        selected_date = date.fromisoformat(date_str)
    except ValueError:
        return '<span class="text-red-500">Invalid date</span>'

    avail = TourAvailability.query.filter_by(tour_id=id, date=selected_date).first()
    if not avail or avail.spots_remaining <= 0:
        return '<span class="text-red-500 font-semibold">No spots available</span>'

    if avail.spots_remaining <= 3:
        return f'<span class="text-amber-500 font-semibold">Only {avail.spots_remaining} spots left!</span>'

    return f'<span class="text-green-600">{avail.spots_remaining} spots available</span>'
