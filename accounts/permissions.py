from rest_framework.permissions import BasePermission
from .models import User


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            getattr(request.user, "is_authenticated", False)
            and request.user.role == User.ADMIN
        )


class IsEmployer(BasePermission):

    def has_permission(self, request, view):

        if not getattr(request.user, "is_authenticated", False):
            return False

        if request.user.role != User.EMPLOYER:
            return False

        try:
            employer = request.user.employer_profile

        except Exception:
            return False

        return employer.is_verified


class IsCandidate(BasePermission):
    def has_permission(self, request, view):
        return (
            getattr(request.user, "is_authenticated", False)
            and request.user.role == User.CANDIDATE
        )