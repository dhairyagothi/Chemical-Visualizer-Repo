from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Dataset


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User registration."""
    password = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')
    
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user


class DatasetSerializer(serializers.ModelSerializer):
    """Serializer for Dataset model."""
    
    class Meta:
        model = Dataset
        fields = ('id', 'file_name', 'uploaded_at', 'summary')
        read_only_fields = ('id', 'uploaded_at', 'summary')


class DatasetDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Dataset with full data."""
    
    class Meta:
        model = Dataset
        fields = ('id', 'file_name', 'uploaded_at', 'summary', 'file')
        read_only_fields = ('id', 'uploaded_at', 'summary')


class FileUploadSerializer(serializers.Serializer):
    """Serializer for CSV file upload."""
    file = serializers.FileField()
    
    def validate_file(self, value):
        # Check file extension
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("Only CSV files are allowed.")
        # Check file size (max 10MB)
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size must be less than 10MB.")
        return value
