import pdfplumber
from docx import Document


def extract_pdf_text(file_path):

    text = ""

    with pdfplumber.open(file_path) as pdf:

        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text



def extract_docx_text(file_path):

    try:
        document = Document(file_path)

    except Exception as e:
        raise Exception(
            f"Invalid DOCX file: {e}"
        )


    text = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)


    return "\n".join(text)



def extract_resume_text(file_path):

    file_path = file_path.lower()

    if file_path.endswith(".pdf"):

        return extract_pdf_text(file_path)


    elif file_path.endswith(".docx"):

        return extract_docx_text(file_path)


    else:

        raise Exception(
            "Unsupported file format"
        )