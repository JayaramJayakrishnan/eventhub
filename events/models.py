from django.db import models
from enum import Enum

# Create your models here.

class Event(models.Model):
    """
    Represents an event in the system.
    Tracks venue, date, capacity, and current status.
    """
    class StatusChoices(models.TextChoices):
        """Choices for the current status of an event."""
        UPCOMING = "upcoming"
        ONGOING = "ongoing"
        COMPLETED = "completed"
        CANCELLED = "cancelled"
    
    title = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    date = models.DateField()
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.UPCOMING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} at {self.venue}"
    
    class Meta:
        ordering = ['-date']


class Reservation(models.Model):
    """
    Represents a ticket reservation for a specific event.
    Keeps track of attendee details and the number of seats booked.
    """
    class StatusChoices(models.TextChoices):
        """Choices for the reservation status."""
        CONFIRMED = "confirmed"
        CANCELLED = "cancelled"
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='reservations')
    attendee_name = models.CharField(max_length=200)
    attendee_email = models.EmailField()
    seats_reserved = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.attendee_name} - {self.event.title} ({self.seats_reserved} seats)"

    class Meta:
        ordering = ['-created_at']
    