from django.db import models
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.core.cache import cache

from applications.models import Application


class RecruiterAnalyticsService:

    @staticmethod
    def get_funnel_metrics(employer):

        cache_key = f"recruiter_funnel_{employer.id}"

        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return cached_data

        applications = Application.objects.filter(
            job__employer=employer
        )

        total = applications.count()

        applied = applications.filter(
            status="Applied"
        ).count()

        shortlisted = applications.filter(
            status="Shortlisted"
        ).count()

        interview_scheduled = applications.filter(
            status="Interview Scheduled"
        ).count()

        selected = applications.filter(
            status="Selected"
        ).count()

        rejected = applications.filter(
            status="Rejected"
        ).count()

        def percentage(value, base):

            if base == 0:
                return 0

            return round(
                (value / base) * 100,
                2
            )

        data = {
            "total_applications": total,

            "funnel": {
                "applied": applied,
                "shortlisted": shortlisted,
                "interview_scheduled": interview_scheduled,
                "selected": selected,
                "rejected": rejected,
            },

            "conversion_rates": {
                "shortlisted_from_applications": percentage(
                    shortlisted,
                    total
                ),

                "interview_from_shortlisted": percentage(
                    interview_scheduled,
                    shortlisted
                ),

                "selected_from_interviews": percentage(
                    selected,
                    interview_scheduled
                ),

                "selected_from_applications": percentage(
                    selected,
                    total
                ),
            }
        }

        cache.set(
            cache_key,
            data,
            timeout=300
        )

        return data

    @staticmethod
    def get_job_performance(employer):

        jobs = (
            employer.jobs
            .annotate(
                total_applications=Count("applications"),

                applied=Count(
                    "applications",
                    filter=models.Q(
                        applications__status="Applied"
                    )
                ),

                shortlisted=Count(
                    "applications",
                    filter=models.Q(
                        applications__status="Shortlisted"
                    )
                ),

                interview_scheduled=Count(
                    "applications",
                    filter=models.Q(
                        applications__status="Interview Scheduled"
                    )
                ),

                selected=Count(
                    "applications",
                    filter=models.Q(
                        applications__status="Selected"
                    )
                ),

                rejected=Count(
                    "applications",
                    filter=models.Q(
                        applications__status="Rejected"
                    )
                ),
            )
        )

        return [
            {
                "job_id": job.id,
                "job_title": job.title,
                "total_applications": job.total_applications,
                "applied": job.applied,
                "shortlisted": job.shortlisted,
                "interview_scheduled": job.interview_scheduled,
                "selected": job.selected,
                "rejected": job.rejected,
            }
            for job in jobs
        ]

    @staticmethod
    def get_time_based_stats(employer):

        applications = (
            Application.objects
            .filter(
                job__employer=employer
            )
            .annotate(
                date=TruncDate("applied_at")
            )
            .values("date")
            .annotate(
                applications=Count("id")
            )
            .order_by("date")
        )

        return [
            {
                "date": item["date"],
                "applications": item["applications"]
            }
            for item in applications
        ]