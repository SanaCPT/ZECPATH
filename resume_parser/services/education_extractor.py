EDUCATION_KEYWORDS = [

    "BCA",
    "B.Tech",
    "Bachelor",
    "MCA",
    "M.Tech",
    "MBA",
    "Master",
    "PhD"

]


def extract_education(text):

    education = []


    for item in EDUCATION_KEYWORDS:

        if item.lower() in text.lower():
            education.append(item)


    return education