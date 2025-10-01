from io import BytesIO
from typing import Optional
from PyPDF2 import PdfReader
import re


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(pdf_bytes))
    texts = []
    for page in reader.pages:
        texts.append(page.extract_text() or "")
    return "\n".join(texts)


def count_words(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))

