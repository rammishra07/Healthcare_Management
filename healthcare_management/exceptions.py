from rest_framework import status
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """Normalize DRF error responses into a predictable JSON envelope."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    code = getattr(exc, "default_code", "error")
    if response.status_code == status.HTTP_404_NOT_FOUND:
        message = "The requested resource was not found."
    elif response.status_code == status.HTTP_401_UNAUTHORIZED:
        message = "Authentication credentials were not provided or are invalid."
    elif response.status_code == status.HTTP_403_FORBIDDEN:
        message = "You do not have permission to perform this action."
    elif response.status_code == status.HTTP_400_BAD_REQUEST:
        message = "Validation failed."
    else:
        message = "Request could not be processed."

    response.data = {
        "error": {
            "status": response.status_code,
            "code": str(code),
            "message": message,
            "details": response.data,
        }
    }
    return response
