import re
from dataclasses import dataclass
from pathlib import Path
from pypdf import PdfReader

class ExtractionError(Exception):
    """The message is shown to the user."""

@dataclass
class Page:
    number: int
    text: str

def extract_pages(path: Path) -> list[Page]:
    if path.suffix.lower() == ".pdf":
        texts = read_pdf(path)
    else:
        texts = read_txt(path)

    pages = []
    for number, text in enumerate(texts, start=1):
        text = clean(text)
        if text:
            pages.append(Page(number, text))

    if not pages:
        raise ExtractionError("No text found.")
    return pages

def read_pdf(path: Path) -> list[str]:
    try:
        return [page.extract_text() for page in PdfReader(path).pages]
    except Exception as e:
        raise ExtractionError("Could not read this PDF.") from e

def read_txt(path: Path) -> list[str]:
    try:
        return [path.read_text(encoding="utf-8-sig")]
    except UnicodeDecodeError as e:
        raise ExtractionError("Text files must be UTF-8 encoded.") from e

def clean(text: str) -> str:
    text = text.replace("\x00", "")
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()