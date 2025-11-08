from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.utils import extend_schema

from .views import (
    UserViewSet, BusinessViewSet, CustomerViewSet,
    FamilyMemberViewSet, RedemptionViewSet,
    CustomerRegistrationView, BusinessRegistrationView,CurrentUserView
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='users')
router.register(r'businesses', BusinessViewSet, basename='businesses')
router.register(r'customers', CustomerViewSet, basename='customers')
router.register(r'family-members', FamilyMemberViewSet, basename='family-members')
router.register(r'redemptions', RedemptionViewSet, basename='redemptions')

# Add documentation to JWT views
@extend_schema(
    summary="Obtain JWT token pair",
    description="Authenticate user and obtain access and refresh tokens.",
    tags=['Authentication']
)
class DocumentedTokenObtainPairView(TokenObtainPairView):
    pass

@extend_schema(
    summary="Refresh JWT token",
    description="Obtain new access token using refresh token.",
    tags=['Authentication']
)
class DocumentedTokenRefreshView(TokenRefreshView):
    pass

urlpatterns = [
    # JWT
    path('token/', DocumentedTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', DocumentedTokenRefreshView.as_view(), name='token_refresh'),

    # Registration (public)
    path('register/customer/', CustomerRegistrationView.as_view(), name='customer-register'),
    path('register/business/', BusinessRegistrationView.as_view(), name='business-register'),
    path('users/me/', CurrentUserView.as_view(), name='user-me'),
    path('', include(router.urls)),
]
