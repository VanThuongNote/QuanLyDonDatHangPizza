from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer, LoginSerializer, UserProfileSerializer


def get_tokens_for_user(user):
    """Tạo cặp JWT tokens (access + refresh) cho user"""
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


@api_view(['POST'])
@permission_classes([AllowAny])
def register_api(request):
    """
    API Đăng ký tài khoản mới
    POST /api/register/
    Body: {"email", "password", "name", "phone"}
    Returns: {"user": {...}, "tokens": {"access", "refresh"}}
    """
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        return Response({
            'message': 'Đăng ký thành công!',
            'user': UserProfileSerializer(user).data,
            'tokens': tokens,
        }, status=status.HTTP_201_CREATED)

    return Response({
        'message': 'Đăng ký thất bại',
        'errors': serializer.errors,
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_api(request):
    """
    API Đăng nhập, trả về JWT tokens
    POST /api/login/
    Body: {"email", "password"}
    Returns: {"user": {...}, "tokens": {"access", "refresh"}}
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user = authenticate(request, username=email, password=password)
        if user is not None:
            tokens = get_tokens_for_user(user)
            return Response({
                'message': 'Đăng nhập thành công!',
                'user': UserProfileSerializer(user).data,
                'tokens': tokens,
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'message': 'Sai email hoặc mật khẩu',
            }, status=status.HTTP_401_UNAUTHORIZED)

    return Response({
        'message': 'Dữ liệu không hợp lệ',
        'errors': serializer.errors,
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_api(request):
    """
    API Lấy hồ sơ người dùng (yêu cầu JWT authentication)
    GET /api/profile/
    Header: Authorization: Bearer <access_token>
    Returns: {"user": {...}}
    """
    return Response({
        'user': UserProfileSerializer(request.user).data,
    }, status=status.HTTP_200_OK)
