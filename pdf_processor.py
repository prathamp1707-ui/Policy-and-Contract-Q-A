
import re
from io import BytesIO
from pypdf import PdfReader


def validate_pdf(pdf_bytes: bytes, filename: str, max_file_mb: int = 20) -> None:
    """Validate basic file properties before parsing."""

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are accepted.")

    if not pdf_bytes or not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError("The uploaded file does not appear to be a valid PDF.")

    if len(pdf_bytes) > max_file_mb * 1024 * 1024:
        raise ValueError(f"PDF exceeds the {max_file_mb} MB size limit.")


def extract_pages(pdf_bytes: bytes) -> list[dict]:
    """Extract text page-by-page."""

    pages = []

    try:
        reader = PdfReader(BytesIO(pdf_bytes), strict=False)

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()

            if text:
                pages.append({
                    "page": page_number,
                    "text": text
                })

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(f"Could not read this PDF: {error}") from error

    return pages


def chunk_pages(
    pages: list[dict], chunk_size: int = 500, overlap: int = 80
) -> list[dict]:
    """Split page text into overlapping word-based chunks."""

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Use chunk_size > overlap >= 0.")

    chunks = []

    for page in pages:
        words = page["text"].split()

        start = 0
        local_number = 1

        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_text = " ".join(words[start:end]).strip()

            if chunk_text:
                chunks.append({
                    "id": f"P{page['page']}-C{local_number}",
                    "page": page["page"],
                    "text": chunk_text
                })
                local_number += 1

            if end == len(words):
                break

            start = end - overlap

    return chunks
