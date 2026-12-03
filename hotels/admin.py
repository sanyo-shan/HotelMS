from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Amenity)
admin.site.register(Hotel)
admin.site.register(Booking)
admin.site.register(HotelRating)
admin.site.register(UserRole)