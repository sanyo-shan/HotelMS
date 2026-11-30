from django.urls import path
from .views import (AdminHotelAPI, AdminAmenityAPI, bookingAPI, hotelAPI, HotelRatingAPI,
                    HotelRoomAPI)

urlpatterns = [
    path('admin/hotels/', AdminHotelAPI.as_view(), name='admin_hotel_api'),
    path('admin/amenities/', AdminAmenityAPI.as_view(), name='admin_amenity_api'),
    path('hotels/', hotelAPI.as_view(), name='hotel_api'),
    path('booking/', bookingAPI.as_view(), name='booking_api'),
    path('hotelRating/', HotelRatingAPI.as_view(), name='hotelRating_api'),
    path('hotelRoom/', HotelRoomAPI.as_view(), name='hotel_room_api')
]

