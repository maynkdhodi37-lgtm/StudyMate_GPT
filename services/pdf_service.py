import os 
import uuid


from pathlib import Path

from rag.document_loder import validate_pdf,extract_pdf_text

upload_dir = Path("Uploads")

upload_dir.mkdir(parents=True,exist_ok=True)

def save_upload_pdf(uploaded_file):
    file_name = uploaded_file.name

    file_size = uploaded_file.size

    valid,error = validate_pdf(
        file_name,file_size
        )
    if not valid:
        raise ValueError(error)

    original_name = Path(file_name).stem

    unique_id = uuid.uuid4().hex

    safe_name = f"{unique_id}.pdf"

    file_path = (upload_dir / safe_name)

    with open(file_path,"wb") as file:
        file.write(uploaded_file.getbuffer())

    return {
        "file_path" : str(file_path),
        "original_name" : file_name,
        "stored_name" :safe_name,
        "file_size" : file_size
    }

def process_pdf(file_path):
    result = extract_pdf_text(file_path)

    return result

