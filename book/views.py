from django.shortcuts import render

# Create your views here.
from .models import *
from django.http import  HttpResponse , JsonResponse 
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import random
from django.core.exceptions import ObjectDoesNotExist , ValidationError
from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

@api_view(['POST'])
@csrf_exempt
def register(request):
    if request.method == "POST":
        data = JSONParser().parse(request)
        name = data.get("name")
        age = data.get("age")
        gender = data.get("gender")



        if name or age or gender is None:
            return JsonResponse({"message":"Fill The Required Fields"})
        
        try:
            user = Users.objects.create(name=name , age=age, gender=gender)
            return JsonResponse({"message":"User Created Succesfully"})
        
        except Exception as e:
            return JsonResponse({"error":e})
        
from django.db.models import Sum

booking_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'room_id': openapi.Schema(type=openapi.TYPE_INTEGER, description='Room ID to book'),
        'slot': openapi.Schema(type=openapi.TYPE_STRING, description='Slot to book'),
        'user_id': openapi.Schema(type=openapi.TYPE_INTEGER, description='User ID (for normal user)'),
        'team_id': openapi.Schema(type=openapi.TYPE_INTEGER, description='Team ID (for conference room)'),
        'num_people': openapi.Schema(type=openapi.TYPE_INTEGER, description='Number of people booking')
    },
    required=['room_id', 'slot']  # optional: you can make user_id/team_id conditional
)

@swagger_auto_schema(method='post', request_body=booking_schema)
@api_view(['POST','GET'])
@csrf_exempt
def book_room(request):
    if request.method == "POST":
        data = JSONParser().parse(request)
        room_id = data.get("room_id")
        slot = data.get("slot")
        user_id = data.get("user_id")
        team_id = data.get("team_id")

        try:
            room = Rooms.objects.get(id=room_id)
        except Rooms.DoesNotExist:
            return JsonResponse({"error": "Room does not exist"})

        user = None
        team = None

        # If user_id provided → individual booking
        if user_id:
            try:
                user = Users.objects.get(id=user_id)
            except Users.DoesNotExist:
                return JsonResponse({"error": "User not found"})

        # If team_id provided → team booking
        if team_id:
            try:
                team = Teams.objects.get(id=team_id)
            except Teams.DoesNotExist:
                return JsonResponse({"error": "Team not found"})

        today = timezone.now().date()

        # Validate slot choice
        valid_slots = [choice[0] for choice in Bookings.slot_time]
        if slot not in valid_slots:
            return JsonResponse({"error": "Invalid slot choice"})

        # ----- CAPACITY & OCCUPANCY LOGIC -----
        existing_sum = Bookings.objects.filter(
            room_id=room,
            slot=slot,
            timestamp__date=today
        ).aggregate(total=Sum('num_people'))['total'] or 0

        num_people = 1  # default

        if team:
            num_people = team.members.count()
        elif user:
            # children under 10 don’t occupy seat
            if user.age < 10:
                num_people = 0
            else:
                num_people = 1

        remaining_capacity = room.capacity - existing_sum

        # Prevent overbooking
        if remaining_capacity < num_people:
            return JsonResponse({
                "error": f"{room.room_type} has only {remaining_capacity} seats left for this slot."
            })

        # ----- ROOM TYPE RULES -----
        if room.room_type == "Private Room":
            if Bookings.objects.filter(room_id=room, slot=slot, timestamp__date=today).exists():
                return JsonResponse({"error": "Private Room already booked for this slot today."})

        elif room.room_type == "Conference Room":
            if not team:
                return JsonResponse({"error": "Conference Room must be booked by a team."})

        elif room.room_type == "Shared Desk":
            # allow partial fills
            if existing_sum + num_people > room.capacity:
                return JsonResponse({"error": "Shared desk fully occupied for this slot."})

        # ----- CREATE BOOKING -----
        while True:
            num = random.randrange(10000000, 99999999)
            if not Bookings.objects.filter(id=num).exists():
                booking = Bookings.objects.create(
                    id=num,
                    room_id=room,
                    slot=slot,
                    user_reference=user,
                    team_reference=team,
                    num_people=num_people
                )
                break

        return JsonResponse({
            "message": "Booking created successfully",
            "booking_id": booking.id,
            "room_type": room.room_type,
            "slot": booking.slot,
            "user": user.name if user else None,
            "team": team.name if team else None,
            "timestamp": booking.timestamp,
            "num_people": num_people
        })

        
        
    elif request.method == "GET":
        try:
            # Fetch all bookings with related room and user to avoid extra queries
            bookings = Bookings.objects.select_related('room_id', 'user_reference').order_by('-timestamp')

            paginator = PageNumberPagination()
            paginator.page_size = 10  # default per page
            result_page = paginator.paginate_queryset(bookings, request)
            print("111111")

            data = [
                {
                    "booking_id": b.id,
                    "room_type": b.room_id.room_type if b.room_id else None,
                    "slot": b.slot,
                    "user_id": b.user_reference.id if b.user_reference else None,
                    "user_name": b.user_reference.name if b.user_reference else None,
                    "timestamp": b.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                } for b in result_page
            ]

            return paginator.get_paginated_response(data)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

# Define request body schema
cancel_booking_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'user_id': openapi.Schema(type=openapi.TYPE_INTEGER, description='ID of the user cancelling the booking')
    },
    required=['user_id']
)

@swagger_auto_schema(method='post', request_body=cancel_booking_schema)
@api_view(['POST'])
@csrf_exempt
def cancel_booking(request,booking_id):
    if request.method == "POST":
        
        try:
            user_id = request.data.get("user_id")  # pass user_id in POST body
            user = Users.objects.get(id=user_id)
        except Users.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

        try:
            booking = Bookings.objects.get(id=booking_id)
        except Bookings.DoesNotExist:
            return Response({"error": "Booking ID not found"}, status=404)

        # Role-based access
        if user.role != 'admin' and booking.user_reference != user:
            return Response({"error": "Not authorized to cancel this booking"}, status=403)

        booking.delete()
        return Response({"message": "Booking cancelled successfully"})
        


@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'user_id',
            openapi.IN_QUERY,
            description="ID of the user making the request",
            type=openapi.TYPE_INTEGER,
            required=True
        )
    ]
)
@api_view(['GET'])
@csrf_exempt
def check_availability(request, id):
    user_id = request.GET.get("user_id")  # pass user_id as query param
    try:
        user = Users.objects.get(id=user_id)
    except Users.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    try:
        room = Rooms.objects.get(id=id)
        capacity = room.capacity
        all_slots = [slot[0] for slot in Bookings.slot_time]
        today = timezone.now().date()
        slot_data = []

        for slot in all_slots:
            # If admin, consider all bookings; else consider only other users’ bookings if needed
            booked_qs = Bookings.objects.filter(
                room_id=room,
                slot=slot,
                timestamp__date=today
            )
            
            # Example: normal users only see remaining excluding their own booking
            if user.role != "admin":
                booked_qs = booked_qs.exclude(user_reference=user)
            
            booked = booked_qs.aggregate(total=models.Sum('num_people'))['total'] or 0
            remaining = max(capacity - booked, 0)
            status = "Available" if remaining > 0 else "Full"

            slot_data.append({
                "slot": slot,
                "capacity": capacity,
                "booked": booked,
                "remaining": remaining,
                "status": status
            })

        return Response({
            "room_id": room.room_type,
            "slots": slot_data
        })

    except Rooms.DoesNotExist:
        return Response({"error": "Room not found"}, status=404)
    except Exception as e:
        return Response({"error": str(e)}, status=500)
