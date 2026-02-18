from django.test import TestCase
from django.utils import timezone
from typing import cast

# DRF testing helpers (stubs missing in some typing setups)
from rest_framework.test import APIRequestFactory, force_authenticate  # type: ignore

from accounts.models import User
from logistics.models import Customer, Driver, PickupRequest
from notifications.models import Notification
from logistics.views import PickupRequestViewSet


class PickupNotificationTests(TestCase):
    def setUp(self) -> None:
        # Create users
        self.admin_user = User.objects.create_user(
            username='admin', email='admin@example.com', password='admin', role='admin'
        )
        self.customer_user = User.objects.create_user(
            username='cust', email='cust@example.com', password='cust', role='customer', first_name='Cust', last_name='User'
        )
        self.driver_user = User.objects.create_user(
            username='drv', email='drv@example.com', password='drv', role='driver', first_name='Driver', last_name='One'
        )

        # Create profiles
        self.customer = Customer.objects.create(
            user=self.customer_user,
            company_name='TestCo',
            phone='123456',
            address='123 Road',
            city='City',
            state='State',
            pincode='000000'
        )

        self.driver = Driver.objects.create(
            user=self.driver_user,
            vehicle_number='XYZ123',
            vehicle_type='Van',
            phone='98765',
            current_status='available'
        )

        # A sample pending pickup
        self.pickup = PickupRequest.objects.create(
            customer=self.customer,
            sender_name='Alice',
            sender_phone='1111',
            sender_address='Addr1',
            recipient_name='Bob',
            recipient_phone='2222',
            recipient_address='Addr2',
            package_type='Box',
            weight='1.00',
            service_level='standard',
            preferred_time=timezone.now(),
            reference_number='REF123',
            status='pending'
        )

    def test_approve_notifies_available_drivers(self):
        # Ensure no notifications exist for driver initially
        before_count = Notification.objects.filter(user=self.driver_user, pickup_request=self.pickup).count()
        self.assertEqual(before_count, 0)

        # Approve the pickup (simulate admin action)
        self.pickup.status = 'approved'
        self.pickup.save()

        # After approving, available drivers should receive a notification
        after_count = Notification.objects.filter(user=self.driver_user, pickup_request=self.pickup).count()
        self.assertGreater(after_count, 0)

    def test_driver_accept_endpoint_assigns_and_notifies(self):
        # Set pickup to approved so driver can accept
        self.pickup.status = 'approved'
        self.pickup.save()

        factory = APIRequestFactory()
        request = factory.patch(f'/api/pickups/{self.pickup.pk}/accept/')  # type: ignore
        force_authenticate(request, user=self.driver_user)

        view = PickupRequestViewSet.as_view({'patch': 'accept'})
        view(request, pk=self.pickup.pk)  # noqa: F841

        # Refresh from DB
        self.pickup.refresh_from_db()

        # Check that driver was assigned
        self.assertIsNotNone(self.pickup.assigned_driver)
        assigned_driver = cast(Driver, self.pickup.assigned_driver)
        self.assertEqual(assigned_driver.user, self.driver_user)
        self.assertEqual(self.pickup.status, 'assigned')

        # Check notifications for both driver and customer
        driver_notifications = Notification.objects.filter(user=self.driver_user, pickup_request=self.pickup)
        customer_notifications = Notification.objects.filter(user=self.customer_user, pickup_request=self.pickup)

        self.assertGreater(driver_notifications.count(), 0)
        self.assertGreater(customer_notifications.count(), 0)
