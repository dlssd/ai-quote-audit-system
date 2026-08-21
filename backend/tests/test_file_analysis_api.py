from io import BytesIO

from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def _docx_bytes() -> bytes:
    output = BytesIO()
    document = Document()
    document.add_paragraph("客户：DOCX测试客户")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "产品：护栏"
    table.cell(0, 1).text = "数量：20套"
    document.add_paragraph("单价：380元/套")
    document.save(output)
    return output.getvalue()


def _pdf_bytes() -> bytes:
    output = BytesIO()
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    font_reference = writer._add_object(font)
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_reference})}
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 72 720 Td (Quote text from PDF) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    writer.write(output)
    return output.getvalue()


def test_txt_file_is_extracted_and_analyzed(client) -> None:
    content = "\ufeff客户：TXT测试客户\n产品：围栏\n数量：30套".encode("utf-8")
    response = client.post(
        "/api/quotes/analyze-file",
        files={"file": ("quote.txt", content, "text/plain")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["raw_text"].startswith("客户：TXT测试客户")
    assert body["ai_result"]["customer_name"] == "TXT测试客户"
    assert body["ai_result"]["quantity"] == "30"


def test_docx_paragraphs_and_table_are_extracted_and_analyzed(client) -> None:
    response = client.post(
        "/api/quotes/analyze-file",
        files={
            "file": (
                "quote.docx",
                _docx_bytes(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert "DOCX测试客户" in body["raw_text"]
    assert "产品：护栏" in body["raw_text"]
    assert body["ai_result"]["customer_name"] == "DOCX测试客户"


def test_text_pdf_is_extracted_and_analyzed(client) -> None:
    response = client.post(
        "/api/quotes/analyze-file",
        files={"file": ("quote.pdf", _pdf_bytes(), "application/pdf")},
    )
    assert response.status_code == 201
    assert "Quote text from PDF" in response.json()["raw_text"]


def test_unsupported_file_type_is_rejected(client) -> None:
    response = client.post(
        "/api/quotes/analyze-file",
        files={"file": ("quote.doc", b"legacy document", "application/msword")},
    )
    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"


def test_empty_file_is_rejected(client) -> None:
    response = client.post(
        "/api/quotes/analyze-file",
        files={"file": ("quote.txt", b"", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "EMPTY_FILE"
