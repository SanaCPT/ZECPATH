
STOP_WORDS = [
    "BCA",
    "BTECH",
    "B.TECH",
    "MCA",
    "MBA",
    "GRADUATE",
    "DEVELOPER",
    "ENGINEER",
    "INTERN"
]


def extract_name(text):

    words = text.split()

    name_words = []


    for word in words[:10]:

        clean_word = word.upper().strip(",")


        # stop when education/job title starts
        if clean_word in STOP_WORDS:
            break


        if (
            word.isalpha()
            and word.upper() == word
        ):
            name_words.append(word)

        else:
            break


    return " ".join(name_words)