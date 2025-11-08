from rest_framework import serializers
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import User, Business, Customer, FamilyMember, Redemption
import re

# --------------------------
# User Serializer
# --------------------------
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'is_active']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True}
        }

    def validate_username(self, value):
        if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
            raise ValidationError('Username must be 3-30 characters long and contain only letters, numbers, and underscores.')
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise ValidationError('A user with this email already exists.')
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


# --------------------------
# Customer Registration Serializer
# --------------------------
class CustomerRegistrationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True, min_length=3, max_length=30)
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = Customer
        fields = ['id', 'family_id', 'name', 'phone', 'username', 'password']
        read_only_fields = ['family_id']

    def validate_username(self, value):
        if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
            raise ValidationError('Username must be 3-30 characters long and contain only letters, numbers, and underscores.')
        if User.objects.filter(username=value).exists():
            raise ValidationError('A user with this username already exists.')
        return value

    def validate_name(self, value):
        if not re.match(r'^[a-zA-Z\s\-\.]{2,255}$', value):
            raise ValidationError('Name can only contain letters, spaces, hyphens, and periods.')
        return value

    def validate_phone(self, value):
        if value:
            cleaned_phone = re.sub(r'[^\d\+]', '', value)
            if len(cleaned_phone) < 10:
                raise ValidationError('Phone number must be at least 10 digits long.')
        return value

    def create(self, validated_data):
        username = validated_data.pop("username")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            username=username,
            password=password,
            role=User.Roles.CUSTOMER
        )

        # generate family_id
        last_customer = Customer.objects.order_by('-id').first()
        next_id = (last_customer.id + 1) if last_customer else 1
        family_id = f"FAM{next_id:03d}"

        return Customer.objects.create(created_by=user, family_id=family_id, **validated_data)


# --------------------------
# Business Registration Serializer
# --------------------------
class BusinessRegistrationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True, min_length=3, max_length=30)
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = Business
        fields = ['id', 'name', 'business_type', 'discount_percentage', 'username', 'password']

    def validate_username(self, value):
        if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
            raise ValidationError('Username must be 3-30 characters long and contain only letters, numbers, and underscores.')
        if User.objects.filter(username=value).exists():
            raise ValidationError('A user with this username already exists.')
        return value

    def validate_name(self, value):
        if not re.match(r'^[a-zA-Z0-9\s\-\&\.]{2,255}$', value):
            raise ValidationError('Business name can only contain letters, numbers, spaces, hyphens, ampersands, and periods.')
        return value

    def validate_discount_percentage(self, value):
        if value < 0:
            raise ValidationError('Discount percentage cannot be negative.')
        if value > 100:
            raise ValidationError('Discount percentage cannot exceed 100%.')
        return value

    def create(self, validated_data):
        username = validated_data.pop("username")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            username=username,
            password=password,
            role=User.Roles.BUSINESS
        )

        return Business.objects.create(created_by=user, **validated_data)


# --------------------------
# Other Serializers
# --------------------------
class BusinessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = ['id', 'name', 'business_type', 'discount_percentage', 'is_active', 'created_by']
        read_only_fields = ['created_by']

    def validate_discount_percentage(self, value):
        if value < 0:
            raise ValidationError('Discount percentage cannot be negative.')
        if value > 100:
            raise ValidationError('Discount percentage cannot exceed 100%.')
        return value


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'family_id', 'name', 'phone', 'is_active', 'created_by', 'created_at', 'updated_at']
        read_only_fields = ['family_id', 'created_by', 'created_at', 'updated_at']

    def validate_name(self, value):
        if not re.match(r'^[a-zA-Z\s\-\.]{2,255}$', value):
            raise ValidationError('Name can only contain letters, spaces, hyphens, and periods.')
        return value

    def validate_phone(self, value):
        if value:
            cleaned_phone = re.sub(r'[^\d\+]', '', value)
            if len(cleaned_phone) < 10:
                raise ValidationError('Phone number must be at least 10 digits long.')
        return value


class FamilyMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = FamilyMember
        fields = ['id', 'name', 'relation', 'age', 'phone', 'address', 'is_active']
        read_only_fields = ['customer']

    def validate_name(self, value):
        if not re.match(r'^[a-zA-Z\s\-\.]{2,255}$', value):
            raise ValidationError('Name can only contain letters, spaces, hyphens, and periods.')
        return value

    def validate_age(self, value):
        if value and (value < 0 or value > 150):
            raise ValidationError('Age must be between 0 and 150 years.')
        return value

    def validate_phone(self, value):
        if value:
            cleaned_phone = re.sub(r'[^\d\+]', '', value)
            if len(cleaned_phone) < 10:
                raise ValidationError('Phone number must be at least 10 digits long.')
        return value


class RedemptionSerializer(serializers.ModelSerializer):
    discount_percentage_applied = serializers.ReadOnlyField()
    business_name = serializers.CharField(source='business.name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    family_id = serializers.CharField(source='customer.family_id', read_only=True)

    class Meta:
        model = Redemption
        fields = [
            'id', 'customer', 'business', 'bill_amount', 'discounted_amount', 
            'created_at', 'discount_percentage_applied', 'business_name', 
            'customer_name', 'family_id'
        ]

    def validate_bill_amount(self, value):
        if value <= 0:
            raise ValidationError('Bill amount must be greater than 0.')
        return value

    def validate_discounted_amount(self, value):
        if value < 0:
            raise ValidationError('Discounted amount cannot be negative.')
        return value

    def validate(self, attrs):
        bill_amount = attrs.get('bill_amount')
        discounted_amount = attrs.get('discounted_amount')
        business = attrs.get('business')

        if bill_amount and discounted_amount and discounted_amount > bill_amount:
            raise ValidationError('Discounted amount cannot exceed bill amount.')

        if business and bill_amount and discounted_amount:
            expected_discount = bill_amount * (business.discount_percentage / 100)
            tolerance = 0.01
            if abs(discounted_amount - expected_discount) > tolerance:
                raise ValidationError({
                    'discounted_amount': f'Discounted amount should be {expected_discount:.2f} based on business discount rate of {business.discount_percentage}%.'
                })

        return attrs
