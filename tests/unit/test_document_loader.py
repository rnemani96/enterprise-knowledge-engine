from pathlib import Path
from docx import Document as WordDocument
import fitz
import pandas as pd
from src.ingestion.document_loader import DocumentLoader

def test_load_txt(tmp_path):
    file_path = tmp_path/"HR_Policy.txt"
    file_path.write_text("Employee leave policy", encoding="utf-8")

    loader = DocumentLoader()
    result = loader.load_txt(file_path)

    assert result.content == "Employee leave policy"
    assert result.source == "HR_Policy.txt"
    assert result.page_number is None
    assert result.row_number is None

def test_load_pdf(tmp_path):
    file_path = tmp_path/"HR_Policy.pdf"

    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((50,50),"Employee leave policy")
    pdf.save(file_path)
    pdf.close()

    loader = DocumentLoader()
    result = loader.load_pdf(file_path)
    assert len(result) == 1
    assert result[0].content.strip() == "Employee leave policy"
    assert result[0].source == "HR_Policy.pdf"
    assert result[0].page_number is 1
    assert result[0].row_number is None

def test_load_docx_paragraph(tmp_path):
    file_path = tmp_path / "HR_Policy.docx"

    doc = WordDocument()
    doc.add_paragraph("Employee Leave Policy")
    doc.save(file_path)

    loader = DocumentLoader()
    result = loader.load_docx(file_path)

    assert "Employee Leave Policy" in result.content
    assert result.source == "HR_Policy.docx"
    assert result.page_number is None
    assert result.row_number is None
def test_load_docx_table(tmp_path):
    file_path = tmp_path / "HR_Table.docx"

    doc = WordDocument()
    table = doc.add_table(rows=2, cols=2)

    table.cell(0, 0).text = "Leave Type"
    table.cell(0, 1).text = "Days"

    table.cell(1, 0).text = "Annual Leave"
    table.cell(1, 1).text = "20"

    doc.save(file_path)

    loader = DocumentLoader()
    result = loader.load_docx(file_path)

    assert "Leave Type" in result.content
    assert "Days" in result.content
    assert "Annual Leave" in result.content
    assert "20" in result.content



def test_load_csv(tmp_path):
    file_path = tmp_path / "employees.csv"

    df = pd.DataFrame({
        "Name": ["Rajesh", "John", None, "Priya"],
        "Department": ["AI", "HR", None, "Finance"],
        "Experience": [7, 5, None, 3]
    })

    df.to_csv(file_path, index=False, encoding="utf-8-sig")

    loader = DocumentLoader()
    results = loader.load_csv(file_path)

    # Three valid records; the completely empty row is skipped
    assert len(results) == 3

    # First record
    assert "Name: Rajesh" in results[0].content
    assert results[0].source == "employees.csv"
    assert results[0].row_number == 2

    # Second record
    assert "Name: John" in results[1].content
    assert results[1].row_number == 3

    # Third record
    assert "Name: Priya" in results[2].content
    assert results[2].row_number == 5