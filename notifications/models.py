from django.db import models
from accounts.models import User
from logistics.models import PickupRequest


class Notification(models.Model):
    TYPE_CHOICES = [
        ('approval', 'Approval'),
        ('assignment', 'Assignment'),
        ('status_update', 'Status Update'),
        ('delivery', 'Delivery'),
    ]
    
    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('app', 'In-App'),
        ('sms', 'SMS'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    pickup_request = models.ForeignKey(PickupRequest, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    channels = models.CharField(max_length=100, default='email|app')  # Multiple channels separated by |
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"


class ChatHistory(models.Model):
    SENDER_CHOICES = [
        ('user', 'User'),
        ('gemini', 'Gemini'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_history')
    message = models.TextField()
    sender = models.CharField(max_length=20, choices=SENDER_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'chat_history'
        ordering = ['timestamp']
    
    def __str__(self):
        return f"Chat from {self.sender} to {self.user.email} at {self.timestamp}"
