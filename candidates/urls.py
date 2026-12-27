from django.urls import path

from .views import (
    CandidateProfileAPIView,
    ResumeUploadAPIView,
    CandidatesListAPIView,
    CandidateDashboardAPIView,
    AppliedJobsAPIView,
    SavedJobsAPIView,
    CandidateInterviewAPIView,
    JobRecommendationAPIView,
    ApplicationTrackingAPIView
)


urlpatterns = [

    path(
        "profile/",
        CandidateProfileAPIView.as_view(),
        name="candidate-profile"
    ),

    path(
        "resume/",
        ResumeUploadAPIView.as_view(),
        name="resume-upload"
    ),

    path(
        "",
        CandidatesListAPIView.as_view(),
        name="candidate-list"
    ),

    path(
        "dashboard/",
        CandidateDashboardAPIView.as_view(),
        name="candidate-dashboard"
    ),

    path(
        "applied-jobs/",
        AppliedJobsAPIView.as_view(),
        name="applied-jobs"
    ),

    path(
        "saved-jobs/",
        SavedJobsAPIView.as_view(),
        name="saved-jobs"
    ),

    path(
        "interviews/",
        CandidateInterviewAPIView.as_view(),
        name="candidate-interviews"
    ),

    path(
        "recommendations/",
        JobRecommendationAPIView.as_view(),
        name="job-recommendations"
    ),

    path(
        "applications/<int:application_id>/tracking/",
        ApplicationTrackingAPIView.as_view(),
        name="application-tracking"
    ),
]