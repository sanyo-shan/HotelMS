from django.urls import path
from .views import (AdminHotelAPI, AdminAmenityAPI, bookingAPI, hotelAPI, HotelRatingAPI,
                    HotelRoomAPI, room_availability, RoomBookingAPI, AmenityMixin,
                    AmenityAPI_Concrete, AmenityAPI_Viewsets, Amenity_CustomPermission)

from rest_framework import routers

router = routers.SimpleRouter()
router.register(r'amenity', AmenityAPI_Viewsets)
router.register(r'amenity-custom', Amenity_CustomPermission, basename='amenity-custom')

urlpatterns = [
    path('admin/hotels/', AdminHotelAPI.as_view(), name='admin_hotel_api'),
    path('admin/amenities/', AdminAmenityAPI.as_view(), name='admin_amenity_api'),
    path('hotels/', hotelAPI.as_view(), name='hotel_api'),
    path('booking/', bookingAPI.as_view(), name='booking_api'),
    path('hotelRating/', HotelRatingAPI.as_view(), name='hotelRating_api'),
    path('hotelRoom/', HotelRoomAPI.as_view(), name='hotel_room_api'),
    path('available-rooms/<int:hotel_id>/', room_availability, name='available_rooms'),
    path('room-booking/', RoomBookingAPI.as_view(), name='room_booking'),

    path('amenity-mixin/', AmenityMixin.as_view(), name='amenity-mixin'),  # converts class to function
    path('amenity-apiView/', AmenityAPI_Concrete.as_view(), name='amenity-concrete')
]

urlpatterns += router.urls