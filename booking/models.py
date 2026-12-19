from django.db import models

import random

class User(models.Model):  # Custom User
    USER_TYPE_CHOICES = (
        ('user', 'User'),
        ('seller', 'Seller'), # Theater Owner
    )
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='user')
    
    # Seller ku mattum use aagum
    theater_name = models.CharField(max_length=200, blank=True, null=True)
    theater_address = models.TextField(blank=True, null=True)
    theater_city = models.ForeignKey('City', on_delete=models.SET_NULL, blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.user_type}"

#state
class State(models.Model):
    name=models.CharField(max_length=100,unique=True)
    def __str__(self): 
        return self.name
    
#city
class City(models.Model):
    state=models.ForeignKey(State, on_delete=models.CASCADE,related_name='cities')
    name=models.CharField(max_length=100)
    class Meta: unique_together=('state','name')
    def __str__(self): 
        return f"{self.name}, {self.state.name}"
    

class Movie(models.Model):
    STATUS_CHOICES = (
        ('now_showing', 'Now Showing'),
        ('coming_soon', 'Coming Soon'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    poster = models.ImageField(upload_to='movies/') # 12 image
    banner = models.ImageField(upload_to='banners/') # carousel bg
    language = models.CharField(max_length=100, default='Tamil')
    genre = models.CharField(max_length=100)
    duration = models.CharField(max_length=20, default='2h 30m')
    rating_text = models.CharField(max_length=10, default='UA13+')
    trailer_url = models.URLField(blank=True, null=True)
    is_featured = models.BooleanField(default=False) # first 5 carousel ku
    release_date = models.DateField(default='2026-01-01')

    status=models.CharField(max_length=20, choices=STATUS_CHOICES, default='coming_soon')

    director = models.CharField(max_length=100, blank=True, null=True)
    producer = models.CharField(max_length=100, blank=True, null=True)
    music = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self): return self.title


class Actor(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='actors/')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='actors')
    
    def __str__(self): return self.name

class Theatre(models.Model):
    name = models.CharField(max_length=200)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='theater')
   
    address = models.TextField()
    image=models.ImageField(upload_to='theaters/',blank=True,null=True)
    owner=models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type':'seller'},null=True,blank=True)

    @property
    def state(self):
        return self.city.state.name
    
    def __str__(self): 
        return self.name

class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='shows')
    theatre = models.ForeignKey(Theatre, on_delete=models.CASCADE, related_name='shows')
    date = models.DateField()
    time = models.TimeField()
    price = models.IntegerField(default=180)

class MovieBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    show = models.ForeignKey(Show, on_delete=models.CASCADE)
    seats = models.CharField(max_length=200) # "A1,A2"
    mobile = models.CharField(max_length=10)
    total_amount = models.IntegerField()
    booking_time = models.DateTimeField(auto_now_add=True)

class Restaurant(models.Model):
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='restaurants/')
    category = models.CharField(max_length=100, default="South Indian")
    rating = models.FloatField(default=4.2)
    price_for_one = models.IntegerField(default=150)
    delivery_time = models.IntegerField(default=30)
    address = models.CharField(max_length=255, default="Chennai")
    offer = models.CharField(max_length=50, blank=True, null=True)
    is_promoted = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class FoodItem(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="menu",null=True,blank=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="Delicious food")
    price = models.IntegerField()
    image = models.ImageField(upload_to='food/', blank=True, null=True)
    category = models.CharField(max_length=50, default="Main Course")

    is_veg = models.BooleanField(default=True) 
    is_bestseller = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class FoodOrder(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total = models.IntegerField(default=0)
    status = models.CharField(max_length=20, default="Paid")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.name}"

class FoodOrderItem(models.Model):
    order = models.ForeignKey(FoodOrder, on_delete=models.CASCADE, related_name="items")
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price = models.IntegerField()

    def item_total(self):
        return self.price * self.quantity
    


    


#cab booking

class CabBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True) # YAR booking nu
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    pickup = models.CharField(max_length=200)
    time = models.DateTimeField()
    passengers = models.IntegerField(default=1)
    fare = models.IntegerField(default=250)
    status = models.CharField(max_length=20, default="Booked")
    
    # FAKE DRIVER DETAILS
    driver_name = models.CharField(max_length=100, blank=True, null=True)
    driver_phone = models.CharField(max_length=10, blank=True, null=True)
    car_number = models.CharField(max_length=15, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs): # SAVE PANNA APPO DRIVER AUTO ASSIGN AAGUM
        if not self.driver_name:
            drivers = [
                {"name": "Ramesh Kumar", "phone": "9876543210", "car": "TN09 AB 1234"},
                {"name": "Suresh Babu", "phone": "9876543211", "car": "TN09 CD 5678"},
                {"name": "Arjun", "phone": "9876543212", "car": "TN09 EF 9012"},
            ]
            d = random.choice(drivers)
            self.driver_name = d["name"]
            self.driver_phone = d["phone"]
            self.car_number = d["car"]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.pickup}"
    

#vip room
class VIPRoom(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type':'seller'}, null=True, blank=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=200, default="Chennai")
    price_per_hour = models.IntegerField()
    capacity = models.IntegerField()
    rating = models.FloatField(default=4.5)
    total_reviews = models.IntegerField(default=0)
    image1 = models.ImageField(upload_to='vip/', blank=True, null=True)
    image2 = models.ImageField(upload_to='vip/', blank=True, null=True)
    image3 = models.ImageField(upload_to='vip/', blank=True, null=True)
    image4 = models.ImageField(upload_to='vip/', blank=True, null=True)
    
    
    has_wifi = models.BooleanField(default=True)
    has_parking = models.BooleanField(default=True)
    has_ac = models.BooleanField(default=True)
    has_tv = models.BooleanField(default=True)

    def __str__(self): 
        return self.name

class VIPBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(VIPRoom, on_delete=models.CASCADE)
    booking_date = models.DateField()
    booking_time = models.TimeField()
    hours = models.IntegerField(default=1)
    persons = models.IntegerField(default=1)
    total_amount = models.IntegerField()
    status = models.CharField(max_length=20, default="Booked")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.room.name}"


class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews') # <-- Show -> Movie
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=5)
    title = models.CharField(max_length=100)
    text = models.TextField()  
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved=models.BooleanField(default=False)

    class Meta:
        unique_together = ('movie', 'user') # oru aalu oru movie ku 1 review