from rest_framework import serializers
from .models import Event, Reservation
from django.utils import timezone

class EventSerializer(serializers.ModelSerializer):
    """
    Serializer for the Event model.
    Includes a calculated field `reservations_count` to show the number of confirmed reservations.
    """
    class Meta:
        model = Event
        fields = ['id', 'title', 'venue', 'date', 'total_seats', 'available_seats',
        'status', 'created_at', 'reservations_count']
    
    reservations_count = serializers.SerializerMethodField()    

    def get_reservations_count(self, obj):
        """Returns the total number of confirmed reservations for the event."""
        return obj.reservations.filter(status=Reservation.StatusChoices.CONFIRMED).count()
    
    def validate(self, data):
        """
        Custom validation for Event:
        - Ensures available seats do not exceed total seats.
        - Checks for uniqueness of the event title upon creation.
        """
        if data.get('available_seats', 0) > data.get('total_seats', 0): 
            raise serializers.ValidationError('available_seats cannot exceed total_seats.')
        
        # Only enforce unique title for event creation, not update.
        # On update, allow the event to retain its current title.
        event_name = data.get('title')
        if event_name:
            qs = Event.objects.filter(title=event_name)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(f'event with name {event_name} already exists')

        return data


class ReservationSerializer(serializers.ModelSerializer):
    """
    Serializer for the Reservation model.
    Handles booking logic and updates event availability upon successful reservation.
    """
    class Meta:
        model = Reservation
        fields = ['id', 'event', 'attendee_name', 'attendee_email', 'seats_reserved', 'status', 'created_at']
        read_only_fields = [ 'status''created_at']

    def validate_seats_reserved(self, value):
        if value < 1:
            raise serializers.ValidationError('Must reserve at least 1 seat.')
        
        return value

    def validate(self, data):
        """
        Validates event capacity and status:
        - Cannot reserve for non-upcoming/ongoing events.
        - Cannot reserve more seats than currently available.
        """
        event = data.get('event')
        if event.status not in (Event.StatusChoices.UPCOMING, Event.StatusChoices.ONGOING):
            raise serializers.ValidationError(f'Cannot reserve seats for a {event.status} event.')
        
        if data.get('seats_reserved', 0) > event.available_seats:
            raise serializers.ValidationError(f'Only {event.available_seats} seat(s) available.')
        
        return data
    
    def create(self, validated_data):
        """
        Creates a reservation and deducts the reserved seats from the event's availability.
        """
        event = validated_data.get('event')
        event.available_seats -= validated_data.get('seats_reserved')
        event.save()

        return Reservation.objects.create(**validated_data)
        