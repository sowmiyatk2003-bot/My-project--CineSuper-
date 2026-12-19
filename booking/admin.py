from django.contrib import admin
from.models import User, State, City, FoodItem,Actor,Movie,Theatre,Show,MovieBooking,CabBooking,FoodOrder, FoodOrderItem,VIPBooking, Restaurant ,VIPRoom, VIPBooking,Review

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'user_type', 'phone')
    list_filter = ('user_type',)

@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'state')
    list_filter = ('state',)

@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = ['name', 'movie']
    list_filter = ['movie']

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'language', 'status', 'is_featured', 'release_date') # status add panniten
    list_filter = ('status', 'is_featured', 'language') # status filter add panniten

@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'state')
    list_filter = ('city__state', 'city')
    search_fields=('name', 'city__name')

@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ('movie', 'theatre', 'date', 'time', 'price')
    list_filter = ('date', 'theatre')

@admin.register(MovieBooking)
class MovieBookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'show', 'mobile', 'booking_time')


# FOOD ORDER ADMIN - PUDHU AH ADD PANNITEN
class FoodItemInline(admin.TabularInline): # Restaurant kulla menu add panna
    model = FoodItem
    extra = 2 # 2 empty row varum

@admin.register(Restaurant) # ITHU MUKKIYAM
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'rating', 'delivery_time')
    list_filter = ('category',)
    search_fields = ('name',)
    inlines = [FoodItemInline] # Restaurant page la ye menu add panna

@admin.register(FoodItem) # Idhu separate ah kooda varanum
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'price','image')
    list_filter = ('restaurant',)

@admin.register(VIPRoom)
class VIPRoomAdmin(admin.ModelAdmin):
    list_display = ['name','location', 'price_per_hour','capacity','rating']

@admin.register(VIPBooking)
class VIPBookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'booking_date', 'status', 'total_amount']


admin.site.register(FoodOrder)
admin.site.register(FoodOrderItem)
admin.site.register(Review)


@admin.register(CabBooking)
class CabBookingAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'pickup', 'time', 'passengers', 'fare', 'driver_name', 'driver_phone', 'car_number', 'status')
    list_filter = ('status', 'time')
    search_fields = ('name', 'phone', 'pickup')
    list_editable = ('status',)