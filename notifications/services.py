from django.core.mail import send_mail
from django.conf import settings
from notifications.models import Notification
from django.utils import timezone
from typing import Any, Optional


class NotificationService:
    """Service for handling multi-channel notifications (email + in-app)"""
    
    @staticmethod
    def send_notification(user: Any, title: str, message: str, type: str, channels: str = 'email|app', pickup_request: Optional[Any] = None) -> None:
        """Send notification via specified channels"""
        channels_list = channels.split('|')
        
        # Create in-app notification
        if 'app' in channels_list:
            Notification.objects.create(
                user=user,
                pickup_request=pickup_request,
                title=title,
                message=message,
                type=type,
                channels=channels,
                status='pending'
            )
        
        # Send email notification
        if 'email' in channels_list:
            try:
                send_mail(
                    subject=title,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                if 'app' in channels_list:
                    notification = Notification.objects.filter(user=user, title=title).latest('created_at')
                    notification.status = 'sent'
                    notification.sent_at = timezone.now()
                    notification.save()
            except Exception as e:
                print(f"Error sending email: {str(e)}")    
    @staticmethod
    def notify_admins(title, message, type, pickup_request=None):
        """Send notification to all admin users"""
        from accounts.models import User
        admins = User.objects.filter(role='admin')
        
        for admin in admins:
            NotificationService.send_notification(
                user=admin,
                title=title,
                message=message,
                type=type,
                channels='app',
                pickup_request=pickup_request
            )
