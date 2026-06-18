import PyPDF2

def extract_text_from_pdf(filepath):
    text = ""
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        return f"ERROR: {str(e)}"

    if not text.strip():
        return "ERROR: PDF se text extract nahi hua. Text-based PDF use karo."

    return text.strip()