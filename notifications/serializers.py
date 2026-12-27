from rest_framework import serializers

from .models import NotificationLog


class NotificationLogSerializer(serializers.ModelSerializer):

    class Meta:
        model = NotificationLog

        fields = [
            "id",
            "event",
            "email",
            "subject",
            "message",
            "status",
            "sent_at",
            "created_at",
        ]