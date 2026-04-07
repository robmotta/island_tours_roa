from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func
from app.extensions import db
from app.models import Admin, Tour, TourAvailability, Booking, ContactMessage
from app.utils.validators import validate_tour
from app.utils.helpers import slugify
import os
from werkzeug.utils import secure_filename

bp = Blueprint('admin', __name__)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        admin = Admin.query.filter_by(email=email).first()

        if admin and admin.check_password(password):
            login_user(admin)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('admin.dashboard'))

        flash('Invalid email or password.', 'error')

    return render_template('admin/login.html')


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('admin.login'))


@bp.route('/')
@login_required
def dashboard():
    total_bookings = Booking.query.count()
    upcoming_bookings = Booking.query.filter(
        Booking.booking_date >= date.today(),
        Booking.status == 'confirmed'
    ).count()
    active_tours = Tour.query.filter_by(is_active=True).count()
    low_availability = TourAvailability.query.filter(
        TourAvailability.date >= date.today(),
        TourAvailability.spots_remaining <= 3,
        TourAvailability.spots_remaining > 0
    ).count()

    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()

    return render_template('admin/dashboard.html',
                           total_bookings=total_bookings,
                           upcoming_bookings=upcoming_bookings,
                           active_tours=active_tours,
                           low_availability=low_availability,
                           recent_bookings=recent_bookings)


@bp.route('/tours')
@login_required
def tours():
    all_tours = Tour.query.order_by(Tour.created_at.desc()).all()
    return render_template('admin/tours.html', tours=all_tours)


@bp.route('/tours/new', methods=['GET', 'POST'])
@login_required
def tour_new():
    if request.method == 'POST':
        errors = validate_tour(request.form)
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('admin/tour_form.html', tour=None, errors=errors)

        slug = slugify(request.form['title'])
        existing = Tour.query.filter_by(slug=slug).first()
        if existing:
            slug = f"{slug}-{Tour.query.count() + 1}"

        tour = Tour(
            title=request.form['title'].strip(),
            slug=slug,
            description=request.form['description'].strip(),
            price=float(request.form['price']),
            duration=request.form['duration'].strip(),
            category=request.form['category'].strip(),
            included=request.form.get('included', '').strip(),
            excluded=request.form.get('excluded', '').strip(),
            is_active='is_active' in request.form
        )

        # Handle image upload
        if 'hero_image' in request.files:
            file = request.files['hero_image']
            if file.filename:
                filename = secure_filename(f"{slug}-{file.filename}")
                from flask import current_app
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                tour.hero_image = filename

        db.session.add(tour)
        db.session.commit()
        flash('Tour created successfully.', 'success')
        return redirect(url_for('admin.tours'))

    return render_template('admin/tour_form.html', tour=None)


