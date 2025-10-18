from django.db import models

# Create your models here.
class Rooms(models.Model):
    capacity = models.IntegerField()
    room = (
        ("Private Room","Private Room"),
        ("Conference Room","Conference Room"),
        ("Shared Desk", "Shared Desk"),
    )
    room_type = models.CharField(max_length=100,choices=room , default=room)
    # booking_time = models.DateTimeField()

    def __str__(self):
        id = f"{self.id}"
        return id
    

class Users(models.Model):
    ROLES = (
        ('admin', 'Admin'),
        ('user', 'User'),
    )
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLES, default='user')

    
    def __str__(self):
        name = f"{self.name}"
        return name
    
class Teams(models.Model):
    # id = models.IntegerField(primary_key=True,auto_created=True)
    name = models.CharField(max_length=100)
    members = models.ManyToManyField(Users ,related_name="teams")

    # def __str__(self):
    #     return self.id

    @property
    def member_count(self):
        return self.members.count()
    


class Bookings(models.Model):
    room_id = models.ForeignKey(Rooms,on_delete=models.CASCADE)
    slot_time = (
        ("08:00 - 12:00", "08:00 - 12:00"),
        ("12:00 - 16:00", "12:00 - 16:00"),
        ("16:00 - 20:00", "16:00 - 20:00"),
    )
    slot = models.CharField(max_length=100 , choices=slot_time , default=slot_time)
    timestamp = models.DateTimeField(auto_now_add=True)
    user_reference = models.ForeignKey(Users, on_delete=models.CASCADE, null=True, blank= True)
    team_reference = models.ForeignKey('Teams', on_delete=models.CASCADE, null=True, blank= True)

    num_people = models.IntegerField(default=1)  
    # seats_assigned = models.CharField(max_length=200, blank=True)

    def __str__(self):
        room = f"{self.room_id}"
        return room
    

