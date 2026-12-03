
from pathlib import Path
import re

from docx import Document


def _clean_text(text: str) -> str:
    """Normalize whitespace while preserving meaningful line breaks."""
    lines = []

    for line in text.splitlines():
        cleaned_line = re.sub(r"\s+", " ", line).strip()
        if cleaned_line:
            lines.append(cleaned_line)

    return "\n".join(lines)


def _extract_document_text(file_path: Path) -> str:
    """Extract paragraphs and tables from a Word document."""
    document = Document(file_path)
    content_parts = []

    # iter_inner_content preserves the order of paragraphs and tables.
    for element in document.iter_inner_content():
        if hasattr(element, "text"):
            # Paragraph
            text = element.text.strip()
            if text:
                content_parts.append(text)

        else:
            # Table
            for row in element.rows:
                cell_values = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]
                row_text = " | ".join(value for value in cell_values if value)

                if row_text:
                    content_parts.append(row_text)

    return _clean_text("\n".join(content_parts))


def load_docx_file(file_path: str | Path) -> dict:
    """Load one DOCX file and return its text and metadata."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Runbook not found: {path}")

    if path.suffix.lower() != ".docx":
        raise ValueError(f"Expected a .docx file, received: {path.name}")

    text = _extract_document_text(path)

    if not text:
        raise ValueError(f"No readable text found in: {path.name}")

    service_name = path.stem.removesuffix("_runbook").replace("_", "-")

    return {
        "content": text,
        "metadata": {
            "source": path.name,
            "service_name": service_name,
            "file_type": "docx",
        },
    }


def load_runbooks(directory: str | Path) -> list[dict]:
    """Load all DOCX runbooks from a directory."""
    runbook_directory = Path(directory)

    if not runbook_directory.exists():
        raise FileNotFoundError(
            f"Runbook directory not found: {runbook_directory}"
        )

    files = sorted(runbook_directory.glob("*_runbook.docx"))

    if not files:
        raise FileNotFoundError(
            f"No DOCX files found in: {runbook_directory}"
        )

    return [load_docx_file(file_path) for file_path in files]
