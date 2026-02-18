"""
JWT Authentication Middleware for Frontend Views
Converts JWT authentication to Django session authentication
"""
from django.contrib.auth.models import AnonymousUser
from django.utils.functional import SimpleLazyObject
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed


def get_user_from_request(request):
    """
    Try to authenticate the user using JWT token from Authorization header
    Falls back to AnonymousUser if authentication fails
    """
    try:
        jwt_auth = JWTAuthentication()
        result = jwt_auth.authenticate(request)
        if result:
            user, validated_token = result
            return user
    except (InvalidToken, AuthenticationFailed) as e:
        pass
    except Exception as e:
        pass
    
    return AnonymousUser()


class JWTAuthenticationMiddleware:
    """
    Middleware to support JWT authentication in session-based frontend views.
    Allows frontend to use JWT tokens while still using Django's login decorators.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Only process frontend views (not API endpoints)
        if not request.path.startswith('/api/'):
            # Try to get user from JWT token
            try:
                jwt_auth = JWTAuthentication()
                auth_result = jwt_auth.authenticate(request)
                if auth_result:
                    request.user = auth_result[0]
            except (InvalidToken, AuthenticationFailed):
                pass
            except Exception:
                pass
        
        response = self.get_response(request)
        return response
