from interviews.models import (
    AIInterviewSession,
    AIQuestion,
    AIQuestionTemplate,
)


class AIQuestionEngine:

    CATEGORY_ORDER = [
        "Introduction",
        "Experience",
        "Skills",
        "Availability",
        "Salary",
    ]

    @classmethod
    def get_questions_for_job(cls, job):
        """
        Return active question templates configured
        for the given job.
        """

        return AIQuestionTemplate.objects.filter(
            jobs=job,
            is_active=True
        ).order_by(
            "question_order",
            "id"
        )

    @classmethod
    def get_next_question(cls, session):
        """
        Find and create the next question for a session.
        """

        existing_count = AIQuestion.objects.filter(
            session=session
        ).count()

        templates = cls.get_questions_for_job(
            session.ai_call.application.job
        )

        if existing_count >= templates.count():
            return None

        template = templates[existing_count]

        question = AIQuestion.objects.create(
            session=session,
            question_text=template.question_text,
            question_order=existing_count + 1
        )

        return question

    @classmethod
    def get_current_question(cls, session):
        """
        Return the latest question asked in the session.
        """

        return AIQuestion.objects.filter(
            session=session
        ).order_by(
            "-question_order"
        ).first()

    @classmethod
    def should_ask_follow_up(cls, answer):
        """
        Basic conditional branching logic.

        A short answer can trigger a follow-up.
        """

        text = (
            answer.answer_text
            or answer.transcript
            or ""
        ).strip()

        return len(text) < 50

    @classmethod
    def get_follow_up_question(cls, answer):
        """
        Generate a configurable follow-up question
        when the candidate's answer is too short.
        """

        if not cls.should_ask_follow_up(answer):
            return None

        session = answer.question.session

        return AIQuestion.objects.create(
            session=session,
            question_text=(
                "Could you provide a little more "
                "detail about that?"
            ),
            question_order=(
                AIQuestion.objects.filter(
                    session=session
                ).count() + 1
            )
        )
