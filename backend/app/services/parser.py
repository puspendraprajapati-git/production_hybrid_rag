from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument


def parse_pdf(file_path: str):

    reader = PdfReader(file_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page_number": page_number,
                "content": text
            })

    return pages


def parse_docx(file_path: str):

    doc = DocxDocument(file_path)

    text = "\n".join(
        paragraph.text
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    )

    return [{
        "page_number": None,
        "content": text
    }]


def parse_text(file_path: str):

    text = Path(file_path).read_text(
        encoding="utf-8",
        errors="ignore"
    )

    return [{
        "page_number": None,
        "content": text
    }]


def parse_file(file_path: str):

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return parse_pdf(file_path)

    if extension == ".docx":
        return parse_docx(file_path)

    if extension in {
        ".txt", ".md", ".py", ".java",
        ".js", ".jsx", ".ts", ".tsx",
        ".html", ".css", ".json", ".sql"
    }:
        return parse_text(file_path)

    raise ValueError(
        f"Unsupported file format: {extension}"
    )