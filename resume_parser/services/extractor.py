import re

SKILLS = [
    "Python",
    "Django",
    "Flask",
    "Java",
    "JavaScript",
    "React",
    "HTML",
    "CSS",
    "SQL",
    "C",
    "C++",
    "PHP",
    "Machine Learning",
    "AI",
    "Data Science",
]


def extract_resume_details(text):

    data = {}

    # Email
    email = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    data["email"] = email.group() if email else ""

    # Phone
    phone = re.search(
        r"\+?\d[\d\s-]{8,15}",
        text
    )

    data["phone"] = phone.group() if phone else ""

    # Skills
    found_skills = []

    for skill in SKILLS:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    data["skills"] = found_skills

    return data