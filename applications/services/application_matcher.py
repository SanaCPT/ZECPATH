from applications.services.ats_engine import calculate_ats_score

from applications.models import ATSScore


def generate_ats_score(application):

    result = calculate_ats_score(
        application.resume_data_snapshot,
        application.job
    )


    ats_score = ATSScore.objects.create(

        application=application,

        score=result["score"],

        matched_skills=result["matched_skills"],

        skill_score=result["skill_score"],

        experience_score=result["experience_score"],

        education_score=result["education_score"]

    )


    return ats_score