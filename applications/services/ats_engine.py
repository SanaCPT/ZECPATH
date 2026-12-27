def calculate_skill_score(
    candidate_skills,
    job_skills
):

    candidate = {
        skill.lower().strip()
        for skill in candidate_skills
    }


    job = {
        skill.lower().strip()
        for skill in job_skills.split(",")
        if skill.strip()
    }


    matched_skills = list(
        candidate.intersection(job)
    )


    if not job:
        return 0, matched_skills


    score = (
        len(matched_skills)
        /
        len(job)
    ) * 100


    return round(score, 2), matched_skills



def calculate_experience_score(
    candidate_experience,
    required_experience
):

    if required_experience == 0:
        return 100


    if candidate_experience >= required_experience:
        return 100


    return round(
        (
            candidate_experience /
            required_experience
        ) * 100,
        2
    )



def calculate_education_score(
    candidate_education,
    required_education=None
):

    if not required_education:
        return 100


    if isinstance(candidate_education, list):

        candidate_education = " ".join(
            candidate_education
        )


    if candidate_education.lower() in required_education.lower():

        return 100


    return 50



def calculate_ats_score(
    resume_data,
    job
):

    skill_score, matched_skills = calculate_skill_score(

        resume_data.get(
            "skills",
            []
        ),

        job.skills
    )


    experience_score = calculate_experience_score(

        resume_data.get(
            "experience_years",
            0
        ),

        job.experience_required
    )


    education_score = calculate_education_score(

        resume_data.get(
            "education",
            []
        )
    )


    final_score = (

        skill_score * 0.6

        +

        experience_score * 0.2

        +

        education_score * 0.2

    )


    return {

        "score": round(
            final_score,
            2
        ),

        "matched_skills": matched_skills,

        "skill_score": skill_score,

        "experience_score": experience_score,

        "education_score": education_score

    }