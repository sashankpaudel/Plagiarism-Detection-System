"""Extract plain text from uploaded .txt, .docx and .pdf files."""

from docx import Document
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = (".txt", ".docx", ".pdf")


class UnsupportedFileType(ValueError):
    pass


def extract_text(uploaded_file):
    """Return the text content of a Django ``UploadedFile``."""
    name = uploaded_file.name.lower()
    if name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="replace")
    if name.endswith(".docx"):
        return "\n".join(paragraph.text for paragraph in Document(uploaded_file).paragraphs)
    if name.endswith(".pdf"):
        return "\n".join(page.extract_text() or "" for page in PdfReader(uploaded_file).pages)
    supported = ", ".join(SUPPORTED_EXTENSIONS)
    raise UnsupportedFileType(f"Unsupported file type. Please upload one of: {supported}")
