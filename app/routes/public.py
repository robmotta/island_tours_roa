from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from app.extensions import db
from app.models import Tour, TourAvailability
from app.services.booking_service import create_booking
from app.services.tour_service import get_filtered_tours, get_categories, get_available_dates
from app.utils.validators import validate_booking

bp = Blueprint('public', __name__)


@bp.route('/')
def home():
    tours = Tour.query.filter_by(is_active=True).limit(3).all()
    return render_template('public/home.html', tours=tours)


@bp.route('/tours')
def tours():
    category = request.args.get('category', '')
    sort_by = request.args.get('sort', 'title')
    tours = get_filtered_tours(category=category or None, sort_by=sort_by)
    categories = get_categories()

    if request.headers.get('HX-Request'):
        return render_template('partials/tour_cards.html', tours=tours)

    return render_template('public/tours.html', tours=tours, categories=categories,
                           current_category=category, current_sort=sort_by)


@bp.route('/tours/<slug>')
def tour_detail(slug):
    tour = Tour.query.filter_by(slug=slug, is_active=True).first_or_404()
    available_dates = get_available_dates(tour.id)
    return render_template('public/tour_detail.html', tour=tour, available_dates=available_dates)


@bp.route('/tours/<slug>/book', methods=['POST'])
def book_tour(slug):
    tour = Tour.query.filter_by(slug=slug, is_active=True).first_or_404()

    errors = validate_booking(request.form)
    if errors:
        if request.headers.get('HX-Request'):
            return render_template('partials/booking_result.html', errors=errors, success=False)
        for error in errors:
            flash(error, 'error')
        return redirect(url_for('public.tour_detail', slug=slug))

    booking_date = date.fromisoformat(request.form['booking_date'])
    guest_count = int(request.form['guest_count'])

    booking, error = create_booking(
        tour_id=tour.id,
        booking_date=booking_date,
        guest_count=guest_count,
        customer_name=request.form['customer_name'].strip(),
        email=request.form['email'].strip(),
        phone=request.form['phone'].strip()
    )

    if error:
        if request.headers.get('HX-Request'):
            return render_template('partials/booking_result.html', errors=[error], success=False)
        flash(error, 'error')
        return redirect(url_for('public.tour_detail', slug=slug))

    if request.headers.get('HX-Request'):
        return render_template('partials/booking_result.html', booking=booking, tour=tour, success=True)

    return render_template('public/booking_success.html', booking=booking, tour=tour)
