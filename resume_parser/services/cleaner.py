import re


def clean_text(text):

    # remove extra spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    )


    # remove special characters
    text = re.sub(
        r"[^a-zA-Z0-9.,@+# ]",
        "",
        text
    )


    return text.strip()