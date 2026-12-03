from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Hotel, Amenity, Booking, HotelRating, HotelRoom, RoomBooking
from hotels.serializers import (HotelSerializer, AmenitySerializer, BookingSerializer,
            HotelRatingSerializer, HotelRoomSerializer, RoomBookingSerializer)
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models.signals import post_save, pre_save 
from django.dispatch import receiver
from rest_framework.decorators import api_view, action
from django.shortcuts import get_object_or_404
from datetime import date
from django.utils import timezone
from utility.methods import get_available_rooms

# Create your views here.
class AdminHotelAPI(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        query_set = Hotel.objects.all()
        serializer = HotelSerializer(query_set, many=True)
        return Response(serializer.data)

    def post(self, request):
        query_set = request.data
        serializer = HotelSerializer(data=query_set)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

    def put(self, request):
        query_set = request.data
        serializer = HotelSerializer(data=query_set)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=400)

    def patch(self, request):
        query_set = request.data
        if query_set.get('id') is None:
            return Response({"error": "ID is required for patching."}, status=400)
        hotel = Hotel.objects.filter(id=query_set['id']).first()
        if hotel is None:
            return Response({"error": "Hotel not found."}, status=404)
        serializer = HotelSerializer(hotel, data=query_set, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=400)
    
    def delete(self, request):
        query_set = request.data
        if query_set.get('id') is None:
            return Response({"error": "ID is required for deletion."}, status=400)
        hotel = Hotel.objects.filter(id=query_set['id']).first()
        if hotel is None:
            return Response({"error": "Hotel not found."}, status=404)
        hotel.delete()
        return Response({"message": "Hotel deleted successfully."}, status=200)
    

class AdminAmenityAPI(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    def get(self, request):
        query_set = Amenity.objects.all()
        serializer = AmenitySerializer(query_set, many=True)
        return Response({"message": "Amenities fetched", "data": serializer.data, "status": True}, status=200)

    def post(self, request):
        data = request.data
        serializer = AmenitySerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Amenities created successfully", "data": serializer.data, "status": True}, status=201)
        return Response({"message": "Amenities creation failed", "data": serializer.errors, "status": False}, status=400)

    def put(self, request):
        data = request.data
        if data.get('id') is None:
            return Response({"error": "ID is required for updating."}, status=400)
        amenity = Amenity.objects.filter(id=data['id']).first()
        if amenity is None:
            return Response({"error": "Amenity not found."}, status=404)
        serializer = AmenitySerializer(amenity, data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=400)

    def patch(self, request):
        data = request.data
        if data.get('id') is None:
            return Response({"error": "ID is required for patching."}, status=400)
        amenity = Amenity.objects.filter(id=data['id']).first()
        if amenity is None:
            return Response({"error": "Amenity not found."}, status=404)
        serializer = AmenitySerializer(amenity, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=400)

    def delete(self, request):
        data = request.data
        if data.get('id') is None:
            return Response({"error": "ID is required for deletion."}, status=400)
        amenity = Amenity.objects.filter(id=data['id']).first()
        if amenity is None:
            return Response({"error": "Amenity not found."}, status=404)
        amenity.delete()
        return Response({"message": "Amenity deleted successfully."}, status=200)
    

# Member Views:

class hotelAPI(APIView):
    def get(self, request):
        query_set = Hotel.objects.all()
        state = request.GET.get("state")
        price = request.GET.get("price")
        price_filter = request.GET.get("price_filter", "gte")
        _range = request.GET.get("range")
        cities = request.GET.get("cities")

        if state:
            query_set = query_set.filter(state__icontains=state)
        if price:
            if price_filter == 'gte':
                query_set = query_set.filter(price__gte=price)
            elif price_filter =='lte':
                query_set = query_set.filter(price__lte=price)
        if cities:
            cities_list = cities.split(",")
            query_set = query_set.filter(city__in=cities_list)
        if _range:
            _range = _range.split(",")
            if len(_range) == 2:
                query_set = query_set.filter(price__gte=int(_range[0]), price__lte=int(_range[1]))
        
        serializer = HotelSerializer(query_set, many=True)
        return Response({"message": "Hotels fetched","count": query_set.count(), 
                         "data": serializer.data}, status=200)

    
class bookingAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query_set = Booking.objects.all()
        serializer = BookingSerializer(query_set, many=True)
        return Response({"Data": serializer.data}, status=200)

    def post(self, request):
        user = request.user
        data = request.data
        print(user, data)
        data['user'] = user.id
        data['username'] = user.first_name
        print(data)

        bookingSerializer = BookingSerializer(data=data) 
        if bookingSerializer.is_valid():
            bookingSerializer.save()

            return Response({"message": "Booking created successfully."}, status=201)
    
        return Response({"message": "Booking failed", "errors": bookingSerializer.errors}, status=400)
    

class HotelRatingAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query_set = HotelRating.objects.all()
        query_set = query_set.filter(is_abusive = False)
        serializer = HotelRatingSerializer(query_set, many=True)
        return Response({"message": "Hotel Rating Records", "data": serializer.data}, status=200)
    
    def post(self, request):
        data = request.data
        data['name'] = request.user.first_name
        serializer = HotelRatingSerializer(data = data)
        if serializer.is_valid():
            print(request.user.id, self.request.user, request.user)
            serializer.save(user=request.user)
            return Response({"message": "Hotel Rating created successfully", "data": serializer.data}, status=201)
        return Response({"message":"Hotel Rating Creation Failed", "errors": serializer.errors}, status=400)

@receiver(pre_save, sender=HotelRating)
def pre_save_hotel_booking(sender, instance, **kwargs):
    print("This is a pre-save signal for HotelRating. ")

@receiver(post_save, sender=HotelRating)
def post_save_hotel_booking(sender, instance, created, **kwargs):
    if created:
        characters = instance.review.split(" ")
        for character in characters:
            if character.lower() in ['bad', 'poor', 'terrible', 'awful', 'horrible']:
                instance.is_abusive = True
                break
        
        if instance.is_abusive:
            instance.is_published = False
        else:
            instance.is_published = True
        
        instance.save()
        
        print("Cleaned Hotel Rating Updated")


class HotelRoomAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query_set = HotelRoom.objects.all()
        hotel = request.GET.get('hotel')

        if hotel:
            query_set = query_set.filter(hotel=hotel)

        serializer = HotelRoomSerializer(query_set, many=True)
        return Response({"data": serializer.data}, status=200)
    
    def post(self, request):
        data = request.data
        serializer = HotelRoomSerializer(data = data)
        if serializer.is_valid():
            serializer.save()
            return Response({"data": serializer.data}, status=200)

        return Response({"error": serializer.errors}, status=400)
    
    def patch(self, request):
        data = request.data
        hotelRoom = HotelRoom.objects.filter(id=data['id'])
        if hotelRoom is None:
            return Response({"error": "HotelRoom is empty"}, status=400)
        serializer = HotelRoomSerializer(data = data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"data": serializer.data}, status=200)

        return Response({"error": serializer.errors}, status=400)
    
    def put(self, request):
        data = request.data
        hotelRoom = HotelRoom.objects.filter(id=data['id'])
        if hotelRoom is None:
            return Response({"error": "HotelRoom is empty"}, status=400)
        serializer = HotelRoomSerializer(data = data)
        if serializer.is_valid():
            serializer.save()
            return Response({"data": serializer.data}, status=200)

        return Response({"error": serializer.errors}, status=400)
    
    def delete(self, request):
        data = request.data
        hotelRoom = HotelRoom.objects.filter(id=data['id'])
        if hotelRoom is None:
            return Response({"error": "HotelRoom is empty"}, status=400)
        hotelRoom.delete()
        return Response({"message": "HotelRoom deleted successfully"}, status=200)
    

class RoomBookingAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = RoomBookingSerializer(data=request.data)
        print(serializer)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response({"data": serializer.data}, status=200)

        return Response({"errors": serializer.errors}, status=400)
    

@api_view(['GET'])
def room_availability(request, hotel_id):
    hotel = get_object_or_404(Hotel, pk=hotel_id)
    print("Hotel: ", hotel)

    try: 
        check_in = date.fromisoformat(
            request.query_params.get('check_in', '')
        )

        check_out = date.fromisoformat(
            request.query_params.get('check_out', '')
        )
    except ValueError:
        return Response({
            "error": "Provide valid check-in and check-out dates. "
        })
    
    print(check_in, check_out, timezone.localdate())
    
    if check_in < timezone.localdate() or check_out <= check_in:
        return Response({
            "error": "Invalid Booking date"
        }, status=400)
    
    rooms = HotelRoom.objects.filter(hotel=hotel)

    print("Rooms: ", rooms)

    data = []

    for room in rooms:
        print(room)
        data.append({
            "id": room.pk,
            "room_type": room.room_type,
            "total_rooms": room.total_rooms,
            "available_rooms": get_available_rooms(
                room, check_in, check_out
            ),
            "price": str(room.price)
        })

    return Response(data)


# Concepts
# ********** Mixins *************
from rest_framework import mixins, generics

class AmenityMixin(mixins.ListModelMixin, generics.GenericAPIView):
    queryset = Amenity.objects.all()
    serializer_class = AmenitySerializer

    # args and kwargs? Passing extra parameter
    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)
    
    # To apply a filter to get: 
    # override the get_query() method and modify it. 

# ***** Concreate API View *********
class AmenityAPI_Concrete(generics.ListAPIView, generics.CreateAPIView):
    queryset = Amenity.objects.all()
    serializer_class = AmenitySerializer

    # This handles both the mixin + generics together. 

# ***** ViewSet **********
from rest_framework import viewsets

class AmenityAPI_Viewsets(viewsets.ModelViewSet):
    queryset = Amenity.objects.all()
    serializer_class = AmenitySerializer

    # Handles all the CRUD Operations. 
    # as_view() can't be used in URLS. Must use Routers. 
 
    # Cancel
    @action(detail=False, methods=['post'])
    def cancel_amenity(self, request, pk):
        data = request.data
        amenity = Amenity.objects.filter(id = data.get('id'))
        # amenity.is_cancel = True   , assume is_cancel is available. 
        amenity.save()
        return Response({"message": "Amenity deleted successfully."}, status=200)


from utility.permissions import IsManager

# Real App Logic: 
# Custom Permission
class Amenity_CustomPermission(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsManager]

    queryset = Amenity.objects.all()
    serializer_class = AmenitySerializer

    def list(self, request, *args, **kwargs):
        query_set = self.get_queryset()
        serializer = self.get_serializer(query_set, many=True)
        return Response({"count": query_set.count(), "message": "Amenities fetched successfully", 
                         "data": serializer.data})

    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
