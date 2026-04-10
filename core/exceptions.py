from rest_framework.exceptions import APIException


class BusinessRuleException(APIException):
    status_code = 400
    default_detail = "Business rule violation."
    default_code = "business_rule_error"


class ResourceNotFoundException(APIException):
    status_code = 404
    default_detail = "Resource not found."
    default_code = "resource_not_found"