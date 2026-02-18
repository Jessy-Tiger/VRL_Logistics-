from rest_framework import serializers
from logistics.models import Customer, Driver, PickupRequest, Upload
from accounts.models import User


class CustomerSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = Customer
        fields = ('id', 'user', 'user_email', 'company_name', 'phone', 'address', 'city', 'state', 'pincode', 'created_at')
        read_only_fields = ('id', 'created_at')


class DriverSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Driver
        fields = ('id', 'user', 'user_email', 'user_name', 'vehicle_number', 'vehicle_type', 'phone', 
                  'current_status', 'rating', 'total_deliveries', 'created_at')
        read_only_fields = ('id', 'total_deliveries', 'created_at')
    
    def get_user_name(self, obj):
        return obj.user.get_full_name()


class PickupRequestSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.company_name', read_only=True)
    driver_name = serializers.SerializerMethodField()
    
    class Meta:
        model = PickupRequest
        fields = ('id', 'customer', 'customer_name', 'assigned_driver', 'driver_name',
                  'sender_name', 'sender_phone', 'sender_address',
                  'recipient_name', 'recipient_phone', 'recipient_address',
                  'package_type', 'weight', 'special_handling',
                  'service_level', 'preferred_time', 'reference_number',
                  'status', 'admin_notes', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_driver_name(self, obj):
        if obj.assigned_driver:
            return obj.assigned_driver.user.get_full_name()
        return None


class UploadSerializer(serializers.ModelSerializer):
    file_type_display = serializers.CharField(source='get_file_type_display', read_only=True)
    
    class Meta:
        model = Upload
        fields = ('id', 'pickup_request', 'file_type', 'file_type_display', 'file_path', 'uploaded_by', 'created_at')
        read_only_fields = ('id', 'created_at', 'uploaded_by')
