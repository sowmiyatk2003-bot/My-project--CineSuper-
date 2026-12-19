from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
import random
import threading
from django.utils import timezone
import pytz
#from django.contrib.auth import get_user_model
#User = get_user_model()
from django.contrib.auth.decorators import login_required
from datetime import date,timedelta,datetime
from django.core.mail import send_mail
from collections import defaultdict
from django.conf import settings
from django.db.models import Sum

from .models import User,State, City,Movie,Theatre,MovieBooking,Show,VIPBooking,FoodItem, VIPRoom, CabBooking,FoodOrder, FoodOrderItem,Restaurant,Review

def home(request):
    states = State.objects.all()

    # GET parameters edukanum
    lang = request.GET.get('lang')
    genre = request.GET.get('genre')

    # DYNAMIC MOVIES
    featured_movies = Movie.objects.filter(is_featured=True)[:10] # carousel
    
    # 1. NOW SHOWING - 5 MOVIES
    now_showing = Movie.objects.all()[:10] 
    
    # 2. COMING SOON - 6 MOVIES  
    coming_soon = Movie.objects.all()[10:20]

    # 3. MAIN MOVIE GRID - IDHU NEW AH ADD PANNANUM
    movies = Movie.objects.filter(status='Now Showing') # default ah now showing
    
    # Filter apply pannu
    if lang:
        movies = movies.filter(language__icontains=lang)
    if genre:
        movies = movies.filter(genre__icontains=genre)

    cart = request.session.get('cart', {})
    cart_count = sum(item['qty'] for item in cart.values())

    request.session['user_name'] = request.session.get('user_name', 'User')

    return render(request, 'home.html', {
        'states': states,
        'featured_movies': featured_movies,
        'now_showing': now_showing,      # 5 movies
        'coming_soon': coming_soon,      # 6 movies
        'movies': movies,                # IDHU IMPORTANT - GRID KU
        'cart_count': cart_count
    })

def state_list(request):
    states = State.objects.all()
    return render(request, 'states.html', {'states': states})

def city_list(request, state_id):
    state = get_object_or_404(State, id=state_id)
    cities = state.cities.all() # related_name='cities'
    return render(request, 'cities.html', {'state': state, 'cities': cities})

def theater_list(request, city_id):
    city = get_object_or_404(City, id=city_id)
    theaters = city.theater.all() # related_name='theatres'
    return render(request, 'theaters.html', {'city': city, 'theaters': theaters})


def browse_cinemas(request):
    states = State.objects.all()
    selected_state = request.GET.get('state')
    selected_city = request.GET.get('city')

    cities = City.objects.filter(state_id=selected_state) if selected_state else []
    theaters = Theatre.objects.filter(city_id=selected_city) if selected_city else []
    
    context = {
        'states': states,
        'cities': cities,
        'theaters': theaters,
        'selected_state': int(selected_state) if selected_state else None,
        'selected_city': int(selected_city) if selected_city else None,
    }
    return render(request, 'browse_cinemas.html', context)

def movies_by_theater(request, theater_id):
    theatre = get_object_or_404(Theatre, id=theater_id)
    shows = Show.objects.filter(theatre=theatre, date__gte=date.today()).order_by('date', 'time')
    
    movies = defaultdict(list)
    for show in shows:
        movies[show.movie].append(show)
        
    return render(request, 'movies_by_theater.html', {'theatre': theatre, 'movies': dict(movies)})

# login panama irukira user id agh session la vachukuvom
def get_current_user(request):
    user_id = request.session.get('user_id')
    if user_id:
        try:
            return User.objects.get(id=user_id)
        except:
            return None
    return None
#signup
def signup(request):
    if request.method == "POST":
        name = request.POST['name']
        email = request.POST['email']
        password = request.POST['password'] # plain password dhan
        phone = request.POST['phone']
        user_type = request.POST['user_type']

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('signup')

        # IMPORTANT: password ah apdiye save panrom
        User.objects.create(name=name, email=email, password=password, phone=phone, user_type=user_type)
        messages.success(request, f"Hi {name}, Account Created Successfully! Now, please log in. 🎬")
        return redirect('login_view')

    return render(request, 'signup.html')


