import random
from datetime import datetime, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import (
    Property, Flight, Review, Booking, Payment, Invoice,
    UserProfile, Notification, CancellationPolicy,
)


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Created superuser: admin / admin123'))

        # Create host users
        hosts = []
        host_data = [
            ('sarah_host', 'sarah@example.com', 'Sarah', 'Johnson'),
            ('mike_host', 'mike@example.com', 'Mike', 'Chen'),
            ('priya_host', 'priya@example.com', 'Priya', 'Patel'),
        ]
        for username, email, first, last in host_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'first_name': first, 'last_name': last}
            )
            if created:
                user.set_password('host123')
                user.save()
                profile = user.profile
                profile.user_type = 'host'
                profile.bio = f'Experienced host with beautiful properties. Welcome to my listings!'
                profile.phone = f'+1-555-{random.randint(1000, 9999)}'
                profile.city = random.choice(['New York', 'Los Angeles', 'Mumbai', 'London'])
                profile.country = random.choice(['USA', 'India', 'UK'])
                profile.identity_verified = True
                profile.is_superhost = random.choice([True, False])
                profile.response_rate = Decimal(str(random.uniform(85, 100)))
                profile.save()
            hosts.append(user)

        # Create guest users
        guests = []
        guest_data = [
            ('john_guest', 'john@example.com', 'John', 'Doe'),
            ('emma_guest', 'emma@example.com', 'Emma', 'Wilson'),
        ]
        for username, email, first, last in guest_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'first_name': first, 'last_name': last}
            )
            if created:
                user.set_password('guest123')
                user.save()
            guests.append(user)

        self.stdout.write(self.style.SUCCESS(f'Created {len(hosts)} hosts and {len(guests)} guests'))

        # Create properties
        properties_data = [
            {
                'title': 'Luxury Beachfront Villa',
                'description': 'A stunning beachfront villa with panoramic ocean views, private pool, and direct beach access. Perfect for a relaxing getaway with family or friends.',
                'property_type': 'villa',
                'location': '123 Ocean Drive',
                'city': 'Miami',
                'state': 'Florida',
                'zip_code': '33139',
                'latitude': 25.7617,
                'longitude': -80.1918,
                'price_per_night': Decimal('350.00'),
                'bedrooms': 4,
                'bathrooms': 3,
                'max_guests': 8,
                'amenities': 'WiFi, Pool, Beach Access, Kitchen, Air Conditioning, Parking, BBQ, Smart TV',
                'meal_option': 'breakfast',
                'rating': Decimal('4.80'),
                'reviews_count': 45,
            },
            {
                'title': 'Cozy Mountain Cabin',
                'description': 'Escape to this charming mountain cabin surrounded by pine trees. Features a crackling fireplace, hot tub, and stunning mountain views.',
                'property_type': 'cabin',
                'location': '456 Mountain Trail',
                'city': 'Aspen',
                'state': 'Colorado',
                'zip_code': '81611',
                'latitude': 39.1911,
                'longitude': -106.8175,
                'price_per_night': Decimal('200.00'),
                'bedrooms': 2,
                'bathrooms': 2,
                'max_guests': 4,
                'amenities': 'WiFi, Fireplace, Hot Tub, Kitchen, Hiking Trails, Ski Storage, Mountain View',
                'meal_option': 'breakfast_lunch',
                'rating': Decimal('4.90'),
                'reviews_count': 62,
            },
            {
                'title': 'Modern Downtown Apartment',
                'description': 'Sleek and stylish apartment in the heart of downtown Manhattan. Walking distance to Times Square, Broadway, and the best restaurants in the city.',
                'property_type': 'apartment',
                'location': '789 5th Avenue',
                'city': 'New York',
                'state': 'New York',
                'zip_code': '10019',
                'latitude': 40.7580,
                'longitude': -73.9855,
                'price_per_night': Decimal('275.00'),
                'bedrooms': 2,
                'bathrooms': 1,
                'max_guests': 4,
                'amenities': 'WiFi, Gym, Doorman, Kitchen, Washer/Dryer, City View, Smart TV',
                'meal_option': 'no_meal',
                'rating': Decimal('4.65'),
                'reviews_count': 89,
            },
            {
                'title': 'Charming Countryside House',
                'description': 'A beautiful countryside house with a large garden, orchard, and peaceful surroundings. Ideal for those seeking tranquility and nature.',
                'property_type': 'house',
                'location': '12 Rural Lane',
                'city': 'Cotswolds',
                'state': 'Gloucestershire',
                'zip_code': 'GL54 1BB',
                'latitude': 51.8330,
                'longitude': -1.8433,
                'price_per_night': Decimal('180.00'),
                'bedrooms': 3,
                'bathrooms': 2,
                'max_guests': 6,
                'amenities': 'WiFi, Garden, Parking, Kitchen, Fireplace, Pet Friendly, Bicycle Rental',
                'meal_option': 'breakfast_lunch_dinner',
                'rating': Decimal('4.75'),
                'reviews_count': 34,
            },
            {
                'title': 'Skyline Penthouse Suite',
                'description': 'An ultra-luxurious penthouse with floor-to-ceiling windows offering breathtaking city skyline views. Rooftop terrace with jacuzzi included.',
                'property_type': 'penthouse',
                'location': '100 Skyline Blvd',
                'city': 'Los Angeles',
                'state': 'California',
                'zip_code': '90015',
                'latitude': 34.0407,
                'longitude': -118.2468,
                'price_per_night': Decimal('500.00'),
                'bedrooms': 3,
                'bathrooms': 3,
                'max_guests': 6,
                'amenities': 'WiFi, Rooftop Terrace, Jacuzzi, Gym, Concierge, Kitchen, Parking, Smart TV',
                'meal_option': 'breakfast',
                'rating': Decimal('4.95'),
                'reviews_count': 28,
            },
            {
                'title': 'Artist Studio Loft',
                'description': 'A creative and spacious studio loft in the arts district. Exposed brick walls, high ceilings, and tons of natural light. Perfect for creative souls.',
                'property_type': 'studio',
                'location': '55 Arts District Way',
                'city': 'Portland',
                'state': 'Oregon',
                'zip_code': '97209',
                'latitude': 45.5231,
                'longitude': -122.6765,
                'price_per_night': Decimal('120.00'),
                'bedrooms': 1,
                'bathrooms': 1,
                'max_guests': 2,
                'amenities': 'WiFi, Art Supplies, Kitchen, Coffee Machine, Record Player, Bike Rental',
                'meal_option': 'no_meal',
                'rating': Decimal('4.70'),
                'reviews_count': 51,
            },
            {
                'title': 'Tropical Paradise Villa',
                'description': 'Wake up to the sound of waves in this tropical villa with lush gardens, infinity pool, and outdoor dining area. True island luxury.',
                'property_type': 'villa',
                'location': '88 Palm Beach Road',
                'city': 'Goa',
                'state': 'Goa',
                'zip_code': '403001',
                'latitude': 15.4909,
                'longitude': 73.8278,
                'price_per_night': Decimal('150.00'),
                'bedrooms': 3,
                'bathrooms': 2,
                'max_guests': 6,
                'amenities': 'WiFi, Pool, Garden, Kitchen, Beach Nearby, BBQ, Outdoor Shower, Hammock',
                'meal_option': 'breakfast_lunch_dinner',
                'rating': Decimal('4.85'),
                'reviews_count': 73,
            },
            {
                'title': 'Historic City Center Flat',
                'description': 'Live like a local in this beautifully restored flat in the historic city center. Walk to museums, cafes, and iconic landmarks.',
                'property_type': 'apartment',
                'location': '22 Heritage Street',
                'city': 'London',
                'state': 'England',
                'zip_code': 'WC2N 5DU',
                'latitude': 51.5074,
                'longitude': -0.1278,
                'price_per_night': Decimal('220.00'),
                'bedrooms': 2,
                'bathrooms': 1,
                'max_guests': 3,
                'amenities': 'WiFi, Kitchen, Washer, Central Location, Smart TV, Book Collection',
                'meal_option': 'breakfast',
                'rating': Decimal('4.60'),
                'reviews_count': 96,
            },
        ]

        created_properties = []
        for i, pdata in enumerate(properties_data):
            host = hosts[i % len(hosts)]
            prop, created = Property.objects.get_or_create(
                title=pdata['title'],
                defaults={
                    **pdata,
                    'owner': host,
                    'available_from': datetime.now().date(),
                    'available_to': (datetime.now() + timedelta(days=365)).date(),
                    'is_active': True,
                    'image': 'properties/placeholder.jpg',
                }
            )
            created_properties.append(prop)

        self.stdout.write(self.style.SUCCESS(f'Created {len(created_properties)} properties'))

        # Create reviews
        review_comments = [
            'Amazing stay! The host was incredibly welcoming and the property was even better than the photos.',
            'Great location but the WiFi could have been faster. Overall a wonderful experience.',
            'Absolutely stunning property. We had the best vacation of our lives here!',
            'Clean, comfortable, and perfectly located. Would definitely come back again.',
            'The host went above and beyond. Fresh flowers and a welcome basket were waiting for us.',
            'Peaceful retreat with beautiful views. Exactly what we needed to recharge.',
            'Good value for money. The kitchen was well-equipped and the beds were comfortable.',
            'Lovely place with great amenities. The pool was the highlight of our stay!',
        ]

        review_count = 0
        for prop in created_properties:
            for guest in guests:
                if random.random() > 0.3:
                    review, created = Review.objects.get_or_create(
                        property=prop,
                        reviewer=guest,
                        defaults={
                            'rating': random.randint(4, 5),
                            'comment': random.choice(review_comments),
                            'title': random.choice(['Great Stay!', 'Wonderful!', 'Loved it!', 'Perfect Getaway', 'Highly Recommended']),
                            'cleanliness_rating': random.randint(4, 5),
                            'communication_rating': random.randint(4, 5),
                            'location_rating': random.randint(3, 5),
                            'value_rating': random.randint(3, 5),
                            'is_verified_booking': True,
                        }
                    )
                    if created:
                        review_count += 1

        self.stdout.write(self.style.SUCCESS(f'Created {review_count} reviews'))

        # Create flights
        airlines = [
            ('AI', 'Air India', 'Boeing 787'),
            ('BA', 'British Airways', 'Airbus A380'),
            ('UA', 'United Airlines', 'Boeing 777'),
            ('EK', 'Emirates', 'Airbus A380'),
            ('SQ', 'Singapore Airlines', 'Boeing 777'),
        ]

        routes = [
            ('New York', 'London'),
            ('Los Angeles', 'Tokyo'),
            ('Mumbai', 'Dubai'),
            ('London', 'Paris'),
            ('New York', 'Miami'),
            ('Delhi', 'Mumbai'),
            ('San Francisco', 'Seattle'),
            ('Chicago', 'Los Angeles'),
        ]

        flight_count = 0
        for i, (dep, arr) in enumerate(routes):
            airline_code, airline_name, aircraft = airlines[i % len(airlines)]
            for day_offset in range(1, 8):
                dep_time = datetime.now() + timedelta(days=day_offset, hours=random.randint(6, 20))
                duration_hours = random.uniform(2, 12)
                arr_time = dep_time + timedelta(hours=duration_hours)

                flight, created = Flight.objects.get_or_create(
                    flight_number=f'{airline_code}{1000 + i * 10 + day_offset}',
                    defaults={
                        'airline_code': airline_code,
                        'departure_city': dep,
                        'arrival_city': arr,
                        'departure_time': dep_time,
                        'arrival_time': arr_time,
                        'airline_name': airline_name,
                        'aircraft_type': aircraft,
                        'total_seats': random.choice([180, 250, 300, 350]),
                        'available_seats': random.randint(20, 200),
                        'base_price': Decimal(str(random.randint(150, 800))),
                        'cabin_class': random.choice(['economy', 'business', 'first']),
                        'status': 'scheduled',
                        'is_active': True,
                    }
                )
                if created:
                    flight_count += 1

        self.stdout.write(self.style.SUCCESS(f'Created {flight_count} flights'))

        # Create some bookings
        booking_count = 0
        for guest in guests:
            for prop in random.sample(created_properties, min(3, len(created_properties))):
                check_in = datetime.now().date() + timedelta(days=random.randint(5, 30))
                check_out = check_in + timedelta(days=random.randint(2, 7))
                nights = (check_out - check_in).days
                total = prop.price_per_night * nights

                booking, created = Booking.objects.get_or_create(
                    listing=prop,
                    guest=guest,
                    check_in_date=check_in,
                    defaults={
                        'check_out_date': check_out,
                        'number_of_guests': random.randint(1, prop.max_guests),
                        'total_price': total,
                        'status': random.choice(['pending', 'confirmed', 'completed']),
                    }
                )
                if created:
                    booking_count += 1

        self.stdout.write(self.style.SUCCESS(f'Created {booking_count} bookings'))

        # Create notifications for testuser1
        test_user = User.objects.filter(username='testuser1').first()
        if test_user:
            notif_data = [
                ('booking', 'Booking Confirmed!', 'Your booking for Luxury Beachfront Villa has been confirmed.'),
                ('message', 'New Message', 'Sarah Johnson sent you a message about your upcoming stay.'),
                ('review', 'New Review', 'Your property received a 5-star review from Emma Wilson!'),
                ('system', 'Welcome!', 'Welcome to AirBNB Clone! Start exploring properties and book your dream stay.'),
                ('price_alert', 'Price Drop!', 'A property on your wishlist has dropped in price. Check it out!'),
            ]
            for ntype, title, desc in notif_data:
                Notification.objects.get_or_create(
                    user=test_user,
                    title=title,
                    defaults={
                        'notification_type': ntype,
                        'description': desc,
                    }
                )
            self.stdout.write(self.style.SUCCESS('Created notifications for testuser1'))

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
        self.stdout.write('')
        self.stdout.write('Login credentials:')
        self.stdout.write('  Admin:  admin / admin123')
        self.stdout.write('  Hosts:  sarah_host / host123, mike_host / host123, priya_host / host123')
        self.stdout.write('  Guests: john_guest / guest123, emma_guest / guest123')
