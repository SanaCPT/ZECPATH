from rest_framework import serializers
from .models import Application

from .models import ApplicationStatusHistory

class ApplicationSerializer(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source="job.title",
        read_only=True
    )

    employer_name = serializers.CharField(
        source="job.employer.company_name",
        read_only=True
    )

    ats_score = serializers.FloatField(
        source="ats_score.score",
        read_only=True
    )


    class Meta:
        model = Application

        fields = [
            "id",
            "job",
            "job_title",
            "employer_name",
            "status",
            "ats_score",
            "applied_at",
            "updated_at",
        ]

        read_only_fields = [
            "status",
            "ats_score",
            "applied_at",
            "updated_at",
        ]

class EmployerApplicationSerializer(serializers.ModelSerializer):

    candidate_name = serializers.CharField(
        source="candidate.user.username",
        read_only=True
    )

    candidate_email = serializers.EmailField(
        source="candidate.user.email",
        read_only=True
    )

    job_title = serializers.CharField(
        source="job.title",
        read_only=True
    )

    class Meta:
        model = Application
        fields = [
            "id",
            "candidate_name",
            "candidate_email",
            "job_title",
            "status",
            "applied_at",
            "updated_at",
        ]

class ApplicationStatusUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Application
        fields = [
            "status"
        ]
class ApplicationStatusHistorySerializer(serializers.ModelSerializer):

    changed_by = serializers.CharField(
        source="changed_by.email",
        read_only=True
    )

    class Meta:
        model = ApplicationStatusHistory
        fields = [
            "old_status",
            "new_status",
            "changed_by",
            "changed_at"
        ]

class AppliedJobSerializer(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source="job.title",
        read_only=True
    )

    employer_name = serializers.CharField(
        source="job.employer.company_name",
        read_only=True
    )

    location = serializers.CharField(
        source="job.location",
        read_only=True
    )

    job_type = serializers.CharField(
        source="job.job_type",
        read_only=True
    )

    applied_date = serializers.DateTimeField(
        source="applied_at",
        read_only=True
    )


    class Meta:
        model = Application

        fields = [
            "id",
            "job_title",
            "employer_name",
            "location",
            "job_type",
            "status",
            "applied_date",
        ]