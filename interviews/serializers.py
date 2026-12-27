from rest_framework import serializers

from .models import Interview, AIAnswer


class CandidateInterviewSerializer(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source="application.job.title",
        read_only=True
    )

    company_name = serializers.CharField(
        source="application.job.employer.company_name",
        read_only=True
    )

    application_status = serializers.CharField(
        source="application.status",
        read_only=True
    )


    class Meta:
        model = Interview

        fields = [
            "id",
            "job_title",
            "company_name",
            "application_status",
            "interview_date",
            "interview_type",
            "meeting_link",
            "status",
        ]
class AIAnswerEvaluationSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = AIAnswer

        fields = [
            "id",
            "question",
            "answer_text",
            "transcript",
            "relevance_score",
            "completeness_score",
            "keyword_score",
            "overall_score",
            "confidence_score",
            "ai_annotations",
        ]

        read_only_fields = [
            "relevance_score",
            "completeness_score",
            "keyword_score",
            "overall_score",
            "confidence_score",
            "ai_annotations",
        ]
