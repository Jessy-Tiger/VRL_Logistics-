from django.urls import path, include
from rest_framework.routers import DefaultRouter
from logistics.views import CustomerViewSet, DriverViewSet, PickupRequestViewSet, UploadViewSet

router = DefaultRouter()
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'drivers', DriverViewSet, basename='driver')
router.register(r'pickups', PickupRequestViewSet, basename='pickup')
router.register(r'uploads', UploadViewSet, basename='upload')

urlpatterns = [
    path('', include(router.urls)),
]
