from django.db import models
from utility.models import BaseModel
from django.contrib.auth.models import User

class Amenity(BaseModel):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

# Create your models here.
class Hotel(BaseModel):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    country = models.CharField(max_length=50)
    zip_code = models.CharField(max_length=20)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True, null=True)
    image = models.ImageField(upload_to='hotel_images/', blank=True, null=True)
    amenities = models.ManyToManyField(Amenity, related_name='hotels', blank=True)

    def __str__(self):
        return f"Hotel: {self.name} | City: {self.city}"

class Booking(BaseModel):
    user = models.ForeignKey(User, default=1, on_delete=models.CASCADE, related_name='bookings')
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='bookings')
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    number_of_guests = models.PositiveIntegerField()
    total_price = models.DecimalField(default=0, max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Booking for {self.user.first_name} at {self.hotel.name}"

class HotelRating(BaseModel):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Assuming a simple user representation
    rating = models.DecimalField(max_digits=3, decimal_places=2)
    review = models.TextField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    is_abusive = models.BooleanField(default=False)

    def __str__(self):
        return f"Rating for {self.hotel.name} by {self.user}"


class HotelRoom(BaseModel):
    class RoomType(models.TextChoices):
        LUXURY= 'luxury', 'Luxury'
        DELUXE= 'deluxe', 'Deluxe'
        STANDARD= 'standard', 'Standard'

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="hotelRoom")
    room_type = models.CharField(max_length=20, choices=RoomType.choices)
    total_rooms = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['hotel', 'room_type'],
                name='unique_hotel_room_type'
            )
        ]
    
    def __str__(self):
        return f"{self.hotel.name} - {self.room_type}"
    
class RoomBooking(models.Model):
    class BookingStatus(models.TextChoices):
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="room_bookings")
    hotelRoom = models.ForeignKey(HotelRoom, on_delete=models.PROTECT, related_name="bookings")
    room_count = models.PositiveIntegerField()
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    number_of_guests = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=BookingStatus.choices, default=BookingStatus.CONFIRMED)

    def __str__(self):
        return f"{self.user} - {self.hotelRoom}"
    

class UserRole(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='user_role')
    role_name = models.CharField(max_length=20, choices=(('MANAGER', 'Manager'), ('EMPLOYEE', 'Employee'), ('ADMIN', 'Admin'), ('HELPER', 'Helper')), default='EMPLOYEE')

    def __str__(self):
        return f"{self.user} - {self.role_name}"
    
