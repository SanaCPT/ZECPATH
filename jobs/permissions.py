from rest_framework.permissions import BasePermission
from accounts.models import User


class IsEmployer(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.user.role != User.EMPLOYER:
            return False

        try:
            employer = request.user.employer_profile

        except Exception:
            return False

        return employer.is_verified