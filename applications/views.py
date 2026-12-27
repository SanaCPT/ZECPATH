from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import (
    Application,
    ApplicationStatusHistory,
    AICandidateReport
)

from .serializers import (
    ApplicationSerializer,
    EmployerApplicationSerializer,
    ApplicationStatusHistorySerializer
)

from jobs.models import Job

from accounts.permissions import (
    IsCandidate,
    IsEmployer
)

from .workflow import can_change_status

from .services.application_matcher import generate_ats_score
from .services.automation import AutomationService
from .services.recruiter_analytics import (
    RecruiterAnalyticsService
)

from notifications.tasks import (
    send_application_submitted_email_task
)

from resume_parser.models import Resume


class ApplyJobAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def post(self, request, job_id):

        candidate = request.user.candidate_profile

        try:
            job = Job.objects.get(
                id=job_id
            )

        except Job.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Job not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if not job.is_active:
            return Response(
                {
                    "success": False,
                    "message": "This job is no longer active."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if Application.objects.filter(
            candidate=candidate,
            job=job
        ).exists():

            return Response(
                {
                    "success": False,
                    "message": "You have already applied for this job."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        resume = (
            Resume.objects
            .filter(
                candidate=candidate.user
            )
            .order_by(
                "-uploaded_at"
            )
            .first()
        )

        if not resume:
            return Response(
                {
                    "success": False,
                    "message": "Please upload a resume before applying."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        application = Application.objects.create(
            candidate=candidate,
            job=job,
            resume_snapshot=resume.file
        )

        send_application_submitted_email_task.delay(
            candidate.user.email,
            job.title
        )

        ats_result = generate_ats_score(
            application
        )

        if ats_result:
            AutomationService.process(
                application
            )

        serializer = ApplicationSerializer(
            application
        )

        return Response(
            {
                "success": True,
                "message": "Job application submitted successfully.",
                "data": serializer.data,
                "ats_score": (
                    ats_result.score
                    if ats_result
                    else None
                ),
                "matched_skills": (
                    ats_result.matched_skills
                    if ats_result
                    else []
                )
            },
            status=status.HTTP_201_CREATED
        )


class ApplicationListAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]

    def get(self, request):

        candidate = request.user.candidate_profile

        applications = Application.objects.filter(
            candidate=candidate
        ).select_related(
            "job"
        ).order_by(
            "-applied_at"
        )

        serializer = ApplicationSerializer(
            applications,
            many=True
        )

        return Response(
            {
                "success": True,
                "count": applications.count(),
                "applications": serializer.data
            },
            status=status.HTTP_200_OK
        )


class EmployerApplicationListAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def get(self, request):

        employer = request.user.employer_profile

        applications = Application.objects.filter(
            job__employer=employer
        ).select_related(
            "job",
            "candidate__user"
        )

        status_filter = request.query_params.get(
            "status"
        )

        if status_filter:
            applications = applications.filter(
                status=status_filter
            )

        search = request.query_params.get(
            "search"
        )

        if search:
            applications = applications.filter(
                candidate__skills__icontains=search
            )

        applications = applications.order_by(
            "-applied_at"
        )

        serializer = EmployerApplicationSerializer(
            applications,
            many=True
        )

        return Response(
            {
                "success": True,
                "count": applications.count(),
                "applications": serializer.data
            },
            status=status.HTTP_200_OK
        )


class ApplicationStatusUpdateAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def patch(self, request, application_id):

        employer = request.user.employer_profile

        try:
            application = Application.objects.get(
                id=application_id,
                job__employer=employer
            )

        except Application.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Application not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        new_status = request.data.get(
            "status"
        )

        if not new_status:
            return Response(
                {
                    "success": False,
                    "message": "Status field is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        valid_statuses = [
            choice[0]
            for choice in Application.STATUS_CHOICES
        ]

        if new_status not in valid_statuses:
            return Response(
                {
                    "success": False,
                    "message": "Invalid status."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        old_status = application.status

        if not can_change_status(
            old_status,
            new_status
        ):
            return Response(
                {
                    "success": False,
                    "message": (
                        f"Cannot move from "
                        f"{old_status} to {new_status}"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        application.status = new_status
        application.save()

        ApplicationStatusHistory.objects.create(
            application=application,
            old_status=old_status,
            new_status=new_status,
            changed_by=request.user
        )

        return Response(
            {
                "success": True,
                "message": "Application status updated successfully.",
                "old_status": old_status,
                "new_status": new_status
            },
            status=status.HTTP_200_OK
        )


class ApplicationHistoryAPIView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request, application_id):

        try:
            application = Application.objects.get(
                id=application_id
            )

        except Application.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Application not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        history = application.status_history.all().order_by(
            "-changed_at"
        )

        serializer = ApplicationStatusHistorySerializer(
            history,
            many=True
        )

        return Response(
            {
                "success": True,
                "history": serializer.data
            },
            status=status.HTTP_200_OK
        )


class BatchProcessApplicationsAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def post(self, request):

        applications = Application.objects.filter(
            status="Applied",
            ats_score__isnull=False
        )

        processed = 0

        for application in applications.iterator():

            AutomationService.process(
                application
            )

            processed += 1

        return Response(
            {
                "success": True,
                "processed": processed
            }
        )


class CandidateReportView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def get(self, request, application_id):

        try:
            application = (
                Application.objects
                .select_related(
                    "job",
                    "candidate__user"
                )
                .get(
                    id=application_id,
                    job__employer=request.user.employer_profile
                )
            )

        except Application.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Application not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            report = AICandidateReport.objects.get(
                application=application
            )

        except AICandidateReport.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Candidate report not generated yet."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "success": True,
                "report": report.report_data
            },
            status=status.HTTP_200_OK
        )


class RecruiterFunnelAnalyticsAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def get(self, request):

        employer = request.user.employer_profile

        funnel_metrics = (
            RecruiterAnalyticsService
            .get_funnel_metrics(employer)
        )

        job_performance = (
            RecruiterAnalyticsService
            .get_job_performance(employer)
        )

        return Response(
            {
                "success": True,
                "analytics": {
                    "funnel": funnel_metrics,
                    "job_performance": job_performance,
                }
            },
            status=status.HTTP_200_OK
        )