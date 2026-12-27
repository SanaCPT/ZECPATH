from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from django.db.models import Count
from django.db.models.functions import TruncMonth

from employers.models import Employer
from candidates.models import Candidates
from jobs.models import Job
from applications.models import Application
from accounts.models import User

from jobs.serializers import JobSerializer

from .permissions import IsAdmin
from .serializers import (
    EmployerApprovalSerializer,
    AdminUserSerializer,
)
from .models import AuditLog


class PendingEmployersAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        employers = Employer.objects.filter(
            is_verified=False,
            is_deleted=False
        ).order_by("-created_at")

        serializer = EmployerApprovalSerializer(
            employers,
            many=True
        )

        return Response(
            {
                "success": True,
                "count": employers.count(),
                "employers": serializer.data
            },
            status=status.HTTP_200_OK
        )


class ApproveEmployerAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def patch(self, request, pk):

        employer = get_object_or_404(
            Employer,
            pk=pk,
            is_deleted=False
        )

        employer.is_verified = True
        employer.save()

        AuditLog.objects.create(
            admin=request.user,
            action=f"Approved employer: {employer.company_name}"
        )

        serializer = EmployerApprovalSerializer(
            employer
        )

        return Response(
            {
                "success": True,
                "message": "Employer approved successfully.",
                "employer": serializer.data
            },
            status=status.HTTP_200_OK
        )


class AdminUsersAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        users = User.objects.all().order_by("-created_at")

        serializer = AdminUserSerializer(
            users,
            many=True
        )

        return Response(
            {
                "success": True,
                "count": users.count(),
                "users": serializer.data
            },
            status=status.HTTP_200_OK
        )


class BlockUserAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def patch(self, request, pk):

        user = get_object_or_404(
            User,
            pk=pk
        )

        if user == request.user:
            return Response(
                {
                    "success": False,
                    "message": "You cannot block your own account."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if user.role == User.ADMIN:
            return Response(
                {
                    "success": False,
                    "message": "Admin accounts cannot be blocked."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        user.is_active = False
        user.save()


        AuditLog.objects.create(
            admin=request.user,
            action=f"Blocked user: {user.email}"
        )


        return Response(
            {
                "success": True,
                "message": "User blocked successfully."
            },
            status=status.HTTP_200_OK
        )


class UnblockUserAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def patch(self, request, pk):

        user = get_object_or_404(
            User,
            pk=pk
        )

        user.is_active = True
        user.save()


        AuditLog.objects.create(
            admin=request.user,
            action=f"Unblocked user: {user.email}"
        )


        return Response(
            {
                "success": True,
                "message": "User unblocked successfully."
            },
            status=status.HTTP_200_OK
        )


class AdminJobListAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        jobs = Job.objects.all().order_by("-created_at")

        serializer = JobSerializer(
            jobs,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class AdminJobDisableAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def patch(self, request, pk):

        job = get_object_or_404(
            Job,
            id=pk
        )

        job.is_active = False
        job.save()


        AuditLog.objects.create(
            admin=request.user,
            action=f"Disabled job: {job.title}"
        )


        return Response(
            {
                "success": True,
                "message": "Job disabled successfully"
            },
            status=status.HTTP_200_OK
        )


class AdminJobDeleteAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def delete(self, request, pk):

        job = get_object_or_404(
            Job,
            id=pk
        )

        job_title = job.title

        job.delete()


        AuditLog.objects.create(
            admin=request.user,
            action=f"Deleted job: {job_title}"
        )


        return Response(
            {
                "success": True,
                "message": "Job removed successfully"
            },
            status=status.HTTP_200_OK
        )


class AdminStatisticsAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        data = {

            "total_users": User.objects.count(),

            "total_candidates": Candidates.objects.filter(
                is_deleted=False
            ).count(),

            "total_employers": Employer.objects.filter(
                is_deleted=False
            ).count(),

            "total_jobs": Job.objects.count(),

            "total_active_jobs": Job.objects.filter(
                is_active=True
            ).count(),

            "total_applications": Application.objects.count(),
        }


        return Response(
            data,
            status=status.HTTP_200_OK
        )


class UserGrowthAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        growth = (
            User.objects
            .annotate(
                month=TruncMonth("created_at")
            )
            .values("month")
            .annotate(
                total_users=Count("id")
            )
            .order_by("month")
        )


        return Response(
            growth,
            status=status.HTTP_200_OK
        )


class AuditLogAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        logs = AuditLog.objects.select_related(
            "admin"
        ).order_by("-created_at")


        data = []

        for log in logs:

            data.append(
                {
                    "admin": log.admin.email,
                    "action": log.action,
                    "created_at": log.created_at
                }
            )


        return Response(
            {
                "success": True,
                "count": len(data),
                "logs": data
            },
            status=status.HTTP_200_OK
        )