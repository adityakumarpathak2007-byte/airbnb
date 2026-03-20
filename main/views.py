from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
import random
import string

from main.models import (
    Property, Review, PropertyImage,
    Booking, Payment, Invoice,
    Flight, FlightBooking, FlightPayment,
    UserProfile, Wishlist, MessageThread, Message, Notification,
    HostVerification, SupportTicket,
)
from main.forms import (
    PropertyForm, ReviewForm, BookingForm,
    FlightSearchForm, FlightBookingForm,
    UserRegistrationForm, UserProfileForm, UserUpdateForm,
    HostVerificationForm, SupportTicketForm,
)


# ==================== PROPERTY / CORE VIEWS ====================

class HomeView(View):
    def get(self, request):
        properties = Property.objects.filter(is_active=True)[:6]
        context = {
            'properties': properties,
            'featured': True
        }
        return render(request, 'core/home.html', context)


class PropertyListView(ListView):
    model = Property
    template_name = 'core/property_list.html'
    context_object_name = 'properties'
    paginate_by = 12

    def get_queryset(self):
        queryset = Property.objects.filter(is_active=True)
        
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(location__icontains=search) |
                Q(city__icontains=search) |
                Q(description__icontains=search)
            )
        
        property_type = self.request.GET.get('property_type')
        if property_type:
            queryset = queryset.filter(property_type=property_type)
        
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            queryset = queryset.filter(price_per_night__gte=min_price)
        if max_price:
            queryset = queryset.filter(price_per_night__lte=max_price)
        
        bedrooms = self.request.GET.get('bedrooms')
        if bedrooms:
            queryset = queryset.filter(bedrooms__gte=bedrooms)
        
        bathrooms = self.request.GET.get('bathrooms')
        if bathrooms:
            queryset = queryset.filter(bathrooms__gte=bathrooms)
        
        meal_option = self.request.GET.get('meal_option')
        if meal_option:
            queryset = queryset.filter(meal_option=meal_option)
        
        max_guests = self.request.GET.get('max_guests')
        if max_guests:
            queryset = queryset.filter(max_guests__gte=max_guests)
        
        return queryset.order_by('-rating')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['property_types'] = Property.PROPERTY_TYPE_CHOICES
        context['meal_options'] = Property.MEAL_OPTIONS
        return context


class PropertyDetailView(DetailView):
    model = Property
    template_name = 'core/property_detail.html'
    context_object_name = 'property'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reviews'] = self.object.property_reviews.all()
        context['images'] = self.object.images.all()
        context['average_rating'] = self.object.property_reviews.aggregate(Avg('rating'))['rating__avg']
        return context


class AddPropertyView(LoginRequiredMixin, CreateView):
    model = Property
    form_class = PropertyForm
    template_name = 'core/add_property.html'
    login_url = 'login'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, 'Property added successfully!')
        return response

    def get_success_url(self):
        return f'/property/{self.object.id}/'


class EditPropertyView(LoginRequiredMixin, UpdateView):
    model = Property
    form_class = PropertyForm
    template_name = 'core/edit_property.html'
    login_url = 'login'

    def get_queryset(self):
        return Property.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Property updated successfully!')
        return response

    def get_success_url(self):
        return f'/property/{self.object.id}/'


class ReviewCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        property = get_object_or_404(Property, id=pk)
        form = ReviewForm(request.POST)
        
        if form.is_valid():
            review = form.save(commit=False)
            review.property = property
            review.reviewer = request.user
            review.save()
            
            avg_rating = property.property_reviews.aggregate(Avg('rating'))['rating__avg']
            property.rating = avg_rating
            property.reviews_count = property.property_reviews.count()
            property.save()
            
            messages.success(request, 'Review added successfully!')
        
        return redirect('property_detail', pk=pk)


