from django.urls import path, include
from rest_framework.routers import DefaultRouter
from tracking.views import TrackingViewSet

router = DefaultRouter()
router.register(r'', TrackingViewSet, basename='tracking')

urlpatterns = [
    path('', include(router.urls)),
]
