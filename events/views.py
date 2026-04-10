from rest_framework.decorators import action
from django.db import transaction
from django.db.models import query
from django.views.generic import detail
from rest_framework.response import Response
from rest_framework import viewsets, status

from .serializers import EventSerializer, ReservationSerializer
from .models import Event, Reservation


class EventViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows events to be viewed or edited.
    Supports filtering by 'status' and 'venue' via query parameters.
    """
    serializer_class = EventSerializer

    def get_queryset(self):
        query_set = Event.objects.all()
        status_param = self.request.query_params.get('status')
        venue_param = self.request.query_params.get('venue')

        if status_param:
            query_set = query_set.filter(status=status_param)

        if venue_param:
            query_set = query_set.filter(venue=venue_param)

        return query_set


class ReservationViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows reservations to be viewed or edited.
    Supports filtering by 'event_id' via query parameters.
    Includes a custom action to cancel a reservation.
    """
    serializer_class = ReservationSerializer

    def get_queryset(self):
        query_set = Reservation.objects.all()
        event_id = self.request.query_params.get('event_id')

        if event_id:
            query_set = query_set.filter(event__id=event_id)
        
        return query_set
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        Custom action to cancel an existing reservation.
        Reverts the reservation status and adds the reserved seats back to the event's availability.
        Uses atomic transaction to ensure data integrity.
        """
        reservation = self.get_object()
        
        with transaction.atomic():
            if reservation.status == Reservation.StatusChoices.CANCELLED:
                return Response({'error': 'Already cancelled'}, status=status.HTTP_400_BAD_REQUEST)
            
            reservation.event.available_seats += reservation.seats_reserved
            reservation.event.save()

            reservation.status = Reservation.StatusChoices.CANCELLED
            reservation.save()

            return Response(self.get_serializer(reservation).data)
