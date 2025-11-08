"""
API test cases for the CareCloud discount card system.
"""

from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from decimal import Decimal

from .models import User, Business, Customer, FamilyMember, Redemption


class APITest(APITestCase):
    """Test cases for API endpoints."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            role=User.Roles.CUSTOMER
        )
        self.superadmin = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            role=User.Roles.SUPERADMIN
        )
        self.business_user = User.objects.create_user(
            username='business',
            email='business@example.com',
            password='businesspass123',
            role=User.Roles.BUSINESS
        )

    def get_jwt_token(self, user):
        """Helper method to get JWT token for user."""
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    def test_customer_registration(self):
        """Test customer registration endpoint."""
        url = '/api/register/customer/'
        data = {
            'name': 'John Doe',
            'phone': '+1234567890',
            'username': 'johndoe',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('family_id', response.data)

    def test_business_registration(self):
        """Test business registration endpoint."""
        url = '/api/register/business/'
        data = {
            'name': 'Test Hospital',
            'business_type': 'hospital',
            'discount_percentage': 15.0,
            'username': 'testhospital',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_token_obtain(self):
        """Test JWT token obtain endpoint."""
        url = '/api/token/'
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_customer_list_authenticated(self):
        """Test customer list endpoint with authentication."""
        url = '/api/customers/'
        token = self.get_jwt_token(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_customer_list_unauthenticated(self):
        """Test customer list endpoint without authentication."""
        url = '/api/customers/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_family_member_crud(self):
        """Test family member CRUD operations."""
        # Create a customer first
        customer = Customer.objects.create(
            family_id='FAM001',
            name='John Doe',
            phone='+1234567890',
            created_by=self.user
        )

        url = '/api/family-members/'
        token = self.get_jwt_token(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Create family member
        data = {
            'name': 'Jane Doe',
            'relation': 'spouse',
            'age': 30,
            'phone': '+1234567891'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # List family members
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_redemption_creation(self):
        """Test redemption creation."""
        # Create business and customer
        business = Business.objects.create(
            name='Test Hospital',
            business_type='hospital',
            discount_percentage=Decimal('15.00'),
            created_by=self.business_user
        )
        customer = Customer.objects.create(
            family_id='FAM001',
            name='John Doe',
            phone='+1234567890',
            created_by=self.user
        )

        url = '/api/redemptions/'
        token = self.get_jwt_token(self.business_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        data = {
            'customer': customer.id,
            'business': business.id,
            'bill_amount': 100.00,
            'discounted_amount': 15.00
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_soft_delete(self):
        """Test soft delete functionality."""
        business = Business.objects.create(
            name='Test Hospital',
            business_type='hospital',
            discount_percentage=Decimal('15.00'),
            created_by=self.superadmin
        )

        url = f'/api/businesses/{business.id}/'
        token = self.get_jwt_token(self.superadmin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Soft delete
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # Verify business still exists but is inactive
        business.refresh_from_db()
        self.assertFalse(business.is_active)

    def test_permission_denied(self):
        """Test permission denied scenarios."""
        # Try to access users endpoint as non-superadmin
        url = '/api/users/'
        token = self.get_jwt_token(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
