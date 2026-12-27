from django.urls import path
from .views import (
    JobCreateAPIView,
    JobUpdateAPIView,
    JobStatusAPIView,
    JobListAPIView,
    LatestJobsAPIView,
    FeaturedJobsAPIView,
    JobCloseAPIView,
    SaveJobAPIView
)

urlpatterns = [

    path(
        "",
        JobListAPIView.as_view()
    ),

    path(
        "latest/",
        LatestJobsAPIView.as_view()
    ),

    path(
        "featured/",
        FeaturedJobsAPIView.as_view()
    ),

    path(
        "create/",
        JobCreateAPIView.as_view()
    ),

    path(
        "<int:pk>/update/",
        JobUpdateAPIView.as_view()
    ),

    path(
        "<int:pk>/status/",
        JobStatusAPIView.as_view()
    ),
    path(
        "<int:pk>/close/",
         JobCloseAPIView.as_view()
    ),
    path(
        "<int:job_id>/save/",
         SaveJobAPIView.as_view(),
         name="save-job"
    ),
]