@bp.route('/tours/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def tour_edit(id):
    tour = db.session.get(Tour, id) or abort(404)

    if request.method == 'POST':
        errors = validate_tour(request.form)
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('admin/tour_form.html', tour=tour, errors=errors)

        tour.title = request.form['title'].strip()
        tour.description = request.form['description'].strip()
        tour.price = float(request.form['price'])
        tour.duration = request.form['duration'].strip()
        tour.category = request.form['category'].strip()
        tour.included = request.form.get('included', '').strip()
        tour.excluded = request.form.get('excluded', '').strip()
        tour.is_active = 'is_active' in request.form

        if 'hero_image' in request.files:
            file = request.files['hero_image']
            if file.filename:
                filename = secure_filename(f"{tour.slug}-{file.filename}")
                from flask import current_app
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                tour.hero_image = filename

        db.session.commit()
        flash('Tour updated successfully.', 'success')
        return redirect(url_for('admin.tours'))

    return render_template('admin/tour_form.html', tour=tour)


@bp.route('/tours/<int:id>', methods=['DELETE'])
@login_required
def tour_delete(id):
    tour = db.session.get(Tour, id) or abort(404)
    db.session.delete(tour)
    db.session.commit()

    if request.headers.get('HX-Request'):
        return ''

    flash('Tour deleted.', 'success')
    return redirect(url_for('admin.tours'))


@bp.route('/tours/<int:id>/toggle', methods=['PATCH'])
@login_required
def tour_toggle(id):
    tour = db.session.get(Tour, id) or abort(404)
    tour.is_active = not tour.is_active
    db.session.commit()

    if request.headers.get('HX-Request'):
        return render_template('partials/admin_tour_row.html', tour=tour)

    return redirect(url_for('admin.tours'))


@bp.route('/tours/<int:id>/availability', methods=['GET', 'POST'])
@login_required
def tour_availability(id):
    tour = db.session.get(Tour, id) or abort(404)

    if request.method == 'POST':
        avail_date = date.fromisoformat(request.form['date'])
        capacity = int(request.form['capacity'])

        existing = TourAvailability.query.filter_by(tour_id=id, date=avail_date).first()
        if existing:
            existing.capacity = capacity
            existing.spots_remaining = capacity
        else:
            avail = TourAvailability(
                tour_id=id, date=avail_date,
                capacity=capacity, spots_remaining=capacity
            )
            db.session.add(avail)

        db.session.commit()

        if request.headers.get('HX-Request'):
            availability = TourAvailability.query.filter_by(tour_id=id).filter(
                TourAvailability.date >= date.today()
            ).order_by(TourAvailability.date).all()
            return render_template('partials/availability_dates.html', availability=availability, tour=tour)

        flash('Availability updated.', 'success')
        return redirect(url_for('admin.tour_availability', id=id))

    availability = TourAvailability.query.filter_by(tour_id=id).filter(
        TourAvailability.date >= date.today()
    ).order_by(TourAvailability.date).all()

    return render_template('admin/availability.html', tour=tour, availability=availability)


@bp.route('/availability/<int:id>', methods=['DELETE'])
@login_required
def availability_delete(id):
    avail = db.session.get(TourAvailability, id) or abort(404)
    db.session.delete(avail)
    db.session.commit()

    if request.headers.get('HX-Request'):
        return ''

    return redirect(url_for('admin.tour_availability', id=avail.tour_id))


@bp.route('/bookings')
@login_required
def bookings():
    status_filter = request.args.get('status', '')
    query = Booking.query.order_by(Booking.created_at.desc())

    if status_filter:
        query = query.filter_by(status=status_filter)

    all_bookings = query.all()

    if request.headers.get('HX-Request'):
        return render_template('partials/admin_booking_table.html', bookings=all_bookings)

    return render_template('admin/bookings.html', bookings=all_bookings, current_status=status_filter)


@bp.route('/bookings/<int:id>')
@login_required
def booking_detail(id):
    booking = db.session.get(Booking, id) or abort(404)
    return render_template('admin/booking_detail.html', booking=booking)


@bp.route('/bookings/<int:id>/status', methods=['PATCH'])
@login_required
def booking_status(id):
    booking = db.session.get(Booking, id) or abort(404)
    new_status = request.form.get('status')

    if new_status in ('confirmed', 'cancelled', 'completed'):
        # If cancelling, restore spots
        if new_status == 'cancelled' and booking.status != 'cancelled':
            avail = TourAvailability.query.filter_by(
                tour_id=booking.tour_id, date=booking.booking_date
            ).first()
            if avail:
                avail.spots_remaining += booking.guest_count

        booking.status = new_status
        db.session.commit()

    if request.headers.get('HX-Request'):
        return render_template('partials/admin_booking_row.html', booking=booking)

    return redirect(url_for('admin.bookings'))


@bp.route('/messages')
@login_required
def messages():
    all_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/messages.html', messages=all_messages)


@bp.route('/messages/<int:id>')
@login_required
def message_detail(id):
    msg = db.session.get(ContactMessage, id) or abort(404)
    if not msg.is_read:
        msg.is_read = True
        db.session.commit()
    return render_template('admin/message_detail.html', message=msg)


@bp.route('/messages/<int:id>', methods=['DELETE'])
@login_required
def message_delete(id):
    msg = db.session.get(ContactMessage, id) or abort(404)
    db.session.delete(msg)
    db.session.commit()
    if request.headers.get('HX-Request'):
        return ''
    return redirect(url_for('admin.messages'))
