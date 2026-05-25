from rest_framework import serializers
from .models import User, Service, ServiceRequest, Assignment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'full_name', 'phone', 'role', 'username']


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'


class ServiceRequestSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.full_name', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    service_price = serializers.DecimalField(source='service.price', read_only=True, max_digits=10, decimal_places=2)

    class Meta:
        model = ServiceRequest
        fields = ['id', 'client', 'client_name', 'service', 'service_name', 'service_price', 
                  'address', 'preferred_date', 'status', 'comment', 'created_at']


class AssignmentSerializer(serializers.ModelSerializer):
    cleaner_name = serializers.CharField(source='cleaner.full_name', read_only=True)
    request_address = serializers.CharField(source='request.address', read_only=True)

    class Meta:
        model = Assignment
        fields = '__all__'