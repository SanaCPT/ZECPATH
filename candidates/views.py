from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status, generics

from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend

from .models import Candidates
from .serializers import (
    CandidateSerializer,
    ResumeUploadSerializer
)

from accounts.permissions import IsCandidate

from applications.models import Application
from applications.serializers import (
    AppliedJobSerializer,
    ApplicationStatusHistorySerializer
)

from jobs.models import SavedJob, Job
from jobs.serializers import SavedJobSerializer

from interviews.models import Interview
from interviews.serializers import CandidateInterviewSerializer


# -----------------------------
# Candidate Profile API
# -----------------------------

class CandidateProfileAPIView(APIView):
    permission_classes = [
        IsAuthenticated
    ]

    def post(self, request):

        if Candidates.objects.filter(
                user=request.user
        ).exists():
            return Response(
                {
                    "message": "Profile already exists"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = CandidateSerializer(
            data=request.data
        )

        if serializer.is_valid():
            serializer.save(
                user=request.user
            )

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def get(self, request):

        candidate = get_object_or_404(
            Candidates,
            user=request.user
        )

        serializer = CandidateSerializer(
            candidate
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def put(self, request):

        candidate = get_object_or_404(
            Candidates,
            user=request.user
        )

        serializer = CandidateSerializer(
            candidate,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def patch(self, request):

        return self.put(request)

    def delete(self, request):

        candidate = get_object_or_404(
            Candidates,
            user=request.user
        )

        candidate.is_deleted = True
        candidate.save()

        return Response(
            {
                "message": "Profile deleted successfully."
            },
            status=status.HTTP_204_NO_CONTENT
        )


# -----------------------------
# Resume Upload API
# -----------------------------

class ResumeUploadAPIView(APIView):
    permission_classes = [
        IsAuthenticated
    ]

    def post(self, request):
        candidate = get_object_or_404(
            Candidates,
            user=request.user,
            is_deleted=False
        )

        serializer = ResumeUploadSerializer(
            candidate,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "message":
                        "Resume uploaded successfully.",

                    "resume":
                        serializer.data["resume"]
                },
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# -----------------------------
# Candidate List API
# -----------------------------

class CandidatesListAPIView(generics.ListAPIView):

    queryset = Candidates.objects.filter(
        is_deleted=False
    ).select_related(
        "user"
    ).order_by(
        "-created_at"
    )

    serializer_class = CandidateSerializer

    permission_classes = [
        IsAuthenticated
    ]

    filter_backends = [
        DjangoFilterBackend
    ]

    filterset_fields = [
        "city",
        "country",
        "experience"
    ]

# -----------------------------
# Candidate Dashboard
# -----------------------------

class CandidateDashboardAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request):
        candidate = get_object_or_404(
            Candidates,
            user=request.user,
            is_deleted=False
        )

        applications = Application.objects.filter(
            candidate=candidate
        )

        return Response(
            {

                "total_applications":
                    applications.count(),

                "applied":
                    applications.filter(
                        status="Applied"
                    ).count(),

                "shortlisted":
                    applications.filter(
                        status="Shortlisted"
                    ).count(),

                "interview_scheduled":
                    applications.filter(
                        status="Interview Scheduled"
                    ).count(),

                "selected":
                    applications.filter(
                        status="Selected"
                    ).count(),

                "rejected":
                    applications.filter(
                        status="Rejected"
                    ).count(),

            }
        )


# -----------------------------
# Applied Jobs
# -----------------------------

class AppliedJobsAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request):
        candidate = get_object_or_404(
            Candidates,
            user=request.user,
            is_deleted=False
        )

        applications = Application.objects.filter(
            candidate=candidate
        ).select_related(
            "job",
            "job__employer"
        )

        serializer = AppliedJobSerializer(
            applications,
            many=True
        )

        return Response(
            {
                "total_applied_jobs":
                    applications.count(),

                "applications":
                    serializer.data
            }
        )


# -----------------------------
# Saved Jobs
# -----------------------------

class SavedJobsAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request):
        candidate = get_object_or_404(
            Candidates,
            user=request.user
        )

        saved_jobs = SavedJob.objects.filter(
            candidate=candidate
        )

        serializer = SavedJobSerializer(
            saved_jobs,
            many=True
        )

        return Response(
            {
                "total_saved_jobs":
                    saved_jobs.count(),

                "saved_jobs":
                    serializer.data
            }
        )


# -----------------------------
# Candidate Interviews
# -----------------------------

class CandidateInterviewAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request):
        candidate = get_object_or_404(
            Candidates,
            user=request.user,
            is_deleted=False
        )

        interviews = Interview.objects.filter(
            application__candidate=candidate
        )

        serializer = CandidateInterviewSerializer(
            interviews,
            many=True
        )

        return Response(
            {
                "total_interviews":
                    interviews.count(),

                "interviews":
                    serializer.data
            }
        )


# -----------------------------
# Job Recommendation
# -----------------------------

class JobRecommendationAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request):

        candidate = get_object_or_404(
            Candidates,
            user=request.user,
            is_deleted=False
        )

        candidate_skills = set(
            x.strip().lower()
            for x in candidate.skills.split(",")
        )

        jobs = Job.objects.filter(
            is_active=True
        )

        recommendations = []

        for job in jobs:

            job_skills = set(
                x.strip().lower()
                for x in job.skills.split(",")
            )

            matched = (
                    candidate_skills &
                    job_skills
            )

            if matched:
                score = int(
                    len(matched)
                    /
                    len(job_skills)
                    *
                    100
                )

                recommendations.append(
                    {
                        "job_id": job.id,
                        "title": job.title,
                        "company": job.employer.company_name,
                        "location": job.location,
                        "job_type": job.job_type,
                        "matching_skills": list(matched),
                        "match_percentage": score
                    }
                )

        recommendations.sort(
            key=lambda x: x["match_percentage"],
            reverse=True
        )

        return Response(
            {
                "total_recommendations":
                    len(recommendations),

                "recommended_jobs":
                    recommendations[:10]
            }
        )


# -----------------------------
# Application Tracking
# -----------------------------

class ApplicationTrackingAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(
            self,
            request,
            application_id
    ):
        candidate = get_object_or_404(
            Candidates,
            user=request.user,
            is_deleted=False
        )

        application = get_object_or_404(
            Application,
            id=application_id,
            candidate=candidate
        )

        history = application.status_history.all()

        serializer = ApplicationStatusHistorySerializer(
            history,
            many=True
        )

        return Response(
            {
                "application_id":
                    application.id,

                "job":
                    application.job.title,

                "company":
                    application.job.employer.company_name,

                "current_status":
                    application.status,

                "timeline":
                    serializer.data
            }
        )