"""
PDF 文本提取工具。
"""

from pathlib import Path

from pypdf import PdfReader


def extract_text_from_pdf(file_path: str) -> str:
    """
    从 PDF 中提取文本。
    """

    reader = PdfReader(file_path)
    pages = []

    for page in reader.pages:
        page_text = (page.extract_text() or "").strip()
        if page_text:
            pages.append(page_text)

    return "\n".join(pages).strip()


def ensure_pdf_extension(filename: str) -> bool:
    """
    判断文件是否为 PDF。
    """

    return Path(filename).suffix.lower() == ".pdf"
