from django.urls import path
from .views import (
    SignupAPIView,
    LoginAPIView,
    ProfileAPIView,
    AdminDashboardAPIView,
    EmployerDashboardAPIView,
    CandidateDashboardAPIView,
)

urlpatterns = [
    path("signup/", SignupAPIView.as_view(), name="signup"),
    path("login/", LoginAPIView.as_view(), name="login"),
    path("profile/", ProfileAPIView.as_view(), name="profile"),

    path("admin-dashboard/", AdminDashboardAPIView.as_view(), name="admin-dashboard"),
    path("employer-dashboard/", EmployerDashboardAPIView.as_view(), name="employer-dashboard"),
    path("candidate-dashboard/", CandidateDashboardAPIView.as_view(), name="candidate-dashboard"),
]

