"""
Seed script: creates admin user, sample tours, availability, and bookings.
Usage: python seed.py [--reset]
"""
import sys
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import Admin, Tour, TourAvailability, Booking

app = create_app()

TOURS_DATA = [
    {
        'title': 'Coral Reef Snorkeling Adventure',
        'slug': 'coral-reef-snorkeling',
        'description': 'Dive into an underwater paradise teeming with vibrant coral formations and tropical fish. Our expert marine guides will take you to the best snorkeling spots, where you can swim alongside sea turtles, rays, and hundreds of colorful fish species in crystal-clear warm waters. Equipment and boat transfer included.',
        'price': 119.00,
        'duration': 'Half day',
        'category': 'Snorkeling',
        'hero_image': 'snorkeling-tour.jpg',
        'included': 'Snorkeling gear\nBoat transfer\nMarine guide\nLight lunch\nUnderwater photos',
        'excluded': 'Gratuities\nSunscreen\nTowels\nHotel pickup',
        'is_active': True,
    },
    {
        'title': 'Nurse Shark Encounter',
        'slug': 'nurse-shark-encounter',
        'description': 'Get up close with the gentle giants of the sea on this unforgettable shark encounter tour. Wade into crystal-clear shallow waters and swim alongside nurse sharks in their natural habitat. Our experienced marine guides ensure a safe and thrilling experience as these magnificent creatures glide around you.',
        'price': 149.00,
        'duration': '3 hours',
        'category': 'Wildlife',
        'hero_image': 'shark-encounter.jpg',
        'included': 'Expert marine guide\nSafety briefing\nSnorkeling gear\nBoat transfer\nRefreshments\nPhotos',
        'excluded': 'Gratuities\nSunscreen\nHotel pickup',
        'is_active': True,
    },
    {
        'title': 'Sunset Beach & Kayak Experience',
        'slug': 'sunset-kayak-experience',
        'description': 'Paddle through crystal-clear waters as the sun paints the sky in spectacular colors. This magical experience takes you along pristine coastlines and hidden coves. Explore secluded beaches by kayak, then relax on white sand as the golden hour transforms the island into a paradise of warm light.',
        'price': 89.00,
        'duration': '2.5 hours',
        'category': 'Adventure',
        'hero_image': 'beach-kayak.jpg',
        'included': 'Kayak and paddle\nLife jacket\nBeach access\nSunset refreshment\nProfessional guide',
        'excluded': 'Gratuities\nPhotography service\nHotel pickup',
        'is_active': True,
    },
    {
        'title': 'Mangrove Discovery Boat Tour',
        'slug': 'mangrove-discovery-tour',
        'description': 'Navigate through the enchanting mangrove channels that weave through our island\'s coastline. This guided boat tour reveals the hidden ecosystem where land meets sea. Spot exotic birds, juvenile fish nurseries, and learn about the vital role mangroves play in protecting our island shores.',
        'price': 75.00,
        'duration': '2 hours',
        'category': 'Nature',
        'hero_image': 'mangrove-boat.jpg',
        'included': 'Certified nature guide\nBoat tour\nRefreshments and snacks\nWildlife identification booklet',
        'excluded': 'Gratuities\nSunscreen\nHotel transportation',
        'is_active': True,
    },
    {
        'title': 'Island Flavors Boat Cruise',
        'slug': 'island-flavors-cruise',
        'description': 'Savor the authentic flavors of island cuisine aboard our comfortable tour boat. Cruise through turquoise waters while enjoying fresh tropical fruits, local delicacies, and refreshing island beverages served by our friendly crew. A perfect blend of scenery and island hospitality.',
        'price': 99.00,
        'duration': '3.5 hours',
        'category': 'Experience',
        'hero_image': 'island-food.jpg',
        'included': 'Boat cruise\nFresh fruit and local snacks\nIsland beverages\nKnowledgeable crew\nSwim stop',
        'excluded': 'Gratuities\nAlcoholic drinks\nHotel transportation',
        'is_active': True,
    },
    {
        'title': 'Stingray & Marine Life Snorkel',
        'slug': 'stingray-marine-snorkel',
        'description': 'Swim alongside graceful stingrays and discover the vibrant marine life beneath the surface. This guided snorkeling tour takes you to pristine sandbar locations where rays and other marine creatures gather in crystal-clear shallow waters. An awe-inspiring experience for all ages.',
        'price': 129.00,
        'duration': 'Half day',
        'category': 'Wildlife',
        'hero_image': 'stingray-snorkel.jpg',
        'included': 'Snorkeling gear\nBoat transfer\nMarine biologist guide\nLight lunch\nPhotos',
        'excluded': 'Gratuities\nSunscreen\nTowels\nHotel pickup',
        'is_active': True,
    },
]


