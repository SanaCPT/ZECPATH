from rest_framework import serializers

from employers.models import Employer
from accounts.models import User


class EmployerApprovalSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employer
        fields = [
            "id",
            "company_name",
            "location",
            "industry",
            "company_size",
            "website",
            "is_verified",
            "created_at",
        ]


class AdminUserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "phone",
            "role",
            "is_active",
            "is_verified",
            "created_at",
        ]