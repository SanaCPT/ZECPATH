import django_filters

from .models import Job


class JobFilter(django_filters.FilterSet):

    skills = django_filters.CharFilter(
        field_name="skills",
        lookup_expr="icontains"
    )

    salary_min = django_filters.NumberFilter(
        field_name="salary",
        lookup_expr="gte"
    )

    salary_max = django_filters.NumberFilter(
        field_name="salary",
        lookup_expr="lte"
    )

    class Meta:
        model = Job
        fields = [
            "location",
            "job_type",
            "experience_required",
            "skills",
        ]