def seed(reset=False):
    with app.app_context():
        if reset:
            db.drop_all()
            print("Dropped all tables.")

        db.create_all()
        print("Created tables.")

        # Create admin
        admin = Admin.query.filter_by(email='admin@example.com').first()
        if not admin:
            admin = Admin(email='admin@example.com')
            admin.set_password('changeme123')
            db.session.add(admin)
            db.session.commit()
            print("Created admin: admin@example.com / changeme123")
        else:
            print("Admin already exists.")

        # Create tours
        for data in TOURS_DATA:
            existing = Tour.query.filter_by(slug=data['slug']).first()
            if not existing:
                tour = Tour(**data)
                db.session.add(tour)
                print(f"  Created tour: {data['title']}")
            else:
                print(f"  Tour exists: {data['title']}")

        db.session.commit()

        # Create availability (next 30 days for each tour)
        tours = Tour.query.all()
        today = date.today()
        for tour in tours:
            existing_count = TourAvailability.query.filter_by(tour_id=tour.id).count()
            if existing_count == 0:
                capacities = {'Adventure': 12, 'Cultural': 20, 'Nature': 15}
                cap = capacities.get(tour.category, 15)
                for i in range(1, 31):
                    d = today + timedelta(days=i)
                    avail = TourAvailability(
                        tour_id=tour.id,
                        date=d,
                        capacity=cap,
                        spots_remaining=cap
                    )
                    db.session.add(avail)
                print(f"  Created 30 days of availability for: {tour.title}")

        db.session.commit()

        # Create sample bookings
        if Booking.query.count() == 0:
            sample_bookings = [
                {'tour_slug': 'coral-reef-snorkeling', 'name': 'Sarah Johnson', 'email': 'sarah@example.com', 'phone': '+1-555-0101', 'days_ahead': 3, 'guests': 2},
                {'tour_slug': 'nurse-shark-encounter', 'name': 'Michael Chen', 'email': 'mchen@example.com', 'phone': '+1-555-0102', 'days_ahead': 5, 'guests': 4},
                {'tour_slug': 'sunset-kayak-experience', 'name': 'Emma Williams', 'email': 'emma@example.com', 'phone': '+1-555-0103', 'days_ahead': 7, 'guests': 2},
                {'tour_slug': 'stingray-marine-snorkel', 'name': 'James Rodriguez', 'email': 'jrod@example.com', 'phone': '+1-555-0104', 'days_ahead': 2, 'guests': 3},
                {'tour_slug': 'island-flavors-cruise', 'name': 'Lisa Park', 'email': 'lpark@example.com', 'phone': '+1-555-0105', 'days_ahead': 10, 'guests': 1},
            ]
            for b in sample_bookings:
                tour = Tour.query.filter_by(slug=b['tour_slug']).first()
                if tour:
                    booking_date = today + timedelta(days=b['days_ahead'])
                    booking = Booking(
                        tour_id=tour.id,
                        customer_name=b['name'],
                        email=b['email'],
                        phone=b['phone'],
                        booking_date=booking_date,
                        guest_count=b['guests'],
                        total_price=float(tour.price) * b['guests'],
                        status='confirmed'
                    )
                    db.session.add(booking)

                    # Update availability
                    avail = TourAvailability.query.filter_by(
                        tour_id=tour.id, date=booking_date
                    ).first()
                    if avail:
                        avail.spots_remaining -= b['guests']

                    print(f"  Created booking: {b['name']} for {tour.title}")

            db.session.commit()
            print("Sample bookings created.")
        else:
            print("Bookings already exist.")

        print("\nSeed complete!")
        print("Admin login: admin@example.com / changeme123")


if __name__ == '__main__':
    reset = '--reset' in sys.argv
    seed(reset=reset)
