def extract_experience(text):

    experience = []

    text = text.lower()


    if "internship" in text:

        start = text.find("internship")

        section = text[start:start+500]


        experience.append(
            {
                "description": section
            }
        )


    return experience