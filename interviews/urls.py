from django.urls import path

from .views import (
    CreateInterviewAPIView,
    CandidateInterviewAPIView,
    EvaluateAIAnswerAPIView,
    AIAnswerScoreAPIView
)


urlpatterns = [

    path(
        "create/",
        CreateInterviewAPIView.as_view(),
        name="create-interview"
    ),

    path(
        "candidate/",
        CandidateInterviewAPIView.as_view(),
        name="candidate-interviews"
    ),

    path(
        "answers/<int:answer_id>/evaluate/",
        EvaluateAIAnswerAPIView.as_view(),
        name="evaluate-ai-answer"
    ),

    path(
        "answers/<int:answer_id>/score/",
        AIAnswerScoreAPIView.as_view(),
        name="ai-answer-score"
    ),

]