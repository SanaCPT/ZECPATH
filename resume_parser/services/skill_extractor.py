from .skills import SKILLS_LIBRARY


def extract_skills(text):

    skills = []

    text = text.lower()


    for skill in SKILLS_LIBRARY:

        if skill.lower() in text:
            skills.append(skill)


    return skills