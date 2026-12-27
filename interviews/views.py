from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from accounts.permissions import IsEmployer, IsCandidate

from applications.models import Application

from .models import Interview, AIAnswer
from .serializers import (
    CandidateInterviewSerializer,
    AIAnswerEvaluationSerializer
)
from interviews.services.answer_evaluator import (
    AnswerEvaluationService
)


class CreateInterviewAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def post(self, request):

        application_id = request.data.get(
            "application"
        )

        try:

            application = Application.objects.get(
                id=application_id,
                job__employer=request.user.employer_profile
            )

        except Application.DoesNotExist:

            return Response(
                {
                    "message": "Application not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )


        # Only shortlisted candidates
        # can receive an interview

        if application.status != "Shortlisted":

            return Response(
                {
                    "message": (
                        "Interview can only be "
                        "scheduled for shortlisted "
                        "applications."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        # Prevent duplicate interview

        if hasattr(application, "interview"):

            return Response(
                {
                    "message": "Interview already scheduled."
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        interview = Interview.objects.create(
            application=application,
            interview_date=request.data.get(
                "interview_date"
            ),
            interview_type=request.data.get(
                "interview_type",
                "Online"
            ),
            meeting_link=request.data.get(
                "meeting_link"
            )
        )


        # Update application status

        application.status = "Interview Scheduled"

        application.save()


        return Response(
            {
                "message": (
                    "Interview scheduled successfully."
                ),
                "interview_id": interview.id
            },
            status=status.HTTP_201_CREATED
        )


class CandidateInterviewAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]


    def get(self, request):

        candidate = request.user.candidate_profile


        interviews = Interview.objects.filter(
            application__candidate=candidate
        ).select_related(
            "application",
            "application__job",
            "application__job__employer"
        )


        serializer = CandidateInterviewSerializer(
            interviews,
            many=True
        )


        return Response(
            {
                "success": True,
                "count": interviews.count(),
                "interviews": serializer.data
            }
        )
class EvaluateAIAnswerAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def post(self, request, answer_id):

        try:
            answer = AIAnswer.objects.select_related(
                "question__session__ai_call__application"
            ).get(
                id=answer_id
            )

        except AIAnswer.DoesNotExist:

            return Response(
                {
                    "message": "Answer not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        application = (
            answer.question.session
            .ai_call.application
        )

        if application.candidate != request.user.candidate_profile:

            return Response(
                {
                    "message": "You do not have access to this answer."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        expected_keywords = request.data.get(
            "expected_keywords",
            []
        )

        evaluated_answer = (
            AnswerEvaluationService.evaluate(
                answer,
                expected_keywords=expected_keywords
            )
        )

        serializer = AIAnswerEvaluationSerializer(
            evaluated_answer
        )

        return Response(
            {
                "success": True,
                "message": "Answer evaluated successfully.",
                "evaluation": serializer.data
            },
            status=status.HTTP_200_OK
        )


class AIAnswerScoreAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request, answer_id):

        try:
            answer = AIAnswer.objects.select_related(
                "question__session__ai_call__application"
            ).get(
                id=answer_id
            )

        except AIAnswer.DoesNotExist:

            return Response(
                {
                    "message": "Answer not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        application = (
            answer.question.session
            .ai_call.application
        )

        if application.candidate != request.user.candidate_profile:

            return Response(
                {
                    "message": "You do not have access to this answer."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        return Response(
            {
                "success": True,
                "answer_id": answer.id,
                "relevance_score": answer.relevance_score,
                "completeness_score": (
                    answer.completeness_score
                ),
                "keyword_score": answer.keyword_score,
                "overall_score": answer.overall_score,
                "confidence_score": (
                    answer.confidence_score
                ),
                "ai_annotations": answer.ai_annotations
            },
            status=status.HTTP_200_OK
        )