def write_review(request, property_id):
    """Display form to write a review for a property"""
    property = get_object_or_404(Property, id=property_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.property = property
            review.reviewer = request.user
            review.is_verified_booking = True
            review.save()
            
            property.reviews_count = property.property_reviews.count()
            property.rating = property.average_rating
            property.save()
            
            messages.success(request, 'Review submitted successfully!')
            return redirect('property_reviews', property_id=property_id)
    else:
        form = ReviewForm()
    
    return render(request, 'core/write_review.html', {'form': form, 'property': property})


def property_reviews(request, property_id):
    """Display all reviews for a property"""
    property = get_object_or_404(Property, id=property_id)
    reviews = property.property_reviews.all()
    
    paginator = Paginator(reviews, 10)
    page_num = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_num)
    
    return render(request, 'core/property_reviews.html', {
        'property': property,
        'reviews': page_obj.object_list,
        'page_obj': page_obj,
    })


# ==================== BOOKING VIEWS ====================

class BookingCreateView(LoginRequiredMixin, CreateView):
    model = Booking
    form_class = BookingForm
    template_name = 'booking/create_booking.html'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        property_id = self.kwargs.get('property_id')
        context['property'] = get_object_or_404(Property, id=property_id)
        return context

    def form_valid(self, form):
        form.instance.guest = self.request.user
        property_id = self.kwargs.get('property_id')
        form.instance.listing_id = property_id
        
        check_in = form.cleaned_data['check_in_date']
        check_out = form.cleaned_data['check_out_date']
        property_obj = Property.objects.get(id=property_id)
        nights = (check_out - check_in).days
        form.instance.total_price = property_obj.price_per_night * nights
        
        response = super().form_valid(form)
        messages.success(self.request, 'Booking request submitted!')
        return response

    def get_success_url(self):
        return f'/booking/{self.object.id}/'


class BookingDetailView(LoginRequiredMixin, DetailView):
    model = Booking
    template_name = 'booking/booking_detail.html'
    context_object_name = 'booking'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            context['payment'] = self.object.payment
        except Payment.DoesNotExist:
            context['payment'] = None
        
        try:
            context['invoice'] = self.object.invoice
        except Invoice.DoesNotExist:
            context['invoice'] = None
        
        return context


class MyBookingsView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'booking/my_bookings.html'
    context_object_name = 'bookings'
    login_url = 'login'
    paginate_by = 10

    def get_queryset(self):
        return Booking.objects.filter(guest=self.request.user).order_by('-created_at')


class PaymentView(LoginRequiredMixin, View):
    def get(self, request, booking_id):
        booking = get_object_or_404(Booking, id=booking_id, guest=request.user)
        
        try:
            payment = booking.payment
        except Payment.DoesNotExist:
            payment = None
        
        context = {
            'booking': booking,
            'payment': payment
        }
        return render(request, 'booking/payment.html', context)

    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, id=booking_id, guest=request.user)
        
        payment, created = Payment.objects.get_or_create(
            booking=booking,
            defaults={
                'amount': booking.total_price,
                'transaction_id': f'TXN-{booking.id}-{datetime.now().timestamp()}'
            }
        )
        
        Invoice.objects.get_or_create(
            booking=booking,
            defaults={
                'subtotal': booking.total_price,
                'tax': booking.total_price * 0.05,
                'service_fee': booking.total_price * 0.1,
                'total': booking.total_price * 1.15
            }
        )
        
        payment.status = 'completed'
        payment.save()
        
        booking.status = 'confirmed'
        booking.save()
        
        messages.success(request, 'Payment successful! Your booking is confirmed.')
        return redirect('booking_detail', pk=booking.id)


# ==================== FLIGHT VIEWS ====================

