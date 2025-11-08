"""
Custom exceptions for the CareCloud discount card system.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError
from rest_framework.exceptions import APIException


class BusinessLogicError(APIException):
    """Base exception for business logic errors."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'A business logic error occurred.'
    default_code = 'business_logic_error'


class InvalidDiscountError(BusinessLogicError):
    """Raised when discount calculation is invalid."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid discount calculation.'
    default_code = 'invalid_discount'


class CustomerNotFoundError(BusinessLogicError):
    """Raised when customer is not found."""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'Customer not found.'
    default_code = 'customer_not_found'


class BusinessNotFoundError(BusinessLogicError):
    """Raised when business is not found."""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'Business not found.'
    default_code = 'business_not_found'


class InsufficientPermissionsError(BusinessLogicError):
    """Raised when user lacks required permissions."""
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = 'Insufficient permissions for this action.'
    default_code = 'insufficient_permissions'


class FamilyMemberLimitExceededError(BusinessLogicError):
    """Raised when trying to add too many family members."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Maximum number of family members exceeded.'
    default_code = 'family_member_limit_exceeded'


def custom_exception_handler(exc, context):
    """
    Custom exception handler for the API.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Get the error details
        custom_response_data = {
            'error': {
                'status_code': response.status_code,
                'message': response.data.get('detail', 'An error occurred'),
                'details': response.data
            }
        }

        # Handle specific error types
        if isinstance(exc, ValidationError):
            custom_response_data['error']['message'] = 'Validation failed'
            custom_response_data['error']['type'] = 'validation_error'
        elif isinstance(exc, BusinessLogicError):
            custom_response_data['error']['message'] = exc.default_detail
            custom_response_data['error']['type'] = exc.default_code
        elif response.status_code == 400:
            custom_response_data['error']['type'] = 'bad_request'
        elif response.status_code == 401:
            custom_response_data['error']['type'] = 'authentication_error'
            custom_response_data['error']['message'] = 'Authentication required'
        elif response.status_code == 403:
            custom_response_data['error']['type'] = 'permission_error'
            custom_response_data['error']['message'] = 'Permission denied'
        elif response.status_code == 404:
            custom_response_data['error']['type'] = 'not_found'
            custom_response_data['error']['message'] = 'Resource not found'
        elif response.status_code == 500:
            custom_response_data['error']['type'] = 'server_error'
            custom_response_data['error']['message'] = 'Internal server error'

        return Response(custom_response_data, status=response.status_code)

    return response
