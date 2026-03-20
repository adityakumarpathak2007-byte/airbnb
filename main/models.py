from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.db.models import Q


# ==================== PROPERTY MODELS ====================

class Property(models.Model):
    PROPERTY_TYPE_CHOICES = [
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('cabin', 'Cabin'),
        ('studio', 'Studio'),
        ('penthouse', 'Penthouse'),
    ]
    
    MEAL_OPTIONS = [
        ('no_meal', 'No Meal'),
        ('breakfast', 'Breakfast Only'),
        ('breakfast_lunch', 'Breakfast & Lunch'),
        ('breakfast_lunch_dinner', 'All Meals'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='properties')
    title = models.CharField(max_length=255)
    description = models.TextField()
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES)
    
    location = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    latitude = models.FloatField()
    longitude = models.FloatField()
    
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    bedrooms = models.IntegerField(validators=[MinValueValidator(1)])
    bathrooms = models.IntegerField(validators=[MinValueValidator(1)])
    max_guests = models.IntegerField(validators=[MinValueValidator(1)])
    
    amenities = models.TextField(help_text="Comma-separated list of amenities")
    meal_option = models.CharField(max_length=50, choices=MEAL_OPTIONS, default='no_meal')
    
    image = models.ImageField(upload_to='properties/')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    reviews_count = models.IntegerField(default=0)
    
    available_from = models.DateField()
    available_to = models.DateField()
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def get_amenities_list(self):
        return [a.strip() for a in self.amenities.split(',')]
    
    @property
    def average_rating(self):
        reviews = self.property_reviews.all()
        if reviews.exists():
            return sum([r.rating for r in reviews]) / reviews.count()
        return 0


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='properties/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.property.title}"


# ==================== REVIEW & RATING MODELS ====================

class Review(models.Model):
    RATING_CHOICES = [(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]
    
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='property_reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_given')
    rating = models.IntegerField(choices=RATING_CHOICES, validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    title = models.CharField(max_length=255, blank=True)
    
    cleanliness_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], default=3)
    communication_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], default=3)
    location_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], default=3)
    value_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], default=3)
    
    is_verified_booking = models.BooleanField(default=False)
    helpful_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('property', 'reviewer')

    def __str__(self):
        return f"{self.property.title} - {self.rating} stars"


class ReviewImage(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='reviews/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review image for {self.review.property.title}"


class HostReview(models.Model):
    """Reviews for hosts"""
    host = models.ForeignKey(User, on_delete=models.CASCADE, related_name='host_reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='host_reviews_given')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('host', 'reviewer')

    def __str__(self):
        return f"Review for {self.host.username}"


# ==================== DYNAMIC PRICING ====================

class DynamicPricing(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='pricing_rules')
    start_date = models.DateField()
    end_date = models.DateField()
    price_multiplier = models.DecimalField(max_digits=5, decimal_places=2, default=1.0, 
                                           help_text="Price multiplier (1.5 = 50% increase)")
    reason = models.CharField(max_length=255, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.property.title} - {self.start_date} to {self.end_date}"


# ==================== BOOKING MODELS ====================

class CancellationPolicy(models.Model):
    POLICY_TYPES = [
        ('flexible', 'Flexible - Free cancellation up to 24 hours before check-in'),
        ('moderate', 'Moderate - Free cancellation up to 5 days before check-in'),
        ('strict', 'Strict - Free cancellation up to 14 days before check-in'),
        ('non_refundable', 'Non-Refundable - No refunds'),
    ]
    
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='cancellation_policies')
    policy_type = models.CharField(max_length=20, choices=POLICY_TYPES)
    refund_percentage = models.IntegerField(default=100, help_text="% refund before deadline")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.property.title} - {self.get_policy_type_display()}"


class Booking(models.Model):
    BOOKING_STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    listing = models.ForeignKey(Property, on_delete=models.CASCADE)
    guest = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    number_of_guests = models.IntegerField(validators=[MinValueValidator(1)])
    
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='pending')
    
    special_requests = models.TextField(blank=True, null=True)
    cancellation_policy = models.ForeignKey(CancellationPolicy, on_delete=models.SET_NULL, null=True, blank=True)
    
    host_response = models.TextField(blank=True, null=True)
    host_responded_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking {self.id} - {self.listing.title}"

    @property
    def number_of_nights(self):
        return (self.check_out_date - self.check_in_date).days


class Payment(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_method = models.CharField(max_length=50, default='credit_card')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment {self.id} - {self.status}"


class Invoice(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='invoice')
    
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice {self.id} - Booking {self.booking.id}"


class Refund(models.Model):
    REFUND_STATUS = [
        ('requested', 'Requested'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('processed', 'Processed'),
    ]
    
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='refund')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=REFUND_STATUS, default='requested')
    
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Refund for Booking {self.booking.id}"


# ==================== FLIGHT MODELS ====================

