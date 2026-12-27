from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import NotificationLog
from .serializers import NotificationLogSerializer


class NotificationLogListAPIView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request):

        logs = NotificationLog.objects.all().order_by(
            "-created_at"
        )

        serializer = NotificationLogSerializer(
            logs,
            many=True
        )

        return Response(
            {
                "success": True,
                "count": logs.count(),
                "notifications": serializer.data
            }
        )