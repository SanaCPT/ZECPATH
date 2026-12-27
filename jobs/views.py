from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter

from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from django_redis import get_redis_connection

from accounts.permissions import (
    IsEmployer,
    IsCandidate
)

from candidates.models import Candidates

from .models import (
    Job,
    SavedJob
)

from .serializers import JobSerializer
from .filters import JobFilter


def clear_job_cache():

    redis_client = get_redis_connection(
        "default"
    )

    keys = redis_client.keys(
        "active_jobs_list_*"
    )

    if keys:
        redis_client.delete(
            *keys
        )

    cache.delete(
        "latest_jobs"
    )

    cache.delete(
        "featured_jobs"
    )



class JobCreateAPIView(APIView):

    permission_classes = [
        IsEmployer
    ]


    def post(self, request):

        serializer = JobSerializer(
            data=request.data
        )


        if serializer.is_valid():

            serializer.save(
                employer=request.user.employer_profile
            )


            clear_job_cache()


            return Response(
                {
                    "message": "Job created successfully",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )


        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class JobUpdateAPIView(APIView):

    permission_classes = [
        IsEmployer
    ]


    def put(self, request, pk):

        try:

            job = Job.objects.get(
                id=pk,
                employer=request.user.employer_profile
            )


        except Job.DoesNotExist:

            return Response(
                {
                    "message": "Job not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )


        if not request.data:

            return Response(
                {
                    "message":
                    "Please provide at least one field to update."
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        serializer = JobSerializer(
            job,
            data=request.data,
            partial=True
        )


        if serializer.is_valid():

            serializer.save()

            clear_job_cache()


            return Response(
                {
                    "message":
                    "Job updated successfully",
                    "data":
                    serializer.data
                }
            )


        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class JobStatusAPIView(APIView):

    permission_classes = [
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
                    "message":
                    "Job not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )


        is_active = request.data.get(
            "is_active"
        )


        if is_active is None:

            return Response(
                {
                    "message":
                    "Please provide is_active field"
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        job.is_active = is_active
        job.save()


        clear_job_cache()


        return Response(
            {
                "message":
                "Job status updated successfully",
                "is_active":
                job.is_active
            },
            status=status.HTTP_200_OK
        )

class JobListAPIView(generics.ListAPIView):

    serializer_class = JobSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = JobFilter

    search_fields = [
        "title",
        "description",
        "skills",
        "location",
    ]


    def list(self, request, *args, **kwargs):

        params = request.query_params.urlencode()

        cache_key = f"active_jobs_list_{params}"

        cached_data = cache.get(cache_key)

        if cached_data:
            print("CACHE HIT")

            return Response(cached_data)

        print("DATABASE HIT")

        queryset = (
            Job.objects
            .filter(is_active=True)
            .select_related("employer")
            .order_by("-created_at")
        )

        queryset = self.filter_queryset(queryset)


        serializer = self.get_serializer(
            queryset,
            many=True
        )


        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )


        return Response(
            serializer.data
        )


class LatestJobsAPIView(generics.ListAPIView):

    serializer_class = JobSerializer


    def list(self, request, *args, **kwargs):

        cache_key = "latest_jobs"


        cached_data = cache.get(cache_key)


        if cached_data:

            return Response(cached_data)


        jobs = (
            Job.objects
            .filter(is_active=True)
            .select_related("employer")
            .order_by("-created_at")[:10]
        )


        serializer = self.get_serializer(
            jobs,
            many=True
        )


        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )


        return Response(
            serializer.data
        )

class FeaturedJobsAPIView(generics.ListAPIView):

    serializer_class = JobSerializer


    def list(self, request, *args, **kwargs):

        cache_key = "featured_jobs"


        cached_data = cache.get(cache_key)


        if cached_data:

            return Response(cached_data)


        jobs = (
            Job.objects
            .filter(is_active=True)
            .select_related("employer")
            .order_by("-created_at")[:5]
        )


        serializer = self.get_serializer(
            jobs,
            many=True
        )


        cache.set(
            cache_key,
            serializer.data,
            timeout=300
        )


        return Response(
            serializer.data
        )



class JobCloseAPIView(APIView):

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
                    "message":
                    "Job not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )


        job.is_active = False
        job.save()


        clear_job_cache()


        return Response(
            {
                "success": True,
                "message":
                "Hiring closed successfully.",
                "job_id":
                job.id
            },
            status=status.HTTP_200_OK
        )



class SaveJobAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsCandidate
    ]


    def post(self, request, job_id):

        try:

            candidate = Candidates.objects.get(
                user=request.user,
                is_deleted=False
            )


            job = Job.objects.get(
                id=job_id
            )


        except (
            Candidates.DoesNotExist,
            Job.DoesNotExist
        ):

            return Response(
                {
                    "message":
                    "Candidate or Job not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )


        if SavedJob.objects.filter(
            candidate=candidate,
            job=job
        ).exists():

            return Response(
                {
                    "message":
                    "Job already saved."
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        SavedJob.objects.create(
            candidate=candidate,
            job=job
        )


        return Response(
            {
                "message":
                "Job saved successfully."
            },
            status=status.HTTP_201_CREATED
        )