
Build a production-ready tour booking web app for one location with multiple tour destinations.

Required stack:
- HTMX
- Python backend
- Node.js only for asset/build tooling if needed
- Prefer Flask or Django
- Server-rendered HTML, minimal JavaScript, no SPA approach

Features:
- Public tours page with responsive premium UI
- Multiple tours shown as cards/detail views
- Each tour: title, image, description, duration, price, included/excluded, availability, booking CTA
- Filtering/sorting by price, duration, category, availability

Booking:
- User selects tour, date, guest count, name, email, phone
- Save booking to DB
- Prevent overbooking using per-date capacity
- Show success/error states

Admin:
- Secure login for exactly 1 admin
- Protected admin routes
- Admin can create/edit/delete/enable-disable tours
- Admin can manage per-date availability
- Admin can view bookings and update booking status
- Dashboard shows total bookings, upcoming bookings, active tours, low availability

Models:
- admins(id, email, password_hash, created_at)
- tours(id, title, slug, description, price, duration, hero_image, category, included, excluded, is_active, created_at, updated_at)
- tour_availability(id, tour_id, date, capacity, spots_remaining)
- bookings(id, tour_id, customer_name, email, phone, booking_date, guest_count, total_price, status, created_at)

Rules:
- Use HTMX partial rendering for filters, forms, admin tables, and updates
- Validate inputs server-side
- Hash passwords securely
- Protect all admin mutations
- Booking logic must update availability atomically
- Keep code simple, maintainable, production-minded

Output:
1. Architecture summary
2. Chosen Python framework and why
3. File tree
4. Models/schema
5. Routes
6. Full code file-by-file
7. HTMX partials
8. Seed data
9. Setup steps
10. Sample local admin credentials
11. Deployment notes

Label every file path clearly. Do not omit critical files.