class FlightSearchView(View):
    def get(self, request):
        form = FlightSearchForm()
        flights = []
        context = {'form': form, 'flights': flights}
        return render(request, 'flight/search.html', context)

    def post(self, request):
        form = FlightSearchForm(request.POST)
        flights = []
        
        if form.is_valid():
            departure = form.cleaned_data.get('departure_city')
            arrival = form.cleaned_data.get('arrival_city')
            departure_date = form.cleaned_data.get('departure_date')
            
            # Search existing flights
            flights = list(Flight.objects.filter(
                departure_city__icontains=departure,
                arrival_city__icontains=arrival,
                departure_time__date=departure_date,
                is_active=True,
                available_seats__gt=0
            ).order_by('departure_time'))
            
            # If no flights found, generate 3-4 on-the-fly
            if not flights:
                airlines = [
                    ('AI', 'Air India', 'Boeing 787'),
                    ('BA', 'British Airways', 'Airbus A380'),
                    ('UA', 'United Airlines', 'Boeing 777'),
                    ('EK', 'Emirates', 'Airbus A380'),
                    ('SQ', 'Singapore Airlines', 'Boeing 777'),
                    ('LH', 'Lufthansa', 'Airbus A350'),
                ]
                
                num_flights = random.randint(3, 4)
                selected_airlines = random.sample(airlines, min(num_flights, len(airlines)))
                
                for i, (code, name, aircraft) in enumerate(selected_airlines):
                    dep_hour = random.choice([6, 8, 10, 12, 14, 16, 18, 20])
                    dep_minute = random.choice([0, 15, 30, 45])
                    dep_time = datetime.combine(
                        departure_date,
                        datetime.min.time().replace(hour=dep_hour, minute=dep_minute)
                    )
                    duration = random.uniform(2, 12)
                    arr_time = dep_time + timedelta(hours=duration)
                    
                    flight_num = f'{code}{random.randint(100, 999)}'
                    # Avoid duplicate flight numbers
                    while Flight.objects.filter(flight_number=flight_num).exists():
                        flight_num = f'{code}{random.randint(100, 999)}'
                    
                    flight = Flight.objects.create(
                        flight_number=flight_num,
                        airline_code=code,
                        airline_name=name,
                        aircraft_type=aircraft,
                        departure_city=departure.title(),
                        arrival_city=arrival.title(),
                        departure_time=dep_time,
                        arrival_time=arr_time,
                        total_seats=random.choice([180, 250, 300]),
                        available_seats=random.randint(20, 150),
                        base_price=Decimal(str(random.randint(150, 800))),
                        cabin_class=random.choice(['economy', 'business', 'first']),
                        status='scheduled',
                        is_active=True,
                    )
                    flights.append(flight)
        
        context = {'form': form, 'flights': flights}
        return render(request, 'flight/search.html', context)


class FlightDetailView(DetailView):
    model = Flight
    template_name = 'flight/flight_detail.html'
    context_object_name = 'flight'


class FlightBookingCreateView(LoginRequiredMixin, CreateView):
    model = FlightBooking
    form_class = FlightBookingForm
    template_name = 'flight/book_flight.html'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        flight_id = self.kwargs.get('flight_id')
        context['flight'] = get_object_or_404(Flight, id=flight_id)
        return context

    def form_valid(self, form):
        form.instance.passenger = self.request.user
        flight_id = self.kwargs.get('flight_id')
        form.instance.flight_id = flight_id
        
        flight = Flight.objects.get(id=flight_id)
        num_passengers = form.cleaned_data['number_of_passengers']
        
        form.instance.total_price = flight.base_price * num_passengers
        form.instance.booking_reference = self.generate_booking_reference()
        
        if flight.available_seats < num_passengers:
            form.add_error(None, 'Not enough seats available')
            return self.form_invalid(form)
        
        response = super().form_valid(form)
        
        flight.available_seats -= num_passengers
        flight.save()
        
        messages.success(self.request, 'Flight booked successfully!')
        return response

    def get_success_url(self):
        return f'/flight/booking/{self.object.id}/'

    @staticmethod
    def generate_booking_reference():
        return 'FB' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


class FlightBookingDetailView(LoginRequiredMixin, DetailView):
    model = FlightBooking
    template_name = 'flight/booking_detail.html'
    context_object_name = 'flight_booking'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            context['payment'] = self.object.flight_payment
        except FlightPayment.DoesNotExist:
            context['payment'] = None
        return context


class MyFlightBookingsView(LoginRequiredMixin, ListView):
    model = FlightBooking
    template_name = 'flight/my_bookings.html'
    context_object_name = 'bookings'
    login_url = 'login'
    paginate_by = 10

    def get_queryset(self):
        return FlightBooking.objects.filter(passenger=self.request.user).order_by('-created_at')


