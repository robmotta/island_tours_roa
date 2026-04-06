import re
from datetime import date


def validate_booking(form_data):
    """Validate booking form data. Returns list of error messages."""
    errors = []

    name = form_data.get('customer_name', '').strip()
    if not name or len(name) < 2:
        errors.append("Name is required (at least 2 characters).")

    email = form_data.get('email', '').strip()
    if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        errors.append("A valid email address is required.")

    phone = form_data.get('phone', '').strip()
    if not phone or len(phone) < 7:
        errors.append("A valid phone number is required.")

    try:
        guest_count = int(form_data.get('guest_count', 0))
        if guest_count < 1 or guest_count > 20:
            errors.append("Guest count must be between 1 and 20.")
    except (ValueError, TypeError):
        errors.append("Guest count must be a number.")

    booking_date_str = form_data.get('booking_date', '')
    if not booking_date_str:
        errors.append("Please select a date.")
    else:
        try:
            booking_date = date.fromisoformat(booking_date_str)
            if booking_date < date.today():
                errors.append("Booking date cannot be in the past.")
        except ValueError:
            errors.append("Invalid date format.")

    return errors


def validate_tour(form_data):
    """Validate tour form data. Returns list of error messages."""
    errors = []

    if not form_data.get('title', '').strip():
        errors.append("Title is required.")

    if not form_data.get('description', '').strip():
        errors.append("Description is required.")

    try:
        price = float(form_data.get('price', 0))
        if price <= 0:
            errors.append("Price must be greater than zero.")
    except (ValueError, TypeError):
        errors.append("Price must be a valid number.")

    if not form_data.get('duration', '').strip():
        errors.append("Duration is required.")

    if not form_data.get('category', '').strip():
        errors.append("Category is required.")

    return errors