#login view
def login_view(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['password']
        try:
            # IMPORTANT: email and password renduayum direct ah check panrom
            user = User.objects.get(email=email, password=password) 
            request.session['user_id'] = user.id # session la vechutom
            request.session['user_name'] = user.name
            messages.success(request, f"Welcome {user.name}!")

            if user.user_type == 'seller':
                return redirect('seller_dashboard')
            else:
                return redirect('user_dashboard')
        except User.DoesNotExist:
            messages.error(request, "Invalid Email or Password")

    return render(request, 'login.html')

def logout_view(request):
    request.session.flush() # session ah clear pannidum
    messages.success(request, "Logged out successfully")
    return redirect('home')


def movie_home(request):
    lang = request.GET.get('lang')
    genre = request.GET.get('genre') # ithu new
    
    movies = Movie.objects.all().order_by('-id')
    if lang:
        movies = movies.filter(language=lang)
    if genre:
        movies = movies.filter(genre__icontains=genre) # genre la irundha
    
    movies = movies[:12]
    featured_movies = Movie.objects.filter(is_featured=True)[:5]
    return render(request, 'movie_home.html', {'movies':movies, 'featured_movies':featured_movies})

def movie_review(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    
    
    user = get_current_user(request) 
    
    if request.method == 'POST':
        if user: # user irundha dhan save aagum
            Review.objects.update_or_create(
                movie=movie, 
                user=user,  # <-- request.user illama user
                defaults={
                    'rating': int(request.POST.get('rating')),
                    'title': request.POST.get('title'),
                    'text': request.POST.get('text'),
                }
            )
            messages.success(request, "Review submitted successfully!")
            return redirect('movie_review', movie_id=movie_id)
        else:
            messages.warning(request, "Please login first")
            return redirect('login_view')

    reviews = Review.objects.filter(movie=movie).order_by('-id')
    
    context = {
        'movie': movie,
        'reviews': reviews,
        'awards': 7,
        'nominations': 174,
        'wins': 51
    }
    return render(request, 'movie_review.html', context)

def movie_details(request, id):
  
    movie = get_object_or_404(Movie, id=id)
    
    # 1. URL la irundhu date edukuren. Illana today
    date_str = request.GET.get('date')
    if date_str:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    else:
        selected_date = date.today()
    
    # 2. NEXT 7 DAYS AUTOMATIC AH GENERATE AAGUM
    today = date.today() # oru variable la pidichuko
    dates = [today + timedelta(days=i) for i in range(7)] # indha naal + 6 naal
    
    # 3. indha selected_date ku mattum shows ah filter panrom
    shows = Show.objects.filter(movie=movie, date=selected_date).order_by('time')

    reviews = movie.reviews.filter(is_approved=True).order_by('-created_at')[:3] 
    
    theatres_dict = {}
    for show in shows:
        if show.theatre not in theatres_dict:
            theatres_dict[show.theatre] = []
        theatres_dict[show.theatre].append(show)

    return render(request, 'movie_details.html', {
        'movie':movie, 
        'theatres_dict': theatres_dict,
        'dates':dates, # HTML ku 7 naal anupudhu
        'selected_date': selected_date,
        'reviews':reviews 

    })


@login_required
def add_review(request, movie_id):
    if request.method == 'POST':
        movie = get_object_or_404(Movie, id=movie_id)
        rating = request.POST.get('rating')
        text = request.POST.get('text')
        
        Review.objects.create(
            movie=movie,
            user_id=request.user.id,
            rating=rating,
            title=f"{request.user.username}'s Review", # ITHA ADD PANNU. Illana error varum
            text=text,
            is_approved=False  # TEST KU IRUKURA VARAIKUM True. LIVE KU PONA False
        )
        messages.success(request, "Thank you! Your review has been submitted. It will appear after admin approval")
    return redirect('movie_details', id=movie_id)

def seat_selection(request, show_id):
    show = get_object_or_404(Show, id=show_id)

    booked = MovieBooking.objects.filter(show=show).values_list('seats', flat=True)
    booked_seats = [s for b in booked for s in b.split(',') if s]

    rows = [
        ("A", range(1, 23)),   # 22 seats
        ("B", range(1, 22)),   # 21 seats
        ("C", range(1, 21)),   # 20 seats
        ("D", range(1, 20)),   # 19 seats
        ("E", range(1, 19)),   # 18 seats
        ("F", range(1, 18)),   # 17 seats
        ("G", range(1, 17)),   # 16 seats
        ("H", range(1, 16)),   # 15 seats
        ("I", range(1, 15)),   # 14 seats
        ("J", range(1, 14)),   # 13 seats
    ]

    return render(request, "seat_selection.html", {
        "show": show,
        "booked_seats": booked_seats,
        "rows": rows,
    })

def review_booking(request, show_id):
    user = get_current_user(request)
    if not user:
        messages.warning(request, "Please login first")
        return redirect('login_view')
    show = get_object_or_404(Show, id=show_id)

    seat_string = request.GET.get("seats", "")
    seats = seat_string.split(",") if seat_string else []

    total = show.price * len(seats)

    if request.method == 'POST':
        mobile = request.POST.get('mobile')
        email = request.POST.get('email')

        if not mobile or len(mobile)!= 10:
            messages.error(request, "10 digit mobile number ")
            return redirect(request.path + f"?seats={','.join(seats)}")

        if not email:
            messages.error(request, "Email ")
            return redirect(request.path + f"?seats={','.join(seats)}")

        # 1. BOOKING SAVE
        booking = MovieBooking.objects.create(
            user=user,
            show=show,
            seats=",".join(seats),
            mobile=mobile,
            total_amount=total + 30
        )

        # 2. CUSTOMER KU EMAIL
        customer_name = email.split('@')[0] # ex: test@gmail.com -> test
        customer_subject = f'CineSuper - Booking Confirmed #{booking.id}'
        customer_message = f'''Hi {customer_name},Your movie ticket is confirmed! 🎬
        Movie: {show.movie.title}
        Theatre: {show.theatre.name}
        Date: {show.date}
        Time: {show.time}
        Seats: {booking.seats}
        Total Paid: Rs.{booking.total_amount}

        Thank you for choosing CineSuper!
'''
        send_mail(customer_subject, customer_message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)

        # 3. SELLER KU EMAIL
        seller = show.theatre.owner # theatre owner
        if seller and seller.email:
            seller_name = seller.email.split('@')[0] # ex: seller@gmail.com -> seller
            seller_subject = f'New Booking Received - {show.movie.title}'
            seller_message = f'''Hi {seller_name},New ticket booking received! 🎟️
            Movie: {show.movie.title}
            Theatre: {show.theatre.name}
            Customer: {customer_name}
            Customer Mobile: {mobile}
            Seats: {booking.seats}
            Total Amount: Rs.{booking.total_amount}

            Please check your dashboard: http://127.0.0.1:8000/seller-dashboard/
'''
            send_mail(seller_subject, seller_message, settings.DEFAULT_FROM_EMAIL, [seller.email], fail_silently=False)

        # 4. 1 HOUR REMINDER SCHEDULE PANNUM 
        kolkata_tz=pytz.timezone('Asia/Kolkata')
        show_datetime = datetime.combine(show.date, show.time)
        show_datetime = kolkata_tz.localize(show_datetime) 
        
        reminder_time = show_datetime - timedelta(hours=1)
        now = timezone.now()
        if reminder_time > now:
            delay_seconds = (reminder_time - now).total_seconds()
            print(f"reminder scheduled for booking {booking.id} at reminder_time")
            timer = threading.Timer(delay_seconds, send_reminder_email, args=[booking.id])
            timer.daemon = True
            timer.start()
        else:
            print(f"reminder  not scheduled.reminder_time={reminder_time},now={now}")

        messages.success(request, "🎉 Booking Success! Ticket booked successfully. Check your email.")
        return redirect('home')

    context = {'show': show, 'seats': seats, 'total': total + 30}
    return render(request, 'review.html', context)


def services(request):
    return render(request,'services.html')


def vip_rooms(request): # LIST PAGE
    rooms = VIPRoom.objects.all()
    return render(request, 'vip_rooms.html', {'rooms': rooms})

def vip_room_detail(request, room_id): # DETAIL + BOOK PAGE
    room = get_object_or_404(VIPRoom, id=room_id)
    user = get_current_user(request)
    today = date.today()

    if request.method == "POST":
        if not user:
            messages.warning(request, "Please Login First")
            return redirect('login_view')
            
        booking_date = request.POST['booking_date']
        booking_time = request.POST['booking_time']
        hours = int(request.POST['hours'])
        persons = int(request.POST.get('persons', 1))
        total_price = room.price_per_hour * hours # hours ku multiply pannen

        VIPBooking.objects.create(
            user=user,
            room=room,
            booking_date=booking_date,
            booking_time=booking_time,
            hours=hours,
            persons=persons,
            total_amount=total_price, # field name total_amount
        )

        messages.success(request, "VIP Room Booked Successfully!")
        return redirect('my_orders')

    return render(request, 'vip_room_detail.html', {'room': room, 'today': today})

def user_dashboard(request):
    user = get_current_user(request)
    if not user:
        messages.warning(request, "Please login first")
        return redirect('login_view')
    if user.user_type!= 'user':
        messages.error(request, "Only User can access this page")
        return redirect('home')

    bookings = MovieBooking.objects.filter(user=user).order_by('-id')
    booking_count = bookings.count()

    return render(request, 'user_dashboard.html', {'user': user, 'bookings': bookings, 'booking_count': booking_count})
# food order

def food_order(request):
    restaurants = Restaurant.objects.all()
    return render(request,'food_order.html',{'restaurants':restaurants})

def restaurant_detail(request, rest_id):
    restaurant = get_object_or_404(Restaurant, id=rest_id)
    menu_items = restaurant.menu.all()
    return render(request, 'restaurant_detail.html', {'restaurant': restaurant, 'menu_items': menu_items})



def add_to_cart(request, item_id):
    cart = request.session.get('cart', {})
    item_id = str(item_id)
    food = get_object_or_404(FoodItem, id=item_id)
    if item_id in cart:
        cart[item_id]['qty'] += 1
    else:
        cart[item_id] = {
            'name': food.name, 
            'price': food.price, 
            'qty': 1,
            'image': food.image.url if food.image else '/static/images/default-food.jpg' # <-- idha add panu
        }
    request.session['cart'] = cart
    request.session.modified = True
    messages.success(request, f"{food.name} added to cart!")
    return redirect('restaurant_detail', rest_id=food.restaurant.id)


def cart_view(request):
    cart = request.session.get('cart', {})
    total = 0
    cart_items = []
    
    for id, item in cart.items():
        item_total = item['price'] * item['qty']
        total += item_total
        cart_items.append({
            'id': id, 
            'name': item['name'], 
            'price': item['price'], 
            'qty': item['qty'], 
            'image': item.get('image', '/static/images/default-food.jpg'),
            'item_total': item_total,
            'theatre_name': item.get('theatre_name', 'SuperCine')
        })

    cart_count = sum(item['qty'] for item in cart.values())
    
    # SEARCH + FILTER
    search_query = request.GET.get('q', '')
    filter_type = request.GET.get('filter', '') # veg, nonveg, bestseller
    
    recommended_items = FoodItem.objects.all()
    
    if search_query:
        recommended_items = recommended_items.filter(name__icontains=search_query)
    if filter_type == 'veg':
        recommended_items = recommended_items.filter(is_veg=True)
    if filter_type == 'nonveg':
        recommended_items = recommended_items.filter(is_veg=False)
    if filter_type == 'bestseller':
        recommended_items = recommended_items.filter(is_bestseller=True)
    
    recommended_items = recommended_items[:4]
    
    for item in recommended_items:
        item.cart_qty = cart.get(str(item.id), {}).get('qty', 0)
    
    return render(request, 'cart.html', {
        'cart_items': cart_items, 
        'total': total, 
        'cart_count': cart_count,
        'recommended_items': recommended_items,
        'search_query': search_query,
        'filter_type': filter_type,
    })

def update_cart(request, item_id, action):
    cart = request.session.get('cart', {})
    item_id = str(item_id)
    if item_id in cart:
        if action == 'inc': cart[item_id]['qty'] += 1
        elif action == 'dec':
            cart[item_id]['qty'] -= 1
            if cart[item_id]['qty'] <= 0: del cart[item_id]
        elif action == 'del': del cart[item_id]
    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


def checkout(request):
    user = get_current_user(request)  
    if not user:
        messages.warning(request, "Please login first")
        return redirect('login_view')
    

    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, "Your cart is empty")
        return redirect('cart')
    total = sum(item['price'] * item['qty'] for item in cart.values())

    food_order = FoodOrder.objects.create(user=user, total=total, status="Paid")

    for item_id, item in cart.items():
        food = get_object_or_404(FoodItem, id=item_id)
        FoodOrderItem.objects.create(order=food_order, food_item=food, quantity=item['qty'], price=item['price'])
    
    request.session['cart'] = {}
    request.session.modified = True
    messages.success(request, "Food Order Placed Successfully!")
    return redirect('my_orders')




def cab_search(request):
    return render(request, 'cab_search.html')

def cab_list(request):
    if request.method == 'POST':
        from_loc = request.POST.get('from_loc')
        to_loc = request.POST.get('to_loc')
        pickup_time = request.POST.get('pickup_time')
        
        distance = 29.58 
        base_fare = 756
        extra_km = 21
        
        context = {
            'from_loc': from_loc, 
            'to_loc': to_loc, 
            'pickup_time': pickup_time,
            'distance': distance,
            'base_fare': base_fare,
            'extra_km': extra_km
        }
        return render(request, 'cab_list.html', context)
    return redirect('cab_search')

def cab_booking(request):
    user = get_current_user(request)
    if not user:
        messages.warning(request, "Please login first")
        return redirect('login_view')

    # URL la irundhu data edukuren
    from_loc = request.GET.get('from')
    to_loc = request.GET.get('to')
    pickup_time = request.GET.get('time')
    car_type = request.GET.get('car')

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        pickup = request.POST.get('pickup') # hidden input la irundhu varum
        time = request.POST.get('time') # hidden input
        passengers = request.POST.get('passengers')

        if not all([name, phone, pickup, time, passengers]):
            messages.error(request, "All fields are required!")
            # error vandha kooda data thirumba anupkanum
            context = {'from_loc':from_loc, 'to_loc':to_loc, 'pickup_time':pickup_time, 'car_type':car_type, 'distance':29.58, 'base_fare':756}
            return render(request, 'cab_booking.html', context)

        drivers = [
            {"name": "Ramesh Kumar", "phone": "9876543210", "car": "TN09 AB 1234"},
            {"name": "Suresh Babu", "phone": "9876543211", "car": "TN09 CD 5678"},
            {"name": "Arjun", "phone": "9876543212", "car": "TN09 EF 9012"},
        ]
        d = random.choice(drivers)
        fare = int(passengers) * 125

        CabBooking.objects.create(
            user=user, name=name, phone=phone, pickup=pickup, time=time, 
            passengers=passengers, fare=fare,
            driver_name=d["name"], driver_phone=d["phone"], car_number=d["car"]
        )
        messages.success(request, "Cab Booked Successfully!")
        return redirect('my_orders')

    # GET request - template ku ellam anupuren
    context = {
        'from_loc': from_loc,
        'to_loc': to_loc,
        'pickup_time': pickup_time,
        'car_type': car_type,
        'distance': 29.58,
        'base_fare': 756
    }
    return render(request, 'cab_booking.html', context)


def my_orders(request):
    user=get_current_user(request)
    if not user:
        messages.warning(request,"Please login first")
        return redirect('login_view')
    context = {
        'movie_bookings': MovieBooking.objects.filter(user=user),
        'food_orders': FoodOrder.objects.filter(user=user),
        'cab_bookings': CabBooking.objects.filter(user=user),
        'vip_bookings': VIPBooking.objects.filter(user=user),
    }
    return render(request, 'my_orders.html', context)

def customer_facilities(request):
    cart = request.session.get('cart', {})
    cart_count = sum(item['qty'] for item in cart.values())
    return render(request, 'customer_facilities.html', {'cart_count': cart_count})

#contact
def contact_page(request):
    if request.method=="POST":
        name = request.POST['name']
        email = request.POST['email']
        subject = request.POST['subject']
        message = request.POST['message']
        
       
        
        messages.success(request, f"Thanks {name}! We will contact you soon.")
        return redirect('contact_page')

    return render(request, 'contact.html')


def ticket_view(request, order_id):
    user=get_current_user(request)
    if not user:
        messages.warning(request, "Please login first")
        return redirect('login_view')
    
    booking = get_object_or_404(MovieBooking, id=order_id, user=user) # user=request.user add panniten
    return render(request, 'ticket.html', {'booking': booking})

def food_track_view(request, order_id):
    order = get_object_or_404(FoodOrder, id=order_id)
    return render(request, 'food_track.html', {'order': order})

def vip_pass_view(request, order_id):
    booking = get_object_or_404(VIPBooking, id=order_id)
    return render(request, 'vip_pass.html', {'booking': booking})

def seller_dashboard(request):
    seller = get_current_user(request)
    theatres = Theatre.objects.filter(owner=seller)
    shows = Show.objects.filter(theatre__in=theatres)
    bookings = MovieBooking.objects.filter(show__in=shows)

    total_movies = shows.values('movie').distinct().count()
    total_shows = shows.count()
    total_bookings = bookings.count()
    total_revenue = bookings.aggregate(Sum('total_amount'))['total_amount__sum'] or 0 # <-- indha line
    
    return render(request, 'seller_dashboard.html', {
        'bookings': bookings,
        'total_movies': total_movies,
        'total_shows': total_shows,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
    })

def send_reminder_email(booking_id):
    """1 hour munnaadi reminder mail anupura function"""
    try:
        booking = MovieBooking.objects.get(id=booking_id)
        show = booking.show
        user_email = booking.user.email # un model la user ku email iruku
        user_name = booking.user.name
        
        # Show time ah datetime ah maathuruvom
        show_datetime = datetime.combine(show.date, show.time)
        
        subject = f'CineSuper - Your show starts in 1 hour! 🎬 #{booking.id}'
        message = f'''Hi {user_name},

Reminder! Your movie starts in 1 hour

Movie: {show.movie.title}
Theatre: {show.theatre.name}
Date: {show.date}
Time: {show.time}
Seats: {booking.seats}
Total Paid: Rs.{booking.total_amount}

To view your ticket: http://127.0.0.1:8000/ticket/{booking.id}/

Enjoy the movie!
- Team CineSuper
'''
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user_email], fail_silently=False)
        print(f"Reminder sent for booking {booking_id}")
        
    except MovieBooking.DoesNotExist:
        print(f"Booking {booking_id} not found")