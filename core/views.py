from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.core.exceptions import PermissionDenied
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import User, Business, Customer, FamilyMember, Redemption
from .serializers import (
    UserSerializer, BusinessSerializer, CustomerSerializer,
    FamilyMemberSerializer, RedemptionSerializer,
    CustomerRegistrationSerializer, BusinessRegistrationSerializer
)
from .permissions import IsSuperAdmin


# --------------------------
# User ViewSet (SuperAdmin Only)
# --------------------------
@extend_schema_view(
    list=extend_schema(
        summary="List all users",
        description="Retrieve a list of all users. SuperAdmin only.",
        tags=['Users']
    ),
    create=extend_schema(
        summary="Create a new user",
        description="Create a new user account. SuperAdmin only.",
        tags=['Users']
    ),
    retrieve=extend_schema(
        summary="Retrieve a user",
        description="Retrieve a specific user by ID. SuperAdmin only.",
        tags=['Users']
    ),
    update=extend_schema(
        summary="Update a user",
        description="Update a specific user. SuperAdmin only.",
        tags=['Users']
    ),
    destroy=extend_schema(
        summary="Delete a user",
        description="Delete a specific user. SuperAdmin only.",
        tags=['Users']
    )
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]


# --------------------------
# Business ViewSet
# --------------------------
class BusinessViewSet(viewsets.ModelViewSet):
    queryset = Business.objects.all()
    serializer_class = BusinessSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        if self.request.user.role != User.Roles.SUPERADMIN:
            raise PermissionDenied("Only SuperAdmins can create businesses.")
        serializer.save(created_by=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


# --------------------------
# Customer Registration View (Public)
# --------------------------
@extend_schema(
    summary="Register a new customer",
    description="Register a new customer account with family ID generation.",
    tags=['Registration']
)
class CustomerRegistrationView(generics.CreateAPIView):
    serializer_class = CustomerRegistrationSerializer
    permission_classes = [AllowAny]


# --------------------------
# Business Registration View (Public)
# --------------------------
@extend_schema(
    summary="Register a new business",
    description="Register a new business account with discount percentage.",
    tags=['Registration']
)
class BusinessRegistrationView(generics.CreateAPIView):
    serializer_class = BusinessRegistrationSerializer
    permission_classes = [AllowAny]


# --------------------------
# Customer ViewSet
# --------------------------
class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Customer.objects.filter(is_active=True)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


# --------------------------
# FamilyMember ViewSet
# --------------------------
class FamilyMemberViewSet(viewsets.ModelViewSet):
    serializer_class = FamilyMemberSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Roles.CUSTOMER:
            return FamilyMember.objects.filter(customer__created_by=user, is_active=True)
        return FamilyMember.objects.filter(is_active=True)

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == User.Roles.CUSTOMER:
            customer = Customer.objects.filter(created_by=user, is_active=True).first()
            if not customer:
                raise PermissionDenied("No active customer record found for this user.")
            serializer.save(customer=customer)
        else:
            serializer.save()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


# --------------------------
# Redemption ViewSet
# --------------------------
class RedemptionViewSet(viewsets.ModelViewSet):
    queryset = Redemption.objects.all()
    serializer_class = RedemptionSerializer
    permission_classes = [IsAuthenticated]


from rest_framework.views import APIView

class CurrentUserView(APIView):
    """Return details of the currently authenticated user"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
