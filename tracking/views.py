from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
import googlemaps
from django.conf import settings

from tracking.models import Tracking
from tracking.serializers import TrackingSerializer
from logistics.models import PickupRequest, Driver
from accounts.permissions import IsDriver


class TrackingViewSet(viewsets.ModelViewSet):
    serializer_class = TrackingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Tracking.objects.all()
        elif self.request.user.role == 'driver':
            return Tracking.objects.filter(driver__user=self.request.user)
        elif self.request.user.role == 'customer':
            return Tracking.objects.filter(pickup_request__customer__user=self.request.user)
        return Tracking.objects.none()
    
    @action(detail=False, methods=['post'], permission_classes=[IsDriver])
    def update_location(self, request):
        """Driver sends GPS location update every 30 seconds"""
        driver = get_object_or_404(Driver, user=request.user)
        
        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')
        speed = request.data.get('speed')
        accuracy = request.data.get('accuracy')
        
        if not latitude or not longitude:
            return Response(
                {'error': 'latitude and longitude are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get active pickup for this driver
        active_pickup = PickupRequest.objects.filter(
            assigned_driver=driver,
            status__in=['assigned', 'picked_up', 'in_transit']
        ).first()
        
        if not active_pickup:
            return Response(
                {'error': 'No active pickup assigned'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create tracking record
        tracking = Tracking.objects.create(
            pickup_request=active_pickup,
            driver=driver,
            latitude=latitude,
            longitude=longitude,
            speed=speed,
            accuracy=accuracy
        )
        
        # Update driver status
        driver.current_status = 'on_delivery'
        driver.save()
        
        return Response(
            TrackingSerializer(tracking).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['get'])
    def active_drivers(self, request):
        """Get all active driver locations for polling"""
        # Get all drivers with active deliveries in last 10 minutes
        ten_minutes_ago = timezone.now() - timedelta(minutes=10)
        
        # Get latest tracking for each driver (SQLite compatible)
        active_trackings = Tracking.objects.filter(
            timestamp__gte=ten_minutes_ago,
            driver__current_status='on_delivery'
        ).order_by('driver', '-timestamp')
        
        # Remove duplicates by keeping only latest per driver
        seen_drivers = set()
        unique_trackings = []
        for tracking in active_trackings:
            if tracking.driver_id not in seen_drivers:
                seen_drivers.add(tracking.driver_id)
                unique_trackings.append(tracking)
        
        serializer = self.get_serializer(unique_trackings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def pickup_tracking(self, request):
        """Get tracking data for a specific pickup with ETA"""
        pickup_id = request.query_params.get('pickup_id')
        
        if not pickup_id:
            return Response(
                {'error': 'pickup_id query parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pickup = get_object_or_404(PickupRequest, id=pickup_id)
        
        if not pickup.assigned_driver:
            return Response(
                {'error': 'No driver assigned yet'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get latest tracking
        latest_tracking = Tracking.objects.filter(
            pickup_request=pickup
        ).order_by('-timestamp').first()
        
        if not latest_tracking:
            return Response(
                {'error': 'No tracking data yet'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate ETA using Google Maps API
        eta_minutes = None
        try:
            if settings.GOOGLE_MAPS_API_KEY:
                gmaps = googlemaps.Client(key=settings.GOOGLE_MAPS_API_KEY)
                
                origin = f"{latest_tracking.latitude},{latest_tracking.longitude}"
                destination = f"{pickup.recipient_address}"
                
                result = gmaps.distance_matrix(origin, destination)
                
                if result['status'] == 'OK' and result['rows'][0]['elements'][0]['status'] == 'OK':
                    duration_seconds = result['rows'][0]['elements'][0]['duration']['value']
                    eta_minutes = duration_seconds // 60
        except Exception as e:
            print(f"Error calculating ETA: {str(e)}")
        
        return Response({
            'tracking': TrackingSerializer(latest_tracking).data,
            'driver': {
                'id': pickup.assigned_driver.id,
                'name': pickup.assigned_driver.user.get_full_name(),
                'phone': pickup.assigned_driver.phone,
                'vehicle': pickup.assigned_driver.vehicle_number,
            },
            'eta_minutes': eta_minutes,
            'pickup_address': pickup.sender_address,
            'delivery_address': pickup.recipient_address,
        }, status=status.HTTP_200_OK)
