from django.db import models
from logistics.models import PickupRequest, Driver


class Tracking(models.Model):
    pickup_request = models.ForeignKey(PickupRequest, on_delete=models.CASCADE, related_name='tracking_history')
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, related_name='tracking_records')
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    timestamp = models.DateTimeField(auto_now_add=True)
    speed = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    class Meta:
        db_table = 'tracking'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Tracking for {self.pickup_request.reference_number} at {self.timestamp}"
