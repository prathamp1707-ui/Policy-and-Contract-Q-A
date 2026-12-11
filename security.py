"""Small reusable security helpers for upload validation."""
from pdf_processor import validate_pdf


def validate_upload(uploaded_file, max_file_mb: int = 20) -> bytes:
    """Read a Streamlit uploaded file and validate it before processing."""
    if uploaded_file is None:
        raise ValueError("Please upload a PDF.")
    data = uploaded_file.getvalue()
    validate_pdf(data, uploaded_file.name, max_file_mb)
    return data
