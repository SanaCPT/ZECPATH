from .models import AuditLog


class AuditLogService:

    @staticmethod
    def log(
        user=None,
        action="CREATE",
        description="",
        model_name=None,
        object_id=None,
        ip_address=None,
        metadata=None,
    ):
        return AuditLog.objects.create(
            user=user,
            action=action,
            description=description,
            model_name=model_name,
            object_id=str(object_id) if object_id is not None else None,
            ip_address=ip_address,
            metadata=metadata or {},
        )

    @staticmethod
    def log_security(
        user=None,
        description="",
        ip_address=None,
        metadata=None,
    ):
        return AuditLogService.log(
            user=user,
            action="ACCESS_DENIED",
            description=description,
            ip_address=ip_address,
            metadata=metadata,
        )

    @staticmethod
    def log_ai(
        user=None,
        description="",
        model_name=None,
        object_id=None,
        metadata=None,
    ):
        return AuditLogService.log(
            user=user,
            action="AI_ACTION",
            description=description,
            model_name=model_name,
            object_id=object_id,
            metadata=metadata,
        )

    @staticmethod
    def log_error(
        user=None,
        description="",
        model_name=None,
        object_id=None,
        metadata=None,
    ):
        return AuditLogService.log(
            user=user,
            action="ERROR",
            description=description,
            model_name=model_name,
            object_id=object_id,
            metadata=metadata,
        )