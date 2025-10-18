Room Booking System
A Django-based Room Booking API that allows users to book rooms, check availability, and cancel
bookings. Supports role-based access, team-based booking for conference rooms, and slot
management. Can run locally with SQLite or inside Docker.


Table of Contents
• Assumptions
• Project Setup
• Docker Setup
• Database
• API Endpoints
• Usage Examples
• Swagger/OpenAPI
• Implementation Details
• Pagination & Role-Based Access


Assumptions
1. Rooms Types:
2. Private Room → 1 person only
3. Conference Room → Team booking only
4. Shared Desk → 1–4 people, sequential fill, partial availability allowed
5. Users:
6. Have roles: admin or user .
7. Only admin can cancel bookings of other users.
8. Children under 10 cannot occupy seats.
9. Slot system:
10. Predefined slots: 08:00-12:00 , 12:00-16:00 , 16:00-20:00 .
11. Double booking within the same slot is blocked for the same room.
12. SQLite is used as the default database.


Project Setup (Local, SQLite)
1. Clone the repository:
1git clone <repo-url>
cd booking
1. Create a virtual environment:
python -m venv env
source env/bin/activate# Linux/macOS
env\Scripts\activate# Windows
1. Install dependencies:
pip install -r requirements.txt
1. Apply migrations:
python manage.py migrate
1. Create a superuser:
python manage.py createsuperuser
1. Run the development server:
python manage.py runserver
• Access the app: http://localhost:8000/
• Admin panel: http://localhost:8000/admin/


Docker Setup 
1. Ensure Docker is installed and your user can access Docker:
docker ps
1. Build and run containers:(use Sudo)
docker-compose build 
docker-compose up
1. Run migrations inside container:
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
• App accessible at: http://localhost:8000/


Database
Models:
• Users: name , age , gender , role ( admin / user )
• Rooms: room_type , capacity
• Teams: name , members (Many-to-Many with Users)
• Bookings: room_id , slot , num_people , timestamp , user_reference ,
team_reference


API Endpoints
EndpointMethodDescription
/api/v1/bookings/POSTBook a room (requires room_id, slot, user_id or
team_id, num_people)
POSTCancel a booking (user_id required in body, admin
can cancel any booking)
GETCheck availability of a room by ID, shows all slots with
remaining capacity
GETSwagger/OpenAPI documentation for testing
endpoints
/api/v1/cancel/
<booking_id>/
/api/v1/rooms/available/
<id>/
/swagger/


Usage Examples
1️⃣ Book a Room (POST)
Request:
POST /api/v1/bookings/
Content-Type: application/json
{
"room_id": 2,
"slot": "08:00 - 12:00",
"user_id": 1,
"team_id": 1,
"num_people": 3
}

Response (Success):
{
"message": "Booking created successfully",
"booking_id": 43521760,
"room_type": "Conference Room",
"slot": "08:00 - 12:00",
"user": "John",
"timestamp": "2025-10-18 10:30:00"
}


2️⃣ Check Room Availability (GET)
Request:
GET /api/v1/rooms/available/2/

Response:
{
"room_id": "Conference Room",
"slots": [
{
"slot": "08:00 - 12:00",
"capacity": 5,
"booked": 2,
"remaining": 3,
"status": "Available"
},
{
"slot": "12:00 - 16:00",
"capacity": 5,
"booked": 5,
"remaining": 0,
"status": "Full"
}
]
}


3️⃣ Cancel a Booking (POST)
Request:
POST /api/v1/cancel/43521760/
Content-Type: application/json
{
"user_id": 1
}

Response (Success):
{
"message": "Booking cancelled successfully"
}

Response (Not authorized):
{
"error": "Not authorized to cancel this booking"
}


Swagger/OpenAPI
• Access: http://localhost:8000/swagger/
• Shows all APIs with POST body parameters and GET responses.
• Can be used to test bookings, cancellations, and availability.


Implementation Details
1. Role-based access:
2. admin → cancel any booking
3. user → cancel only their own bookings
4. Slot management:
5. Predefined slots in the Bookings model
6. Availability calculated as: remaining = capacity - sum(booked_people_in_slot)
7. Team booking:
58. Only Conference Room requires team_id
9. Shared Desk and Private Room can be booked individually
10. Booking validation:
11. Prevents double booking in same slot
12. Enforces room capacity
13. Partial fills allowed for Shared Desk
14. Pagination (Optional for GET bookings):
15. Can be added with PageNumberPagination from Django REST Framework for large lists