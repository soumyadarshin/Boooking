from django.test import TestCase , Client

# Create your tests here.
from django.urls import reverse
from rest_framework.test import APIClient
from .models import Rooms, Users, Bookings , Teams
from django.utils import timezone
import json

class BookingAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.room = Rooms.objects.create(room_type="Conference Room", capacity=5)
        self.user = Users.objects.create(name="John", age=28, gender="Male")
        self.team = Teams.objects.create(name="Team Alpha")  # saved automatically
        self.team.members.set([self.user])  # ✅ safer than add() here


    def test_book_room(self):
        url = reverse("book_room")
        data = {
            "room_id": self.room.id,
            "slot": "08:00 - 12:00",
            "team_id": self.team.id,  # ✅ team required for Conference Room
            "num_people": 3
        }

        response = self.client.post(url, data, content_type="application/json")
        response_json = json.loads(response.content)

        self.assertEqual(response.status_code, 200)
        self.assertIn("message", response_json)
        self.assertIn("booking_id", response_json)

    def test_check_availability(self):
        url = reverse("check_availability", args=[self.room.id])
        response = self.client.get(url, {"user_id": self.user.id})  # pass user_id here
        response_json = json.loads(response.content)

        self.assertIn("room_id", response_json)
        self.assertIn("slots", response_json)
        self.assertIsInstance(response_json["slots"], list)

        # Optional: check first slot data
        first_slot = response_json["slots"][0]
        self.assertIn("remaining", first_slot)
        self.assertIn("status", first_slot)
