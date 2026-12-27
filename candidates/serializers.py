from rest_framework import serializers
from .models import Candidates

import os


class CandidateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Candidates
        fields = "__all__"
        read_only_fields = ["user"]

    def validate_experience(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Experience cannot be negative."
            )
        return value

    def validate_expected_salary(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Salary cannot be negative."
            )
        return value


class ResumeUploadSerializer(serializers.ModelSerializer):

    class Meta:
        model = Candidates
        fields = ["resume"]

    def validate_resume(self, value):

        allowed_extensions = [".pdf", ".doc", ".docx"]

        extension = os.path.splitext(value.name)[1].lower()

        if extension not in allowed_extensions:
            raise serializers.ValidationError(
                "Only PDF, DOC and DOCX files are allowed."
            )

        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError(
                "Maximum file size is 5 MB."
            )

        return value

class RecommendedJobSerializer(serializers.Serializer):

    job_id = serializers.IntegerField()

    title = serializers.CharField()

    company = serializers.CharField()

    location = serializers.CharField()

    job_type = serializers.CharField()

    matching_skills = serializers.ListField()

    match_percentage = serializers.IntegerField()