from django.db.models import Sum
from datetime import timedelta
from hotels.models import RoomBooking

def get_available_rooms(hotel_room, check_in, check_out):
    
    bookings = RoomBooking.objects.filter(
        hotelRoom=hotel_room, status=RoomBooking.BookingStatus.CONFIRMED,
        check_in_date__lte=check_out, check_out_date__gte=check_in
    )

    available_rooms = hotel_room.total_rooms
    current_date = check_in

    while current_date < check_out: 
        booked_rooms = bookings.filter(
            check_in_date__lt=current_date, check_out_date__gte=current_date
        ).aggregate(
            total = Sum('room_count')
        )['total'] or 0

        available_rooms = min(
            available_rooms, hotel_room.total_rooms - booked_rooms
        )

        current_date += timedelta(days=1)

    return max(0, available_rooms)