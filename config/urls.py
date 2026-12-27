from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/accounts/", include("accounts.urls")),

    path("api/employer/", include("employers.urls")),

    path("api/candidate/", include("candidates.urls")),

    path("api/jobs/", include("jobs.urls")),

    path("api/applications/", include("applications.urls")),

    path("api/interviews/", include("interviews.urls")),

    path("api/admin/", include("admin_panel.urls")),

    path( "api/resume/",include("resume_parser.urls")),

    path( "api/notifications/",include("notifications.urls")),

]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )