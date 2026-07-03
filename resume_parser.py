from pypdf import PdfReader
from docx import Document


def extract_text_from_pdf(file_path):
    text = ""

    try:
        reader = PdfReader(file_path)

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    except Exception as e:
        return f"Error reading PDF file: {str(e)}"

    return text


def extract_text_from_docx(file_path):
    text = ""

    try:
        document = Document(file_path)

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

    except Exception as e:
        return f"Error reading DOCX file: {str(e)}"

    return text


def extract_text_from_txt(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    except Exception as e:
        return f"Error reading TXT file: {str(e)}"


def extract_resume_text(file_path):
    if file_path is None:
        return ""

    file_path = str(file_path)

    if file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)

    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)

    elif file_path.lower().endswith(".txt"):
        return extract_text_from_txt(file_path)

    else:
        return "Unsupported file format. Please upload PDF, DOCX, or TXT file."