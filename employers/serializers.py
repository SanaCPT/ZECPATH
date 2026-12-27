from rest_framework import serializers
from django.db import transaction

from .models import Employer
from accounts.models import User


class EmployerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employer
        fields = "__all__"
        read_only_fields = ["user"]

    def validate_company_name(self, value):
        if len(value) < 3:
            raise serializers.ValidationError(
                "Company name is too short."
            )
        return value


class EmployerSignupSerializer(serializers.Serializer):

    email = serializers.EmailField()

    phone = serializers.CharField(
        max_length=15
    )

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    company_name = serializers.CharField(
        max_length=200
    )

    website = serializers.URLField(
        required=False,
        allow_blank=True
    )

    location = serializers.CharField(
        max_length=150
    )

    industry = serializers.CharField(
        required=False,
        allow_blank=True
    )

    company_domain = serializers.CharField(
        required=False,
        allow_blank=True
    )

    company_size = serializers.CharField(
        required=False,
        allow_blank=True
    )

    description = serializers.CharField(
        required=False,
        allow_blank=True
    )


    def validate_email(self, value):

        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "Email already exists."
            )

        return value


    @transaction.atomic
    def create(self, validated_data):

        # Create User account
        user = User.objects.create_user(
            email=validated_data["email"],
            phone=validated_data["phone"],
            password=validated_data["password"],
            role=User.EMPLOYER
        )


        # Create Employer profile
        employer = Employer.objects.create(
            user=user,
            company_name=validated_data["company_name"],
            website=validated_data.get("website"),
            location=validated_data["location"],
            industry=validated_data.get("industry", ""),
            company_domain=validated_data.get("company_domain", ""),
            company_size=validated_data.get("company_size", ""),
            description=validated_data.get("description", ""),
            is_verified=False
        )


        return employer