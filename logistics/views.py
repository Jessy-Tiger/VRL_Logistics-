from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta

from logistics.models import Customer, Driver, PickupRequest, Upload
from logistics.serializers import CustomerSerializer, DriverSerializer, PickupRequestSerializer, UploadSerializer
from accounts.permissions import IsCustomer, IsDriver, IsAdmin
from accounts.models import User
from notifications.services import NotificationService


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Customer.objects.all()
        return Customer.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class DriverViewSet(viewsets.ModelViewSet):
    serializer_class = DriverSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Driver.objects.all()
        elif self.request.user.role == 'driver':
            return Driver.objects.filter(user=self.request.user)
        return Driver.objects.none()
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PickupRequestViewSet(viewsets.ModelViewSet):
    serializer_class = PickupRequestSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return PickupRequest.objects.all()
        elif self.request.user.role == 'customer':
            customer = get_object_or_404(Customer, user=self.request.user)
            return PickupRequest.objects.filter(customer=customer)
        elif self.request.user.role == 'driver':
            return PickupRequest.objects.filter(assigned_driver__user=self.request.user)
        return PickupRequest.objects.none()
    
    def create(self, request, *args, **kwargs):
        """Create a new pickup request (customer only)"""
        if request.user.role != 'customer':
            return Response(
                {'error': 'Only customers can create pickup requests'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Auto-create customer profile if it doesn't exist
        customer, created = Customer.objects.get_or_create(
            user=request.user,
            defaults={
                'company_name': f"{request.user.first_name} {request.user.last_name}",
                'phone': '',
                'address': '',
                'city': '',
                'state': '',
                'pincode': ''
            }
        )
        data = request.data.copy()
        data['customer'] = customer.id
        data['status'] = 'pending'
        
        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            pickup = serializer.save()
            
            # Notify admins
            NotificationService.notify_admins(
                title='New Pickup Request',
                message=f'New pickup request {pickup.reference_number} from {customer.company_name}',
                type='approval',
                pickup_request=pickup
            )
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['patch'], permission_classes=[IsAdmin])
    def approve(self, request, pk=None):
        """Approve a pending pickup request (admin only)"""
        pickup = self.get_object()
        
        if pickup.status != 'pending':
            return Response(
                {'error': 'Only pending requests can be approved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pickup.status = 'approved'
        pickup.save()
        
        # Notify customer
        NotificationService.send_notification(
            user=pickup.customer.user,
            title='Pickup Approved',
            message=f'Your pickup request {pickup.reference_number} has been approved',
            type='approval',
            pickup_request=pickup,
            channels='email|app'
        )
        
        return Response(
            {'message': 'Pickup request approved'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['patch'], permission_classes=[IsAdmin])
    def reject(self, request, pk=None):
        """Reject a pending pickup request (admin only)"""
        pickup = self.get_object()
        
        if pickup.status != 'pending':
            return Response(
                {'error': 'Only pending requests can be rejected'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pickup.status = 'rejected'
        pickup.admin_notes = request.data.get('admin_notes', '')
        pickup.save()
        
        # Notify customer
        NotificationService.send_notification(
            user=pickup.customer.user,
            title='Pickup Rejected',
            message=f'Your pickup request {pickup.reference_number} has been rejected. Reason: {pickup.admin_notes}',
            type='status_update',
            pickup_request=pickup,
            channels='email|app'
        )
        
        return Response(
            {'message': 'Pickup request rejected'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['patch'], permission_classes=[IsAdmin])
    def assign_driver(self, request, pk=None):
        """Assign a driver to a pickup request (admin only)"""
        pickup = self.get_object()
        
        if pickup.status not in ['approved']:
            return Response(
                {'error': 'Can only assign driver to approved requests'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        driver_id = request.data.get('driver_id')
        if not driver_id:
            return Response(
                {'error': 'driver_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            driver = Driver.objects.get(id=driver_id)
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        pickup.assigned_driver = driver
        pickup.status = 'assigned'
        pickup.save()
        
        # Notify driver
        NotificationService.send_notification(
            user=driver.user,
            title='New Pickup Assignment',
            message=f'You have been assigned pickup {pickup.reference_number} for {pickup.recipient_name}',
            type='assignment',
            pickup_request=pickup,
            channels='email|app'
        )
        
        return Response(
            PickupRequestSerializer(pickup).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['patch'], permission_classes=[IsDriver])
    def accept(self, request, pk=None):
        """Driver accepts an approved pickup request (driver only)"""
        pickup = self.get_object()

        if pickup.status != 'approved':
            return Response(
                {'error': 'Only approved requests can be accepted'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            driver = Driver.objects.get(user=request.user)
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        pickup.assigned_driver = driver
        pickup.status = 'assigned'
        pickup.save()

        # Notify customer that driver accepted
        NotificationService.send_notification(
            user=pickup.customer.user,
            title='Driver Assigned',
            message=f'Driver {driver.user.get_full_name()} has accepted pickup {pickup.reference_number}.',
            type='assignment',
            pickup_request=pickup,
            channels='email|app'
        )

        # Notify driver (confirmation)
        NotificationService.send_notification(
            user=driver.user,
            title='Pickup Accepted',
            message=f'You have accepted pickup {pickup.reference_number}.',
            type='assignment',
            pickup_request=pickup,
            channels='email|app'
        )

        return Response(
            PickupRequestSerializer(pickup).data,
            status=status.HTTP_200_OK
        )


class UploadViewSet(viewsets.ModelViewSet):
    serializer_class = UploadSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Upload.objects.all()
        elif self.request.user.role == 'customer':
            customer = get_object_or_404(Customer, user=self.request.user)
            return Upload.objects.filter(pickup_request__customer=customer)
        elif self.request.user.role == 'driver':
            return Upload.objects.filter(pickup_request__assigned_driver__user=self.request.user)
        return Upload.objects.none()
    
    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)
