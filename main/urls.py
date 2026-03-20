from django.contrib import admin
from django.urls import path
from django.conf.urls.static import static
from django.conf import settings

from main.views import (
    # Property / Core views
    HomeView, PropertyListView, PropertyDetailView,
    AddPropertyView, EditPropertyView, ReviewCreateView,
    write_review, property_reviews,
    # Booking views
    BookingCreateView, BookingDetailView, MyBookingsView, PaymentView,
    # Flight views
    FlightSearchView, FlightDetailView, FlightBookingCreateView,
    FlightBookingDetailView, MyFlightBookingsView, FlightPaymentView,
    # Account views
    RegisterView, LoginView, LogoutView, ProfileDetailView,
    ProfileUpdateView, UserUpdateView, WishlistView,
    user_messages, message_detail, notifications, host_dashboard,
    host_verification, support_tickets, create_support_ticket, ticket_detail,
    mark_notifications_read, update_ticket,
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Home & Properties
    path('', HomeView.as_view(), name='home'),
    path('properties/', PropertyListView.as_view(), name='property_list'),
    path('property/<int:pk>/', PropertyDetailView.as_view(), name='property_detail'),
    path('property/add/', AddPropertyView.as_view(), name='add_property'),
    path('property/<int:pk>/edit/', EditPropertyView.as_view(), name='edit_property'),
    path('property/<int:pk>/review/', ReviewCreateView.as_view(), name='add_review'),
    path('property/<int:property_id>/write-review/', write_review, name='write_review'),
    path('property/<int:property_id>/reviews/', property_reviews, name='property_reviews'),

    # Bookings
    path('booking/create/<int:property_id>/', BookingCreateView.as_view(), name='create_booking'),
    path('booking/<int:pk>/', BookingDetailView.as_view(), name='booking_detail'),
    path('booking/my-bookings/', MyBookingsView.as_view(), name='my_bookings'),
    path('booking/<int:booking_id>/payment/', PaymentView.as_view(), name='payment'),

    # Flights
    path('flight/search/', FlightSearchView.as_view(), name='flight_search'),
    path('flight/<int:pk>/', FlightDetailView.as_view(), name='flight_detail'),
    path('flight/book/<int:flight_id>/', FlightBookingCreateView.as_view(), name='book_flight'),
    path('flight/booking/<int:pk>/', FlightBookingDetailView.as_view(), name='flight_booking_detail'),
    path('flight/my-bookings/', MyFlightBookingsView.as_view(), name='my_flight_bookings'),
    path('flight/booking/<int:booking_id>/payment/', FlightPaymentView.as_view(), name='flight_payment'),

    # Accounts
    path('accounts/register/', RegisterView.as_view(), name='register'),
    path('accounts/login/', LoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('accounts/profile/', ProfileDetailView.as_view(), name='profile'),
    path('accounts/profile/update/', ProfileUpdateView.as_view(), name='update_profile'),
    path('accounts/user/update/', UserUpdateView.as_view(), name='update_user'),
    path('accounts/wishlist/', WishlistView.as_view(), name='wishlist'),
    path('accounts/messages/', user_messages, name='messages'),
    path('accounts/messages/<int:thread_id>/', message_detail, name='message_detail'),
    path('accounts/notifications/', notifications, name='notifications'),
    path('accounts/dashboard/', host_dashboard, name='host_dashboard'),
    path('accounts/verify/', host_verification, name='verify_host'),
    path('accounts/support/', support_tickets, name='support_tickets'),
    path('accounts/support/create/', create_support_ticket, name='create_support_ticket'),
    path('accounts/support/<int:ticket_id>/', ticket_detail, name='ticket_detail'),
    path('accounts/notifications/mark-read/', mark_notifications_read, name='mark_notifications_read'),
    path('accounts/support/update/', update_ticket, name='update_ticket'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
