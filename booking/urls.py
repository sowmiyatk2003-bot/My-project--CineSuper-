from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views  # same app la iruka views ah import panrom

urlpatterns = [
    path('', views.home, name='home'),
    

    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout_view'),

    path('food-order/', views.food_order, name='food_order'),
    path('restaurant/<int:rest_id>/', views.restaurant_detail, name='restaurant_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<int:item_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    
    path('cab/', views.cab_search, name='cab_search'),
    path('cab-list/', views.cab_list, name='cab_list'), 
    path('cab-booking/', views.cab_booking, name='cab_booking'),


    path('states/', views.state_list, name='state_list'),
    path('cities/<int:state_id>/', views.city_list, name='city_list'),
    path('theaters/<int:city_id>/', views.theater_list, name='theater_list'),
    path('movies/<int:theater_id>/', views.movies_by_theater, name='movies_by_theater'),

    path('movie/review/<int:movie_id>/', views.movie_review, name='movie_review'),
    path('movies/', views.movie_home, name='movie_home'),
    path('movie/<int:movie_id>/review/', views.add_review, name='add_review'),
    path('movie/<int:id>/', views.movie_details, name='movie_details'),
    path('seat/<int:show_id>/', views.seat_selection, name='seat_selection'),
    path('book/<int:show_id>/', views.seat_selection, name='seat_selection'),
    path('review/<int:show_id>/', views.review_booking, name='review_booking'),

    path('services/', views.services, name='services'),
    

    path('vip-rooms/', views.vip_rooms, name='vip_rooms'),
    path('vip-room/<int:room_id>/', views.vip_room_detail, name='vip_room_detail'),

    
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('seller-dashboard/', views.seller_dashboard, name='seller_dashboard'),

    path('customer-facilities/', views.customer_facilities, name='customer_facilities'),
    path('contact/', views.contact_page, name='contact_page'),

    path('ticket/<int:order_id>/', views.ticket_view, name='ticket'),
    path('food-track/<int:order_id>/', views.food_track_view, name='food_track_view'),
    path('vip-pass/<int:order_id>/', views.vip_pass_view, name='vip_pass_view'),
    path('browse-cinemas/', views.browse_cinemas, name='browse_cinemas'),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)