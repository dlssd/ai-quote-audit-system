from __future__ import annotations

from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.core.exceptions import FileAnalysisError


MAX_FILE_SIZE = 10 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_file_text(filename: str, content: bytes) -> str:
    if not content:
        raise FileAnalysisError("EMPTY_FILE", "上传文件为空，请选择包含内容的文件", 400)
    if len(content) > MAX_FILE_SIZE:
        raise FileAnalysisError("FILE_TOO_LARGE", "文件大小不能超过 10MB", 413)

    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise FileAnalysisError(
            "UNSUPPORTED_FILE_TYPE",
            "不支持的文件类型，仅支持 PDF、DOCX 和 TXT 文件",
            415,
        )

    if extension == ".txt":
        text = _extract_txt(content)
    elif extension == ".docx":
        text = _extract_docx(content)
    else:
        text = _extract_pdf(content)

    if not text.strip():
        raise FileAnalysisError("EMPTY_EXTRACTED_TEXT", "文件中没有可识别的文本内容")
    return text.strip()


def _extract_txt(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise FileAnalysisError(
            "TXT_DECODE_FAILED",
            "TXT 文件不是有效的 UTF-8 编码，无法读取",
        ) from exc


def _extract_docx(content: bytes) -> str:
    try:
        document = Document(BytesIO(content))
        parts = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append("\t".join(cells))
        return "\n".join(parts)
    except (BadZipFile, PackageNotFoundError, KeyError, ValueError) as exc:
        raise FileAnalysisError("DOCX_PARSE_FAILED", "DOCX 文件已损坏或格式无效，无法读取") from exc


def _extract_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(content))
        page_texts = [(page.extract_text() or "").strip() for page in reader.pages]
    except (PdfReadError, ValueError, TypeError) as exc:
        raise FileAnalysisError("PDF_PARSE_FAILED", "PDF 文件已损坏或格式无效，无法读取") from exc

    text = "\n".join(page_text for page_text in page_texts if page_text)
    if not text.strip():
        raise FileAnalysisError(
            "PDF_TEXT_NOT_FOUND",
            "未能从 PDF 提取文本，当前版本暂不支持扫描件 OCR。",
        )
    return text
