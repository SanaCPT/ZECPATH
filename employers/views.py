from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Employer
from .serializers import EmployerSerializer

from accounts.permissions import IsEmployer
from jobs.models import Job
from jobs.serializers import JobSerializer


from applications.models import Application
from applications.serializers import EmployerApplicationSerializer
from rest_framework import status

from .serializers import EmployerSignupSerializer
class EmployerProfileAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        if Employer.objects.filter(user=request.user).exists():
            return Response(
                {
                    "message": "Profile already exists"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = EmployerSerializer(data=request.data)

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

        employer = get_object_or_404(
            Employer,
            user=request.user,
            is_deleted=False
        )

        serializer = EmployerSerializer(employer)

        return Response(serializer.data)


    def put(self, request):

        employer = get_object_or_404(
            Employer,
            user=request.user,
            is_deleted=False
        )

        serializer = EmployerSerializer(
            employer,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data
            )

        return Response(
            serializer.errors
        )


    def delete(self, request):

        employer = get_object_or_404(
            Employer,
            user=request.user,
            is_deleted=False
        )

        employer.is_deleted = True
        employer.save()

        return Response(
            {
                "message": "Employer profile deleted successfully."
            }
        )



# ==============================
# Day 20 - Employer Job Dashboard
# ==============================

class EmployerJobListAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]


    def get(self, request):

        employer = request.user.employer_profile


        jobs = Job.objects.filter(
            employer=employer
        ).order_by(
            "-created_at"
        )


        serializer = JobSerializer(
            jobs,
            many=True
        )


        return Response(
            {
                "success": True,
                "count": jobs.count(),
                "jobs": serializer.data
            },
            status=status.HTTP_200_OK
        )

class EmployerJobCloseAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def patch(self, request, pk):

        try:
            job = Job.objects.get(
                id=pk,
                employer=request.user.employer_profile
            )

        except Job.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Job not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )


        job.is_active = False
        job.save()


        return Response(
            {
                "success": True,
                "message": "Hiring closed successfully.",
                "job_id": job.id
            },
            status=status.HTTP_200_OK
        )

class EmployerDashboardAnalyticsAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def get(self, request):

        employer = request.user.employer_profile


        # Total jobs created by employer
        total_jobs = Job.objects.filter(
            employer=employer
        ).count()


        # All applications for employer jobs
        applications = Application.objects.filter(
            job__employer=employer
        )


        total_applications = applications.count()


        shortlisted = applications.filter(
            status="Shortlisted"
        ).count()


        selected = applications.filter(
            status="Selected"
        ).count()


        if total_applications > 0:
            shortlist_ratio = (
                shortlisted / total_applications
            ) * 100
        else:
            shortlist_ratio = 0


        return Response(
            {
                "success": True,
                "analytics": {
                    "total_jobs": total_jobs,
                    "total_applications": total_applications,
                    "shortlisted": shortlisted,
                    "selected": selected,
                    "shortlist_ratio": f"{shortlist_ratio:.2f}%"
                }
            },
            status=status.HTTP_200_OK
        )
class EmployerApplicationsAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsEmployer
    ]

    def get(self, request, job_id):

        applications = Application.objects.filter(
            job__employer__user=request.user,
            job_id=job_id
        ).select_related(
            "candidate",
            "candidate__user",
            "job"
        )

        serializer = EmployerApplicationSerializer(
            applications,
            many=True
        )

        return Response(
            {
                "total_applications": applications.count(),
                "applications": serializer.data
            }
        )

class EmployerSignupAPIView(APIView):

    permission_classes = []

    def post(self, request):

        serializer = EmployerSignupSerializer(
            data=request.data
        )

        if serializer.is_valid():

            employer = serializer.save()

            return Response(
                {
                    "success": True,
                    "message": "Employer registered successfully. Waiting for admin approval.",
                    "company": employer.company_name
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )