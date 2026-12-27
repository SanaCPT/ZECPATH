from .extractor import extract_resume_details
from .name_extractor import extract_name
from .education_extractor import extract_education
from .experience_extractor import extract_experience


def analyze_resume(text):

    details = extract_resume_details(text)


    details["name"] = extract_name(text)

    details["education"] = extract_education(text)

    details["experience"] = extract_experience(text)


    return details