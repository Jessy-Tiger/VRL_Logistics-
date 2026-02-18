from rest_framework import serializers
from tracking.models import Tracking


class TrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tracking
        fields = ('id', 'pickup_request', 'driver', 'latitude', 'longitude', 'timestamp', 'speed', 'accuracy')
        read_only_fields = ('id', 'timestamp')
