import logging

from rest_framework.views import exception_handler
from rest_framework import status

from audit_logs.services import AuditLogService


logger = logging.getLogger("zecpath")
security_logger = logging.getLogger("security")


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    request = context.get("request")

    user = None
    ip_address = None
    endpoint = None
    method = None

    if request:
        if request.user.is_authenticated:
            user = request.user

        ip_address = request.META.get("REMOTE_ADDR")
        endpoint = request.path
        method = request.method

    # ---------------------------------
    # SECURITY EVENTS
    # ---------------------------------

    if response is not None and response.status_code in [
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    ]:

        security_logger.warning(
            "Security event | status=%s | method=%s | "
            "endpoint=%s | user=%s | ip=%s | error=%s",
            response.status_code,
            method,
            endpoint,
            user,
            ip_address,
            response.data,
        )

        try:
            AuditLogService.log_security(
                user=user,
                description=(
                    f"Unauthorized access attempt: "
                    f"{method} {endpoint}"
                ),
                ip_address=ip_address,
                metadata={
                    "status_code": response.status_code,
                    "endpoint": endpoint,
                    "method": method,
                    "error": response.data,
                },
            )

        except Exception:
            logger.exception(
                "Failed to create security audit log"
            )

    # ---------------------------------
    # GENERAL API ERRORS
    # ---------------------------------

    elif response is not None:

        logger.error(
            "API Error | status=%s | method=%s | "
            "endpoint=%s | error=%s",
            response.status_code,
            method,
            endpoint,
            response.data,
        )

        try:
            AuditLogService.log_error(
                user=user,
                description=str(exc),
                metadata={
                    "status_code": response.status_code,
                    "endpoint": endpoint,
                    "method": method,
                },
            )

        except Exception:
            logger.exception(
                "Failed to create error audit log"
            )

    # ---------------------------------
    # UNHANDLED SERVER ERRORS
    # ---------------------------------

    else:

        logger.exception(
            "Unhandled server exception | "
            "method=%s | endpoint=%s",
            method,
            endpoint,
        )

        try:
            AuditLogService.log_error(
                user=user,
                description=str(exc),
                metadata={
                    "status_code": 500,
                    "endpoint": endpoint,
                    "method": method,
                },
            )

        except Exception:
            logger.exception(
                "Failed to create server error audit log"
            )

    # ---------------------------------
    # STANDARD API RESPONSE
    # ---------------------------------

    if response is not None:

        response.data = {
            "success": False,
            "status_code": response.status_code,
            "message": "Request failed",
            "errors": response.data,
        }

    return response