class FlightPaymentView(LoginRequiredMixin, View):
    def get(self, request, booking_id):
        flight_booking = get_object_or_404(FlightBooking, id=booking_id, passenger=request.user)
        
        try:
            payment = flight_booking.flight_payment
        except FlightPayment.DoesNotExist:
            payment = None
        
        context = {
            'flight_booking': flight_booking,
            'payment': payment
        }
        return render(request, 'flight/payment.html', context)

    def post(self, request, booking_id):
        flight_booking = get_object_or_404(FlightBooking, id=booking_id, passenger=request.user)
        
        payment, created = FlightPayment.objects.get_or_create(
            flight_booking=flight_booking,
            defaults={
                'amount': flight_booking.total_price,
                'transaction_id': f'FP-{flight_booking.id}-{datetime.now().timestamp()}'
            }
        )
        
        payment.status = 'completed'
        payment.save()
        
        flight_booking.status = 'confirmed'
        flight_booking.save()
        
        messages.success(request, 'Flight payment successful!')
        return redirect('flight_booking_detail', pk=flight_booking.id)


# ==================== ACCOUNT VIEWS ====================

class RegisterView(View):
    def get(self, request):
        form = UserRegistrationForm()
        return render(request, 'accounts/register.html', {'form': form})

    def post(self, request):
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
        return render(request, 'accounts/register.html', {'form': form})


class LoginView(View):
    def get(self, request):
        return render(request, 'accounts/login.html')

    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Logged in successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'accounts/login.html')


class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.success(request, 'Logged out successfully!')
        return redirect('home')


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = UserProfile
    template_name = 'accounts/profile.html'
    context_object_name = 'profile'
    login_url = 'login'

    def get_object(self):
        return self.request.user.profile


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = UserProfile
    form_class = UserProfileForm
    template_name = 'accounts/update_profile.html'
    login_url = 'login'

    def get_object(self):
        return self.request.user.profile

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Profile updated successfully!')
        return response

    def get_success_url(self):
        return '/accounts/profile/'


class UserUpdateView(LoginRequiredMixin, View):
    def get(self, request):
        form = UserUpdateForm(instance=request.user)
        return render(request, 'accounts/update_user.html', {'form': form})

    def post(self, request):
        form = UserUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User information updated successfully!')
            return redirect('profile')
        return render(request, 'accounts/update_user.html', {'form': form})


class WishlistView(LoginRequiredMixin, View):
    def get(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        context = {'wishlist': wishlist}
        return render(request, 'accounts/wishlist.html', context)

    def post(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        property_id = request.POST.get('property_id')
        action = request.POST.get('action')
        
        if property_id:
            property_obj = get_object_or_404(Property, id=property_id)
            
            if action == 'add':
                wishlist.properties.add(property_obj)
                messages.success(request, 'Added to wishlist!')
            elif action == 'remove':
                wishlist.properties.remove(property_obj)
                messages.success(request, 'Removed from wishlist!')
        
        return redirect('wishlist')


@login_required
def user_messages(request):
    """Display user's message threads"""
    threads = MessageThread.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).order_by('-updated_at')
    
    return render(request, 'accounts/messages.html', {
        'message_threads': threads,
        'current_thread': None,
    })


@login_required
def message_detail(request, thread_id):
    """Display messages in a specific thread"""
    thread = get_object_or_404(MessageThread, id=thread_id)
    
    if request.user not in [thread.user1, thread.user2]:
        return redirect('user_messages')
    
    other_user = thread.user2 if thread.user1 == request.user else thread.user1
    
    msgs = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) |
        Q(sender=other_user, recipient=request.user)
    ).order_by('created_at')
    
    msgs.filter(is_read=False, sender=other_user).update(
        is_read=True,
        read_at=timezone.now()
    )
    
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(
                sender=request.user,
                recipient=other_user,
                content=content
            )
            return redirect('message_detail', thread_id=thread_id)
    
    return render(request, 'accounts/messages.html', {
        'current_thread': thread,
        'other_user': other_user,
        'messages': msgs,
    })


@login_required
def notifications(request):
    """Display user notifications"""
    notifs = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    paginator = Paginator(notifs, 20)
    page_num = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_num)
    
    unread_count = notifs.filter(is_read=False).count()
    
    return render(request, 'accounts/notifications.html', {
        'notifications': page_obj.object_list,
        'page_obj': page_obj,
        'unread_count': unread_count,
    })


