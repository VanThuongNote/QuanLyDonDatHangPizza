from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.Serializer):
    """Serializer cho API đăng ký tài khoản mới"""
    email = serializers.EmailField()
    password = serializers.CharField(min_length=6, write_only=True)
    name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=15)

    def validate_email(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Email đã được sử dụng")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['name'],
            phone=validated_data['phone'],
        )
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer cho API đăng nhập"""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer cho thông tin hồ sơ người dùng"""
    name = serializers.CharField(source='first_name', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'phone', 'address', 'role', 'role_display', 'avatar', 'date_joined']
        read_only_fields = fields
