from django.urls import path

from .views import (
    PendingEmployersAPIView,
    ApproveEmployerAPIView,
    AdminUsersAPIView,
    BlockUserAPIView,
    UnblockUserAPIView,
    AdminJobListAPIView,
    AdminJobDisableAPIView,
    AdminJobDeleteAPIView,
    AdminStatisticsAPIView,
    UserGrowthAPIView,
    AuditLogAPIView,
)

urlpatterns = [
path(
    "employers/pending/",
    PendingEmployersAPIView.as_view(),
    name="pending-employers"
),

path(
    "employers/<int:pk>/approve/",
    ApproveEmployerAPIView.as_view(),
    name="approve-employer"
),

path(
    "users/",
    AdminUsersAPIView.as_view(),
    name="admin-users"
),

path(
    "users/<int:pk>/block/",
    BlockUserAPIView.as_view(),
    name="block-user"
),

path(
    "users/<int:pk>/unblock/",
    UnblockUserAPIView.as_view(),
    name="unblock-user"
),
path(
        "jobs/",
        AdminJobListAPIView.as_view(),
        name="admin-job-list"
 ),

path(
        "jobs/<int:pk>/disable/",
        AdminJobDisableAPIView.as_view(),
        name="admin-job-disable"
),

path(
        "jobs/<int:pk>/delete/",
        AdminJobDeleteAPIView.as_view(),
        name="admin-job-delete"
    ),
path(
    "statistics/",
    AdminStatisticsAPIView.as_view(),
    name="admin-statistics"
),

path(
    "user-growth/",
    UserGrowthAPIView.as_view(),
    name="user-growth"
),
path(
    "audit-logs/",
    AuditLogAPIView.as_view(),
    name="audit-logs",
),
]