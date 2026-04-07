import re
from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app
from app.extensions import db, mail
from app.models import Tour, TourAvailability, ContactMessage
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


@bp.route('/about')
def about():
    return render_template('public/about.html')


@bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        errors = []
        if not name or len(name) < 2:
            errors.append('Name is required.')
        if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            errors.append('A valid email is required.')
        if not subject:
            errors.append('Subject is required.')
        if not message or len(message) < 10:
            errors.append('Message must be at least 10 characters.')

        if errors:
            if request.headers.get('HX-Request'):
                return render_template('partials/contact_result.html', errors=errors, success=False)
            for e in errors:
                flash(e, 'error')
            return render_template('public/contact.html')

        msg = ContactMessage(
            name=name, email=email, phone=phone,
            subject=subject, message=message
        )
        db.session.add(msg)
        db.session.commit()

        # Try to send email notification to admin
        try:
            from flask_mail import Message
            admin_email = current_app.config.get('ADMIN_EMAIL', 'admin@example.com')
            email_msg = Message(
                subject=f'New Contact: {subject}',
                recipients=[admin_email],
                body=f'New contact form submission:\n\n'
                     f'Name: {name}\nEmail: {email}\nPhone: {phone}\n'
                     f'Subject: {subject}\n\nMessage:\n{message}'
            )
            mail.send(email_msg)
        except Exception:
            pass  # Email sending is best-effort; message is saved to DB regardless

        if request.headers.get('HX-Request'):
            return render_template('partials/contact_result.html', success=True)

        flash('Thank you! Your message has been sent. We\'ll get back to you soon.', 'success')
        return redirect(url_for('public.contact'))

    return render_template('public/contact.html')
