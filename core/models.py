from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
import re

# -----------------------------
# Custom User Model
# -----------------------------
class User(AbstractUser):
    class Roles(models.TextChoices):
        SUPERADMIN = "SUPERADMIN", "Super Admin"
        BASEADMIN = "BASEADMIN", "Base Admin"
        BUSINESS = "BUSINESS", "Business User"
        CUSTOMER = "CUSTOMER", "Customer"

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.CUSTOMER
    )

    is_active = models.BooleanField(default=True)  # soft delete

    def __str__(self):
        return f"{self.username} ({self.role})"


# -----------------------------
# Business Model
# -----------------------------
class Business(models.Model):
    BUSINESS_TYPES = [
        ('hospital', 'Hospital'),
        ('restaurant', 'Restaurant'),
        ('shop', 'Shop'),
    ]
    name = models.CharField(max_length=255, validators=[
        RegexValidator(
            regex=r'^[a-zA-Z0-9\s\-\&\.]+$',
            message='Business name can only contain letters, numbers, spaces, hyphens, ampersands, and periods.'
        )
    ])
    business_type = models.CharField(max_length=20, choices=BUSINESS_TYPES)
    discount_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[
            MinValueValidator(0, message='Discount percentage cannot be negative.'),
            MaxValueValidator(100, message='Discount percentage cannot exceed 100%.')
        ]
    )
    is_active = models.BooleanField(default=True)  # soft delete
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        verbose_name_plural = "Businesses"
        unique_together = ['name', 'business_type']

    def clean(self):
        super().clean()
        if self.discount_percentage < 0:
            raise ValidationError({'discount_percentage': 'Discount percentage cannot be negative.'})
        if self.discount_percentage > 100:
            raise ValidationError({'discount_percentage': 'Discount percentage cannot exceed 100%.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.business_type})"


# -----------------------------
# Customer Model
# -----------------------------
class Customer(models.Model):
    family_id = models.CharField(max_length=50, unique=True, validators=[
        RegexValidator(
            regex=r'^FAM\d{3,6}$',
            message='Family ID must be in format FAM001, FAM002, etc.'
        )
    ])
    name = models.CharField(max_length=255, validators=[
        RegexValidator(
            regex=r'^[a-zA-Z\s\-\.]+$',
            message='Name can only contain letters, spaces, hyphens, and periods.'
        )
    ])
    phone = models.CharField(
        max_length=20, 
        null=True, 
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^[\+]?[1-9][\d\s\-\(\)]{7,19}$',
                message='Please enter a valid phone number.'
            )
        ]
    )
    is_active = models.BooleanField(default=True)  # soft delete
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)  
    updated_at = models.DateTimeField(auto_now=True)  

    class Meta:
        ordering = ['family_id']

    def clean(self):
        super().clean()
        if self.phone:
            # Clean phone number for validation
            cleaned_phone = re.sub(r'[^\d\+]', '', self.phone)
            if len(cleaned_phone) < 10:
                raise ValidationError({'phone': 'Phone number must be at least 10 digits long.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.family_id}"


# -----------------------------
# Family Member Model
# -----------------------------
class FamilyMember(models.Model):
    RELATION_CHOICES = [
        ('spouse', 'Spouse'),
        ('child', 'Child'),
        ('parent', 'Parent'),
        ('sibling', 'Sibling'),
        ('grandparent', 'Grandparent'),
        ('grandchild', 'Grandchild'),
        ('other', 'Other'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="members")
    name = models.CharField(max_length=255, validators=[
        RegexValidator(
            regex=r'^[a-zA-Z\s\-\.]+$',
            message='Name can only contain letters, spaces, hyphens, and periods.'
        )
    ])
    relation = models.CharField(max_length=50, choices=RELATION_CHOICES)
    age = models.PositiveIntegerField(
        null=True, 
        blank=True,
        validators=[
            MinValueValidator(0, message='Age cannot be negative.'),
            MaxValueValidator(150, message='Age cannot exceed 150 years.')
        ]
    )
    phone = models.CharField(
        max_length=20, 
        null=True, 
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^[\+]?[1-9][\d\s\-\(\)]{7,19}$',
                message='Please enter a valid phone number.'
            )
        ]
    )
    address = models.TextField(null=True, blank=True, max_length=500)
    is_active = models.BooleanField(default=True)  # soft delete

    class Meta:
        ordering = ['relation', 'name']
        unique_together = ['customer', 'name', 'relation']

    def clean(self):
        super().clean()
        if self.age and self.age > 150:
            raise ValidationError({'age': 'Age cannot exceed 150 years.'})
        if self.phone:
            cleaned_phone = re.sub(r'[^\d\+]', '', self.phone)
            if len(cleaned_phone) < 10:
                raise ValidationError({'phone': 'Phone number must be at least 10 digits long.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.relation})"


# -----------------------------
# Redemption Model
# -----------------------------
class Redemption(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    business = models.ForeignKey(Business, on_delete=models.CASCADE)
    bill_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[
            MinValueValidator(0.01, message='Bill amount must be greater than 0.')
        ]
    )
    discounted_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[
            MinValueValidator(0, message='Discounted amount cannot be negative.')
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def clean(self):
        super().clean()
        if self.bill_amount <= 0:
            raise ValidationError({'bill_amount': 'Bill amount must be greater than 0.'})
        if self.discounted_amount < 0:
            raise ValidationError({'discounted_amount': 'Discounted amount cannot be negative.'})
        if self.discounted_amount > self.bill_amount:
            raise ValidationError({'discounted_amount': 'Discounted amount cannot exceed bill amount.'})
        
        # Validate that the discount percentage matches the business discount
        if self.business and self.bill_amount > 0:
            expected_discount = self.bill_amount * (self.business.discount_percentage / 100)
            tolerance = 0.01  # Allow for small rounding differences
            if abs(self.discounted_amount - expected_discount) > tolerance:
                raise ValidationError({
                    'discounted_amount': f'Discounted amount should be {expected_discount:.2f} based on business discount rate of {self.business.discount_percentage}%.'
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def discount_percentage_applied(self):
        """Calculate the actual discount percentage applied"""
        if self.bill_amount > 0:
            return (self.discounted_amount / self.bill_amount) * 100
        return 0

    def __str__(self):
        return f"{self.customer.family_id} - {self.business.name} - ${self.bill_amount}"
