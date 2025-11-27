from django.db import models
from django.contrib.auth.models import User


class Train(models.Model):
    train_number = models.CharField(max_length=20)
    name = models.CharField(max_length=120)
    source = models.CharField(max_length=80)
    destination = models.CharField(max_length=80)
    departure_time = models.CharField(max_length=10)  
    arrival_time = models.CharField(max_length=10)    
    total_seats = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.train_number} - {self.name}"


class Booking(models.Model):
    STATUS_CHOICES = (
        ('CONFIRMED', 'CONFIRMED'),
        ('CANCELLED', 'CANCELLED'),
    )

    PAYMENT_STATUS_CHOICES = (
        ('SUCCESS', 'SUCCESS'),
        ('FAILED', 'FAILED'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    train = models.ForeignKey(Train, on_delete=models.CASCADE)
    journey_date = models.CharField(max_length=10)   
    class_type = models.CharField(max_length=20)    
    quota = models.CharField(max_length=20)          
    passengers_json = models.TextField()             
    total_fare = models.FloatField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='CONFIRMED',
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='SUCCESS',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking {self.id} - {self.user.username}"
