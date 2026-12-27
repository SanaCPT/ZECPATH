from django.urls import path
from .views import home, UserTest, JobList, JobCreate

urlpatterns = [
    path('', home),
    path('user-test/', UserTest.as_view()),
    path('jobs/', JobList.as_view()),
    path('jobs/create/', JobCreate.as_view()),
]