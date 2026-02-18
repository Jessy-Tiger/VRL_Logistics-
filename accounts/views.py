from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.serializers import RegisterSerializer, LoginSerializer, UserSerializer
from accounts.models import User, LoginHistory


def get_client_ip(request):
    """Extract client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_user_agent(request):
    """Extract user agent from request"""
    return request.META.get('HTTP_USER_AGENT', '')


class RegisterView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {
                    'message': 'User registered successfully',
                    'user': UserSerializer(user).data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            
            # Log the login event to database
            ip_address = get_client_ip(request)
            user_agent = get_user_agent(request)
            
            LoginHistory.objects.create(
                user=user,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=True,
                device_type='web'
            )
            
            return Response(
                {
                    'message': 'Login successful',
                    'user': UserSerializer(user).data,
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                },
                status=status.HTTP_200_OK
            )
        
        # Log failed login attempt
        email = request.data.get('email', '')
        try:
            user = User.objects.get(email=email)
            ip_address = get_client_ip(request)
            user_agent = get_user_agent(request)
            
            LoginHistory.objects.create(
                user=user,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=False,
                failure_reason='Invalid password',
                device_type='web'
            )
        except User.DoesNotExist:
            pass
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Update login history with logout time
        try:
            last_login = LoginHistory.objects.filter(
                user=request.user,
                is_successful=True,
                logout_timestamp__isnull=True
            ).latest('login_timestamp')
            
            from datetime import datetime
            from django.utils import timezone
            logout_time = timezone.now()
            last_login.logout_timestamp = logout_time
            
            # Calculate session duration in seconds
            duration = (logout_time - last_login.login_timestamp).total_seconds()
            last_login.session_duration = int(duration)
            last_login.save()
        except LoginHistory.DoesNotExist:
            pass
        
        return Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

