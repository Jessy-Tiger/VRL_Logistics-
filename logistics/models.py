from django.db import models
from decimal import Decimal
from accounts.models import User


class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    company_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'customers'
    
    def __str__(self):
        return f"{self.company_name} ({self.user.email})"


class Driver(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('on_delivery', 'On Delivery'),
        ('offline', 'Offline'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='driver_profile')
    vehicle_number = models.CharField(max_length=50, unique=True)
    vehicle_type = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    current_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='offline')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('5.0'))
    total_deliveries = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'drivers'
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.vehicle_number})"


class PickupRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('assigned', 'Assigned'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('rejected', 'Rejected'),
    ]
    
    SERVICE_LEVEL_CHOICES = [
        ('standard', 'Standard'),
        ('express', 'Express'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='pickup_requests')
    assigned_driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_pickups')
    
    # Sender Details
    sender_name = models.CharField(max_length=255)
    sender_phone = models.CharField(max_length=20)
    sender_address = models.CharField(max_length=500)
    
    # Recipient Details
    recipient_name = models.CharField(max_length=255)
    recipient_phone = models.CharField(max_length=20)
    recipient_address = models.CharField(max_length=500)
    
    # Package Details
    package_type = models.CharField(max_length=100)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    special_handling = models.TextField(blank=True, null=True)
    
    # Service Details
    service_level = models.CharField(max_length=20, choices=SERVICE_LEVEL_CHOICES, default='standard')
    preferred_time = models.DateTimeField()
    reference_number = models.CharField(max_length=100, unique=True)
    
    # Status & Admin Notes
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pickup_requests'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.reference_number} - {self.status}"


class Upload(models.Model):
    FILE_TYPE_CHOICES = [
        ('package_photo', 'Package Photo'),
        ('shipping_label', 'Shipping Label'),
        ('delivery_proof', 'Delivery Proof'),
        ('customer_id', 'Customer ID'),
    ]
    
    pickup_request = models.ForeignKey(PickupRequest, on_delete=models.CASCADE, related_name='uploads')
    file_type = models.CharField(max_length=50, choices=FILE_TYPE_CHOICES)
    file_path = models.FileField(upload_to='uploads/%Y/%m/%d/')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'uploads'
    
    def __str__(self):
        return f"{self.file_type} for {self.pickup_request.reference_number}"
