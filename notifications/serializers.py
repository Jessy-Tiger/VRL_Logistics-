from rest_framework import serializers
from notifications.models import Notification, ChatHistory


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'user', 'pickup_request', 'title', 'message', 'type', 'channels', 'status', 'is_read', 'created_at', 'sent_at')
        read_only_fields = ('id', 'created_at', 'sent_at')


class ChatHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatHistory
        fields = ('id', 'user', 'message', 'sender', 'timestamp')
        read_only_fields = ('id', 'timestamp')
