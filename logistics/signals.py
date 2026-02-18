from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from typing import Any
from notifications.services import NotificationService
from .models import PickupRequest, Driver


@receiver(pre_save, sender=PickupRequest)
def _capture_previous_status(sender: Any, instance: Any, **kwargs: Any) -> None:  # type: ignore
    # Store previous status on instance for use in post_save
    if not instance.pk:
        instance._previous_status = None
        return
    try:
        previous = sender.objects.get(pk=instance.pk)
        instance._previous_status = previous.status
    except sender.DoesNotExist:
        instance._previous_status = None


@receiver(post_save, sender=PickupRequest)
def pickup_post_save(sender: Any, instance: Any, created: bool, **kwargs: Any) -> None:
    """Handle status transitions to trigger notifications.

    - When a pickup moves to 'approved', notify available drivers so they can accept.
    - When a pickup moves to 'assigned', notify the assigned driver and the customer (safety net).
    """
    # Don't act on creation here (creation already notifies admins in view)
    if created:
        return

    previous_status = getattr(instance, '_previous_status', None)
    new_status = getattr(instance, 'status', None)

    if previous_status == new_status:
        return

    # Approved -> notify available drivers
    if new_status == 'approved':
        available_drivers = Driver.objects.filter(current_status='available')
        for d in available_drivers:
            NotificationService.send_notification(
                user=d.user,
                title='Pickup Available',
                message=f"Pickup {getattr(instance, 'reference_number', '')} has been approved and is available to accept.",
                type='assignment',
                pickup_request=instance,
                channels='email|app'
            )

    # Assigned -> notify assigned driver and customer
    if new_status == 'assigned' and getattr(instance, 'assigned_driver', None):
        NotificationService.send_notification(
            user=instance.assigned_driver.user,
            title='Pickup Assigned',
            message=f"You have been assigned pickup {getattr(instance, 'reference_number', '')}.",
            type='assignment',
            pickup_request=instance,
            channels='email|app'
        )
        NotificationService.send_notification(
            user=instance.customer.user,
            title='Driver Assigned',
            message=f"Driver {instance.assigned_driver.user.get_full_name()} has been assigned to your pickup {getattr(instance, 'reference_number', '')}.",
            type='assignment',
            pickup_request=instance,
            channels='email|app'
        )