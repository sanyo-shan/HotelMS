from .models import Hotel, Amenity, Booking, HotelRating, HotelRoom, RoomBooking
from django.contrib.auth.models import User
from rest_framework import serializers
from django.utils import timezone
from django.db import transaction
from utility.methods import get_available_rooms

class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ['id', 'name']

    def validate_name(self, value):
        if Amenity.objects.filter(name=value).exists():
            raise serializers.ValidationError("Amenity with this name already exists.")
        return value

class HotelSerializer(serializers.ModelSerializer):
    amenities = AmenitySerializer(many=True, read_only=True) # Nested serializer for amenities
    # Why? Because it allows us to include the details of related amenities when serializing a hotel instance.
    amenities_data = serializers.PrimaryKeyRelatedField(queryset=Amenity.objects.all(), many=True, write_only=True, source='amenities')
    # Why? Because it allows us to accept a list of amenity IDs when creating or updating a hotel instance, and it will automatically handle the relationship.

    # what does the source=amenities mean? 
    # before validation: amenities_data = [1,2]
    # after validation: amenities = {{id: 1, "AmenityName": "Swimming Pool"}, ... }

    
    class Meta:
        model = Hotel
        fields = '__all__'

    # Note: Above PrimaryKeyRelatedField operates like the function below. 
    # def validate_amenities_data(self, value):
    #     for v in value:
    #         if not Amenity.objects.filter(id=v.id).exists():
    #             raise serializers.ValidationError(f"Amenities with id {v.id} does not exist")
    #     if not value:
    #         raise serializers.ValidationError(f"Atleast one amenity must be provided.")

    def validate_state(self, value):
        if not value.isalpha():
            raise serializers.ValidationError("State must contain only alphabetic characters.")
        return value
    
    def create(self, validated_data):
        amenities_data = validated_data.pop('amenities', [])
        hotel = Hotel.objects.create(**validated_data)
        for amenity_data in amenities_data:
            hotel.amenities.add(amenity_data)
        
        return hotel
    
class BookingSerializer(serializers.ModelSerializer):

    class Meta:
        model = Booking
        fields = ['id', 'user', 'hotel', 'check_in_date', 'check_out_date', 'number_of_guests']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['hotel'] = HotelSerializer(instance.hotel).data
        data.pop('user')
        return data

    def validate(self, data):
        if data['check_in_date'] >= data['check_out_date']:
            raise serializers.ValidationError("Check-out date must be greater than check-in date")
        
        if Booking.objects.filter(hotel=data['hotel'],
            check_in_date__lte=data['check_out_date'], check_out_date__gte=data['check_in_date']).exists():
            raise serializers.ValidationError("The hotel is already booked for the selected date")
        # How is this working? 

        return data
    
class HotelRatingSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = HotelRating
        fields = ['rating', 'review', 'user', 'hotel']
        read_only_fields = ['user']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['hotel'] = HotelSerializer(instance.hotel).data['name']
        print("**********")
        print("Instance: ", instance, "Hotel: ", instance.hotel)
        print(instance.user)
        print(instance.user.id)
        print(User.objects.filter(id=instance.user.id).values())
        data['user'] = User.objects.filter(id=instance.user.id).first().username

        print("User: ", data['user'])
        return data
    
class HotelRoomSerializer(serializers.ModelSerializer):

    class Meta:
        model = HotelRoom
        fields = "__all__"
        validators = []

    # Confusing validate method.
    def validate(self, data):
        hotel = data.get('hotel')
        room_type = data.get('room_type')
        available_rooms = data.get('available_rooms')
        total_rooms = data.get('total_rooms')

        # used for 'PATCH' -> http:localhost/hotelRoom/1/
        #   when { "total_rooms": 10 } is sent, no hotel and room_type is available. it gets from instance. 
        if self.instance:
            hotel = data.get('hotel', self.instance.hotel)
            room_type = data.get('room_type', self.instance.room_type)

        query_set = HotelRoom.objects.filter(
            hotel=hotel, room_type = room_type
        )

        # excludes the respective data from the query_set otherwise ValidationError occurs.
        if self.instance:
            query_set = query_set.exclude(pk=self.instance.pk)

        if query_set.exists():
            raise serializers.ValidationError(
                "This room type already exists for this hotel."
            )
        
        return data
        # Alternate Method: 
        # UniqueTogetherValidator 


# Most difficult logic ever written by me. (AI)
class RoomBookingSerializer(serializers.ModelSerializer):

    class Meta: 
        model = RoomBooking
        fields = '__all__'
        read_only_fields = [
            'user', 'price', 'status'
        ]
    
    def validate(self, attrs):

        check_in = attrs['check_in_date']
        check_out = attrs['check_out_date']
        room_count = attrs['room_count']

        if check_in < timezone.localdate():
            raise serializers.ValidationError(
                "Check-in cannot be in the past."
            )
        
        if check_out <= check_in:
            raise serializers.ValidationError(
                "Check-out must be after check-in"
            )
        
        if room_count <= 0:
            raise serializers.ValidationError(
                "Room Count must be greater than zero"
            )
        
        return attrs
    
    @transaction.atomic
    def create(self, validated_data):

        hotel_room = HotelRoom.objects.select_for_update().get(
            pk=validated_data['hotelRoom'].pk
        )
        check_in = validated_data['check_in_date']
        check_out = validated_data['check_out_date']
        room_count = validated_data['room_count']

        available_rooms = get_available_rooms(
            hotel_room, check_in, check_out
        )

        if room_count > available_rooms:
            raise serializers.ValidationError(
                f"Only {available_rooms} rooms are available. "
            )
        
        nights = (check_out - check_in).days

        validated_data['price'] = nights * room_count * hotel_room.price

        return RoomBooking.objects.create(**validated_data)
    
    