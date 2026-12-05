from pathlib import Path
from pypdf import PdfReader

max_file_size_mb = 20

allowed_extension =".pdf"

def validate_pdf(file_name,file_size):
    extension = Path(file_name).suffix.lower()

    if extension != allowed_extension:
        return False, "Only PDF files are allowed."

    max_size = max_file_size_mb * 1024 * 1024

    if file_size > max_size:
        return False, (
            f"PDF size must be less than "
            f"{max_file_size_mb} MB."
        )
    return True,""

def extract_pdf_text(file_path):
    reader = PdfReader(file_path)

    total_pages = len(reader.pages)

    pages = []

    for page_number ,page in enumerate(
        reader.pages,start=1):

        text = page.extract_text()

        if text:
            text = text.strip()

            pages.append({
                "page":page_number,
                "text":text})
            
    full_text = "\n\n".join(
        page["text"]
        for page in pages
        )

    return {
        "total_pages":total_pages,
        "pages":pages,
        "text":full_text
    }






