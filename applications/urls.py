from django.urls import path

from .views import (
    ApplyJobAPIView,
    ApplicationListAPIView,
    EmployerApplicationListAPIView,
    ApplicationStatusUpdateAPIView,
    ApplicationHistoryAPIView,
    BatchProcessApplicationsAPIView,
    CandidateReportView,
    RecruiterFunnelAnalyticsAPIView,
)


urlpatterns = [

    path(
        "jobs/<int:job_id>/apply/",
        ApplyJobAPIView.as_view(),
        name="apply-job"
    ),

    path(
        "",
        ApplicationListAPIView.as_view(),
        name="application-list"
    ),

    path(
        "employer/",
        EmployerApplicationListAPIView.as_view(),
        name="employer-applications"
    ),

    path(
        "<int:application_id>/status/",
        ApplicationStatusUpdateAPIView.as_view(),
        name="update-application-status"
    ),

    path(
        "<int:application_id>/history/",
         ApplicationHistoryAPIView.as_view()
    ),
path(
    "process/",
    BatchProcessApplicationsAPIView.as_view(),
    name="batch-process-applications",
),
path(
        "reports/<int:application_id>/",
        CandidateReportView.as_view(),
        name="candidate-report"
    ),
path(
    "analytics/funnel/",
    RecruiterFunnelAnalyticsAPIView.as_view(),
    name="recruiter-funnel-analytics"
),
]