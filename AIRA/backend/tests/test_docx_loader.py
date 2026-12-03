
from pathlib import Path

from docx import Document

from app.rag.loaders.docx_loader import load_docx_file, load_runbooks


def test_load_docx_file_extracts_paragraphs_and_tables(tmp_path):
    # Arrange: create a small Word document for testing.
    file_path = tmp_path / "customer-service_runbook.docx"

    document = Document()
    document.add_heading("Customer Service Runbook", level=1)
    document.add_paragraph("Check the application logs.")

    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Check"
    table.rows[0].cells[1].text = "Database connection pool"

    document.save(file_path)

    # Act
    result = load_docx_file(file_path)

    # Assert
    assert "Customer Service Runbook" in result["content"]
    assert "Check the application logs." in result["content"]
    assert "Database connection pool" in result["content"]
    assert result["metadata"]["service_name"] == "customer-service"
    assert result["metadata"]["file_type"] == "docx"



def test_load_runbooks_loads_all_docx_files(tmp_path):
    # Arrange: create two operational runbooks.
    for service in ["customer-service", "order-service"]:
        document = Document()
        document.add_paragraph(f"{service} operational instructions")
        document.save(tmp_path / f"{service}_runbook.docx")

    # Create a README that must not be loaded.
    readme = Document()
    readme.add_paragraph("Runbook documentation instructions")
    readme.save(tmp_path / "README_Runbook_Pack.docx")

    # Act
    results = load_runbooks(tmp_path)

    # Assert
    assert len(results) == 2

    service_names = {
        result["metadata"]["service_name"] for result in results
    }

    assert service_names == {"customer-service", "order-service"}
