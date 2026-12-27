from rest_framework import serializers
from .models import Job
from .models import SavedJob


class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = Job
        fields = "__all__"
        read_only_fields = [
            "employer",
            "created_at",
            "updated_at"
        ]

    def validate_salary(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Salary must be greater than zero."
            )
        return value

    def validate_experience_required(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Experience cannot be negative."
            )
        return value

    def validate_vacancies(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Vacancies must be at least 1."
            )
        return value

    def validate_minimum_ats_score(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError(
                "Minimum ATS score must be between 0 and 100."
            )
        return value

class SavedJobSerializer(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source="job.title",
        read_only=True
    )

    company = serializers.CharField(
        source="job.employer.company_name",
        read_only=True
    )

    location = serializers.CharField(
        source="job.location",
        read_only=True
    )


    class Meta:
        model = SavedJob

        fields = [
            "id",
            "job_title",
            "company",
            "location",
            "created_at"
        ]
