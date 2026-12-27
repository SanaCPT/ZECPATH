from django.urls import path

from .views import NotificationLogListAPIView


urlpatterns = [

    path(
        "",
        NotificationLogListAPIView.as_view(),
        name="notification-logs"
    ),

]