class Flight(models.Model):
    CABIN_CLASSES = [
        ('economy', 'Economy'),
        ('business', 'Business'),
        ('first', 'First Class'),
    ]
    
    FLIGHT_STATUS = [
        ('scheduled', 'Scheduled'),
        ('boarding', 'Boarding'),
        ('departed', 'Departed'),
        ('in_air', 'In Air'),
        ('landed', 'Landed'),
        ('cancelled', 'Cancelled'),
    ]

    airline_code = models.CharField(max_length=10)
    flight_number = models.CharField(max_length=20, unique=True)
    
    departure_city = models.CharField(max_length=100)
    arrival_city = models.CharField(max_length=100)
    
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    
    airline_name = models.CharField(max_length=100)
    aircraft_type = models.CharField(max_length=50)
    
    total_seats = models.IntegerField(validators=[MinValueValidator(1)])
    available_seats = models.IntegerField(validators=[MinValueValidator(0)])
    
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    cabin_class = models.CharField(max_length=20, choices=CABIN_CLASSES, default='economy')
    status = models.CharField(max_length=20, choices=FLIGHT_STATUS, default='scheduled')
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['departure_time']

    def __str__(self):
        return f"{self.airline_code}{self.flight_number} - {self.departure_city} to {self.arrival_city}"

    @property
    def duration_hours(self):
        return (self.arrival_time - self.departure_time).total_seconds() / 3600


class FlightBooking(models.Model):
    BOOKING_STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='flight_bookings')
    passenger = models.ForeignKey(User, on_delete=models.CASCADE, related_name='flight_bookings')
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    passport_number = models.CharField(max_length=20)
    
    number_of_passengers = models.IntegerField(validators=[MinValueValidator(1)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    seat_numbers = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='pending')
    booking_reference = models.CharField(max_length=20, unique=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Flight Booking {self.booking_reference} - {self.flight}"


class FlightPayment(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    flight_booking = models.OneToOneField(FlightBooking, on_delete=models.CASCADE, related_name='flight_payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_method = models.CharField(max_length=50, default='credit_card')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Flight Payment {self.id} - {self.status}"


# ==================== USER / ACCOUNT MODELS ====================

class UserProfile(models.Model):
    USER_TYPE = [
        ('guest', 'Guest'),
        ('host', 'Host'),
        ('both', 'Both'),
    ]
    
    VERIFICATION_STATUS = [
        ('unverified', 'Unverified'),
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio = models.TextField(blank=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPE, default='guest')
    
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    identity_verified = models.BooleanField(default=False)
    identity_verified_at = models.DateTimeField(blank=True, null=True)
    verification_status = models.CharField(max_length=20, choices=VERIFICATION_STATUS, default='unverified')
    
    is_superhost = models.BooleanField(default=False)
    response_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage")
    response_time_minutes = models.IntegerField(default=0)
    
    booking_count = models.IntegerField(default=0)
    hosted_count = models.IntegerField(default=0)
    review_count = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    
    two_factor_enabled = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}" if self.user.first_name else self.user.username

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}" if self.user.first_name else self.user.username


class HostVerification(models.Model):
    DOCUMENT_TYPES = [
        ('id', 'Government ID'),
        ('passport', 'Passport'),
        ('drivers_license', "Driver's License"),
        ('business_license', 'Business License'),
    ]
    
    VERIFICATION_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    host = models.OneToOneField(User, on_delete=models.CASCADE, related_name='host_verification')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    document_image = models.ImageField(upload_to='verifications/')
    status = models.CharField(max_length=20, choices=VERIFICATION_STATUS, default='pending')
    rejection_reason = models.TextField(blank=True)
    
    submitted_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Verification for {self.host.username}"


class Wishlist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wishlist')
    properties = models.ManyToManyField(Property, related_name='wishlists')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Wishlist of {self.user.username}"


class WishlistPriceAlert(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_price_alerts')
    property = models.ForeignKey(Property, on_delete=models.CASCADE)
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    notification_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Price alert for {self.property.title}"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    thread = models.ForeignKey('MessageThread', on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')
    property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')
    
    subject = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"


class MessageThread(models.Model):
    """Conversation thread between two users"""
    user1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='message_threads_as_user1')
    user2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='message_threads_as_user2')
    property_obj = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user1', 'user2')

    def __str__(self):
        return f"Thread between {self.user1.username} and {self.user2.username}"

    @property
    def unread_count(self):
        return self.messages.filter(is_read=False).exclude(sender=self.user1).count()


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('booking', 'Booking Update'),
        ('message', 'New Message'),
        ('review', 'New Review'),
        ('price_alert', 'Price Alert'),
        ('host_response', 'Host Responded'),
        ('payment', 'Payment Confirmation'),
        ('system', 'System Notice'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    
    title = models.CharField(max_length=255)
    description = models.TextField()
    
    related_booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True)
    related_property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True)
    related_message = models.ForeignKey(Message, on_delete=models.SET_NULL, null=True, blank=True)
    
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"


class ReferralProgram(models.Model):
    referrer = models.OneToOneField(User, on_delete=models.CASCADE, related_name='referral_program')
    referral_code = models.CharField(max_length=20, unique=True)
    
    total_referrals = models.IntegerField(default=0)
    completed_referrals = models.IntegerField(default=0)
    total_credits = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Referral Program for {self.referrer.username}"


class ReferralCode(models.Model):
    referrer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='referral_codes')
    referee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='referred_by', null=True, blank=True)
    
    code = models.CharField(max_length=20, unique=True)
    discount_percentage = models.IntegerField(default=10)
    
    is_used = models.BooleanField(default=False)
    used_at = models.DateTimeField(blank=True, null=True)
    
    valid_from = models.DateField()
    valid_to = models.DateField()
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Referral Code: {self.code}"


class SupportTicket(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets')
    title = models.CharField(max_length=255)
    description = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True)
    property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True)
    
    resolution_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Ticket {self.id} - {self.title}"
