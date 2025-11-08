"""
Comprehensive test suite for the CareCloud discount card system.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from decimal import Decimal

from .models import User, Business, Customer, FamilyMember, Redemption


class UserModelTest(TestCase):
    """Test cases for User model."""

    def setUp(self):
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'role': User.Roles.CUSTOMER
        }

    def test_create_user(self):
        """Test user creation."""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.role, User.Roles.CUSTOMER)
        self.assertTrue(user.is_active)

    def test_user_str(self):
        """Test user string representation."""
        user = User.objects.create_user(**self.user_data)
        expected = f"{self.user_data['username']} ({self.user_data['role']})"
        self.assertEqual(str(user), expected)


class BusinessModelTest(TestCase):
    """Test cases for Business model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='businessowner',
            email='owner@example.com',
            password='testpass123',
            role=User.Roles.BUSINESS
        )
        self.business_data = {
            'name': 'Test Hospital',
            'business_type': 'hospital',
            'discount_percentage': Decimal('10.00'),
            'created_by': self.user
        }

    def test_create_business(self):
        """Test business creation."""
        business = Business.objects.create(**self.business_data)
        self.assertEqual(business.name, 'Test Hospital')
        self.assertEqual(business.business_type, 'hospital')
        self.assertEqual(business.discount_percentage, Decimal('10.00'))
        self.assertTrue(business.is_active)

    def test_business_validation_negative_discount(self):
        """Test business validation with negative discount."""
        self.business_data['discount_percentage'] = Decimal('-5.00')
        business = Business(**self.business_data)
        with self.assertRaises(ValidationError):
            business.full_clean()

    def test_business_validation_excessive_discount(self):
        """Test business validation with discount over 100%."""
        self.business_data['discount_percentage'] = Decimal('150.00')
        business = Business(**self.business_data)
        with self.assertRaises(ValidationError):
            business.full_clean()


class CustomerModelTest(TestCase):
    """Test cases for Customer model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='customer',
            email='customer@example.com',
            password='testpass123',
            role=User.Roles.CUSTOMER
        )
        self.customer_data = {
            'family_id': 'FAM001',
            'name': 'John Doe',
            'phone': '+1234567890',
            'created_by': self.user
        }

    def test_create_customer(self):
        """Test customer creation."""
        customer = Customer.objects.create(**self.customer_data)
        self.assertEqual(customer.family_id, 'FAM001')
        self.assertEqual(customer.name, 'John Doe')
        self.assertEqual(customer.phone, '+1234567890')
        self.assertTrue(customer.is_active)

    def test_customer_family_id_validation(self):
        """Test customer family ID validation."""
        self.customer_data['family_id'] = 'INVALID123'  # Wrong format
        customer = Customer(**self.customer_data)
        with self.assertRaises(ValidationError):
            customer.full_clean()


class FamilyMemberModelTest(TestCase):
    """Test cases for FamilyMember model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='customer',
            email='customer@example.com',
            password='testpass123',
            role=User.Roles.CUSTOMER
        )
        self.customer = Customer.objects.create(
            family_id='FAM001',
            name='John Doe',
            phone='+1234567890',
            created_by=self.user
        )
        self.family_member_data = {
            'customer': self.customer,
            'name': 'Jane Doe',
            'relation': 'spouse',
            'age': 30,
            'phone': '+1234567891'
        }

    def test_create_family_member(self):
        """Test family member creation."""
        member = FamilyMember.objects.create(**self.family_member_data)
        self.assertEqual(member.name, 'Jane Doe')
        self.assertEqual(member.relation, 'spouse')
        self.assertEqual(member.age, 30)
        self.assertTrue(member.is_active)


class RedemptionModelTest(TestCase):
    """Test cases for Redemption model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='business',
            email='business@example.com',
            password='testpass123',
            role=User.Roles.BUSINESS
        )
        self.business = Business.objects.create(
            name='Test Hospital',
            business_type='hospital',
            discount_percentage=Decimal('15.00'),
            created_by=self.user
        )
        self.customer = Customer.objects.create(
            family_id='FAM001',
            name='John Doe',
            phone='+1234567890',
            created_by=User.objects.create_user(
                username='customer',
                email='customer@example.com',
                password='testpass123',
                role=User.Roles.CUSTOMER
            )
        )
        self.redemption_data = {
            'customer': self.customer,
            'business': self.business,
            'bill_amount': Decimal('100.00'),
            'discounted_amount': Decimal('15.00')
        }

    def test_create_redemption(self):
        """Test redemption creation."""
        redemption = Redemption.objects.create(**self.redemption_data)
        self.assertEqual(redemption.bill_amount, Decimal('100.00'))
        self.assertEqual(redemption.discounted_amount, Decimal('15.00'))
        self.assertEqual(redemption.discount_percentage_applied, 15.0)

    def test_redemption_validation_negative_bill(self):
        """Test redemption validation with negative bill amount."""
        self.redemption_data['bill_amount'] = Decimal('-10.00')
        redemption = Redemption(**self.redemption_data)
        with self.assertRaises(ValidationError):
            redemption.full_clean()