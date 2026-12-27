from django.utils import timezone

from applications.models import AICandidateReport


def generate_candidate_report(application):

    # -----------------------------
    # ATS DATA
    # -----------------------------

    ats = None

    try:
        ats = application.ats_score
    except Exception:
        pass

    ats_score = ats.score if ats else 0

    matched_skills = (
        ats.matched_skills
        if ats
        else []
    )

    skill_score = (
        ats.skill_score
        if ats
        else 0
    )

    experience_score = (
        ats.experience_score
        if ats
        else 0
    )

    education_score = (
        ats.education_score
        if ats
        else 0
    )

    # -----------------------------
    # AI INTERVIEW DATA
    # -----------------------------

    ai_scores = []

    ai_call = (
        application.ai_calls
        .filter(status="Completed")
        .order_by("-created_at")
        .first()
    )

    if ai_call:

        try:
            session = ai_call.session

            for question in session.questions.all():

                try:
                    answer = question.answer

                    ai_scores.append({
                        "overall": answer.overall_score,
                        "relevance": answer.relevance_score,
                        "completeness": answer.completeness_score,
                        "keyword": answer.keyword_score,
                        "confidence": answer.confidence_score,
                    })

                except Exception:
                    continue

        except Exception:
            pass

    # -----------------------------
    # AI SCORE CALCULATION
    # -----------------------------

    if ai_scores:

        ai_interview_score = (
            sum(
                score["overall"]
                for score in ai_scores
            )
            / len(ai_scores)
        )

    else:

        ai_interview_score = None

    # -----------------------------
    # STRENGTHS
    # -----------------------------

    strengths = []

    if skill_score >= 70:
        strengths.append(
            "Strong technical skill match"
        )

    if experience_score >= 70:
        strengths.append(
            "Good relevant experience"
        )

    if ai_interview_score is not None:

        if ai_interview_score >= 70:
            strengths.append(
                "Strong AI interview performance"
            )

    # -----------------------------
    # RISKS
    # -----------------------------

    risks = []

    if education_score < 50:
        risks.append(
            "Education score is below the expected threshold"
        )

    if ats_score < 60:
        risks.append(
            "Low ATS compatibility"
        )

    if ai_interview_score is None:
        risks.append(
            "AI interview score is not available"
        )

    elif ai_interview_score < 60:
        risks.append(
            "Low AI interview performance"
        )

    # -----------------------------
    # OVERALL SCORE
    # -----------------------------

    if ai_interview_score is not None:

        overall_score = (
            ats_score * 0.5
            + ai_interview_score * 0.5
        )

    else:

        overall_score = ats_score

    # -----------------------------
    # RECOMMENDATION
    # -----------------------------

    if overall_score >= 75:

        recommendation = "SHORTLIST"

    elif overall_score >= 50:

        recommendation = "REVIEW"

    else:

        recommendation = "REJECT"

    # -----------------------------
    # REPORT DATA
    # -----------------------------

    report_data = {

        "candidate": {
            "email": (
                application
                .candidate
                .user
                .email
            )
        },

        "job": {
            "title": application.job.title
        },

        "ats": {
            "score": ats_score,
            "matched_skills": matched_skills,
            "skill_score": skill_score,
            "experience_score": experience_score,
            "education_score": education_score,
        },

        "ai_interview": {
            "score": ai_interview_score,
            "answer_count": len(ai_scores),
            "scores": ai_scores,
        },

        "strengths": strengths,

        "risks": risks,

        "overall_score": round(
            overall_score,
            2
        ),

        "recommendation": recommendation,

        "generated_at": timezone.now().isoformat(),
    }

    # -----------------------------
    # SAVE REPORT
    # -----------------------------

    report, created = (
        AICandidateReport.objects.update_or_create(

            application=application,

            defaults={
                "report_data": report_data
            }
        )
    )

    return report