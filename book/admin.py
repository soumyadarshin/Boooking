from django.contrib import admin

# Register your models here.
from .models import *

@admin.register(Rooms)
class Room(admin.ModelAdmin):
    list_display = ["id","capacity","room_type",]


@admin.register(Users)
class User(admin.ModelAdmin):
    list_display = ["name","age","gender","role"]


@admin.register(Teams)
class Teams(admin.ModelAdmin):
    list_display = ["id","name"]


@admin.register(Bookings)
class Booking(admin.ModelAdmin):
    list_display = ["id", "room_id","slot","timestamp","user_reference","team_reference", "num_people"]