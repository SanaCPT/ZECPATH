from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "user",
        "action",
        "model_name",
        "object_id",
        "ip_address",
        "created_at",
    ]

    list_filter = [
        "action",
        "created_at",
    ]

    search_fields = [
        "user__email",
        "description",
        "model_name",
        "object_id",
        "ip_address",
    ]

    readonly_fields = [
        "user",
        "action",
        "model_name",
        "object_id",
        "description",
        "ip_address",
        "metadata",
        "created_at",
    ]

    ordering = [
        "-created_at"
    ]