@login_required
def host_dashboard(request):
    """Display host analytics dashboard"""
    if request.user.profile.user_type not in ['host', 'both']:
        return redirect('home')
    
    properties = Property.objects.filter(owner=request.user)
    
    total_bookings = Booking.objects.filter(
        listing__in=properties,
        status='completed'
    ).count()
    
    total_revenue = sum(
        booking.total_price 
        for booking in Booking.objects.filter(
            listing__in=properties,
            status='completed'
        )
    ) or 0
    
    recent_bookings = Booking.objects.filter(
        listing__in=properties
    ).order_by('-created_at')[:10]
    
    reviews = Review.objects.filter(property__in=properties)
    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    confirmed_count = Booking.objects.filter(
        listing__in=properties,
        status='confirmed'
    ).count()
    completed_count = Booking.objects.filter(
        listing__in=properties,
        status='completed'
    ).count()
    cancelled_count = Booking.objects.filter(
        listing__in=properties,
        status='cancelled'
    ).count()
    
    occupancy_rate = 0
    total_days = 0
    booked_days = 0
    for booking in Booking.objects.filter(listing__in=properties, status='completed'):
        nights = booking.number_of_nights
        total_days += nights
        booked_days += nights
    
    if total_days > 0:
        occupancy_rate = (booked_days / total_days * 100)
    
    return render(request, 'accounts/host_dashboard.html', {
        'total_revenue': total_revenue,
        'total_bookings': total_bookings,
        'occupancy_rate': occupancy_rate,
        'avg_rating': avg_rating,
        'total_reviews': total_reviews,
        'recent_bookings': recent_bookings,
        'host_properties': properties,
        'confirmed_count': confirmed_count,
        'completed_count': completed_count,
        'cancelled_count': cancelled_count,
        'host_profile': request.user.profile,
    })


@login_required
def host_verification(request):
    """Handle host verification process"""
    verification = HostVerification.objects.filter(host=request.user).first()
    
    if request.method == 'POST':
        form = HostVerificationForm(request.POST, request.FILES)
        if form.is_valid():
            if verification:
                verification.document_type = form.cleaned_data['document_type']
                verification.document_image = form.cleaned_data['document_image']
                verification.status = 'pending'
                verification.save()
            else:
                verification = form.save(commit=False)
                verification.host = request.user
                verification.status = 'pending'
                verification.save()
            
            messages.success(request, 'Document submitted for verification!')
            return redirect('verify_host')
    else:
        form = HostVerificationForm()
    
    return render(request, 'accounts/host_verification.html', {
        'form': form,
        'verification': verification,
        'verification_status': verification.status if verification else None,
    })


@login_required
def support_tickets(request):
    """Display user's support tickets"""
    tickets = SupportTicket.objects.filter(user=request.user).order_by('-created_at')
    open_count = tickets.filter(status='open').count()
    
    return render(request, 'accounts/support_tickets.html', {
        'support_tickets': tickets,
        'open_count': open_count,
    })


@login_required
def create_support_ticket(request):
    """Create a new support ticket"""
    if request.method == 'POST':
        form = SupportTicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            messages.success(request, f'Support ticket #{ticket.id} created successfully! We will get back to you soon.')
            return redirect('support_tickets')
    else:
        form = SupportTicketForm()
    
    return render(request, 'accounts/create_support_ticket.html', {
        'form': form,
    })


@login_required
def ticket_detail(request, ticket_id):
    """View a specific support ticket"""
    ticket = get_object_or_404(SupportTicket, id=ticket_id, user=request.user)
    
    return render(request, 'accounts/ticket_detail.html', {
        'ticket': ticket,
    })


@login_required
def mark_notifications_read(request):
    """Mark all notifications as read (AJAX endpoint)"""
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True,
            read_at=timezone.now()
        )
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=405)


@login_required
def update_ticket(request):
    """Add an update to a support ticket"""
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_id')
        update_text = request.POST.get('update')
        ticket = get_object_or_404(SupportTicket, id=ticket_id, user=request.user)
        if update_text:
            ticket.resolution_notes += f'\n[User Update] {update_text}'
            ticket.save()
            messages.success(request, 'Ticket updated successfully!')
    return redirect('support_tickets')
