from django.contrib import admin
from main.models import (
    Property, Review, PropertyImage, ReviewImage, HostReview, DynamicPricing,
    Booking, Payment, Invoice, CancellationPolicy, Refund,
    Flight, FlightBooking, FlightPayment,
    UserProfile, Wishlist, HostVerification, Message, MessageThread,
    Notification, WishlistPriceAlert, ReferralProgram, ReferralCode,
    SupportTicket,
)


# ==================== PROPERTY ADMIN ====================

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'city', 'price_per_night', 'bedrooms', 'rating', 'is_active')
    list_filter = ('property_type', 'is_active', 'meal_option', 'city')
    search_fields = ('title', 'location', 'city')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('property', 'reviewer', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('property__title', 'reviewer__username')

@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ('property', 'uploaded_at')
    list_filter = ('property', 'uploaded_at')

@admin.register(ReviewImage)
class ReviewImageAdmin(admin.ModelAdmin):
    list_display = ('review', 'uploaded_at')
    list_filter = ('review', 'uploaded_at')

@admin.register(HostReview)
class HostReviewAdmin(admin.ModelAdmin):
    list_display = ('host', 'reviewer', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('host__username', 'reviewer__username')

@admin.register(DynamicPricing)
class DynamicPricingAdmin(admin.ModelAdmin):
    list_display = ('property', 'start_date', 'end_date', 'price_multiplier')
    list_filter = ('property', 'start_date', 'end_date')
    search_fields = ('property__title',)


# ==================== BOOKING ADMIN ====================

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'listing', 'guest', 'check_in_date', 'check_out_date', 'status', 'total_price')
    list_filter = ('status', 'created_at', 'listing')
    search_fields = ('property__title', 'guest__username')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'amount', 'status', 'transaction_id')
    list_filter = ('status', 'created_at', 'payment_method')
    search_fields = ('transaction_id', 'booking__id')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'subtotal', 'tax', 'service_fee', 'total')
    search_fields = ('booking__id',)
    readonly_fields = ('created_at',)

@admin.register(CancellationPolicy)
class CancellationPolicyAdmin(admin.ModelAdmin):
    list_display = ('property', 'policy_type', 'refund_percentage')
    list_filter = ('policy_type',)
    search_fields = ('property__title',)

@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ('booking', 'amount', 'status', 'requested_at')
    list_filter = ('status', 'requested_at')
    search_fields = ('booking__id',)


# ==================== FLIGHT ADMIN ====================

@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ('flight_number', 'airline_name', 'departure_city', 'arrival_city', 'departure_time', 'available_seats', 'base_price', 'status')
    list_filter = ('status', 'cabin_class', 'departure_time', 'airline_name')
    search_fields = ('flight_number', 'airline_name')
    readonly_fields = ('created_at',)

@admin.register(FlightBooking)
class FlightBookingAdmin(admin.ModelAdmin):
    list_display = ('booking_reference', 'flight', 'passenger', 'number_of_passengers', 'status', 'total_price')
    list_filter = ('status', 'created_at', 'flight')
    search_fields = ('booking_reference', 'passenger__username', 'flight__flight_number')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(FlightPayment)
class FlightPaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'flight_booking', 'amount', 'status', 'transaction_id')
    list_filter = ('status', 'created_at', 'payment_method')
    search_fields = ('transaction_id', 'flight_booking__booking_reference')
    readonly_fields = ('created_at', 'updated_at')


# ==================== ACCOUNT ADMIN ====================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'identity_verified', 'created_at')
    list_filter = ('user_type', 'identity_verified', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_property_count')
    search_fields = ('user__username',)

    def get_property_count(self, obj):
        return obj.properties.count()
    get_property_count.short_description = 'Total Properties'

@admin.register(HostVerification)
class HostVerificationAdmin(admin.ModelAdmin):
    list_display = ('host', 'status', 'document_type', 'submitted_at')
    list_filter = ('status', 'document_type', 'submitted_at')
    search_fields = ('host__username',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('sender__username', 'recipient__username')

@admin.register(MessageThread)
class MessageThreadAdmin(admin.ModelAdmin):
    list_display = ('get_users', 'updated_at')
    search_fields = ('user1__username', 'user2__username')
    
    def get_users(self, obj):
        return f"{obj.user1.username} <-> {obj.user2.username}"
    get_users.short_description = 'Users'

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username',)

@admin.register(WishlistPriceAlert)
class WishlistPriceAlertAdmin(admin.ModelAdmin):
    list_display = ('user', 'property', 'target_price', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'property__title')

@admin.register(ReferralProgram)
class ReferralProgramAdmin(admin.ModelAdmin):
    list_display = ('referrer', 'total_referrals', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('referrer__username',)

@admin.register(ReferralCode)
class ReferralCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'referrer', 'is_used', 'created_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('code', 'referrer__username')

@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'status', 'priority', 'created_at')
    list_filter = ('status', 'priority', 'created_at')
    search_fields = ('user__username', 'title')
