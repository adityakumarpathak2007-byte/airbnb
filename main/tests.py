from django.test import TestCase
from django.contrib.auth.models import User
from main.models import UserProfile, Wishlist, Property, Booking


class UserProfileTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='123')

    def test_user_profile_creation(self):
        profile = self.user.profile
        self.assertIsNotNone(profile)
        self.assertEqual(profile.user, self.user)

    def test_wishlist_creation(self):
        wishlist = self.user.wishlist
        self.assertIsNotNone(wishlist)
        self.assertEqual(wishlist.user, self.user)


class BookingModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser2', password='123')
        self.owner = User.objects.create_user(username='owner', password='123')
        self.property = Property.objects.create(
            owner=self.owner,
            title='Test Property',
            description='Test',
            property_type='apartment',
            location='Test',
            city='City',
            state='State',
            zip_code='12345',
            latitude=0.0,
            longitude=0.0,
            price_per_night=100,
            bedrooms=2,
            bathrooms=1,
            max_guests=4,
            amenities='WiFi',
            available_from='2024-01-01',
            available_to='2024-12-31',
        )

    def test_booking_creation(self):
        booking = Booking.objects.create(
            listing=self.property,
            guest=self.user,
            check_in_date='2024-01-15',
            check_out_date='2024-01-20',
            number_of_guests=2,
            total_price=500,
        )
        self.assertEqual(booking.guest, self.user)
        self.assertEqual(booking.listing, self.property)
