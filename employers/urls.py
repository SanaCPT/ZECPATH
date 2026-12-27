from django.urls import path

from .views import (
    EmployerProfileAPIView,
    EmployerJobListAPIView,
    EmployerJobCloseAPIView,
    EmployerDashboardAnalyticsAPIView,
    EmployerApplicationsAPIView,
    EmployerSignupAPIView,
)


urlpatterns = [

    path(
        "profile/",
        EmployerProfileAPIView.as_view()
    ),

    path(
        "jobs/",
        EmployerJobListAPIView.as_view()
    ),

    path(
        "jobs/<int:pk>/close/",
        EmployerJobCloseAPIView.as_view()
    ),
    path(
       "dashboard/analytics/",
        EmployerDashboardAnalyticsAPIView.as_view()
    ),
    path(
         "jobs/<int:job_id>/applications/",
          EmployerApplicationsAPIView.as_view(),
          name="employer-applications"
),
    path(
        "signup/",
        EmployerSignupAPIView.as_view(),
        name="employer-signup"
    ),
]