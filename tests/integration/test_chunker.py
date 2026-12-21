
from pathlib import Path

from src.ingestion.document_loader import DocumentLoader
from src.ingestion.chunker import DocumentChunker


def test_real_pdf_chunking():
    pdf_path = Path("data/raw/HR/onboarding-checklist.pdf")

    assert pdf_path.exists(), f"PDF not found: {pdf_path}"

    # Step 1: Load actual PDF
    loader = DocumentLoader()
    documents = loader.load_pdf(pdf_path)

    assert documents
    assert all(document.content.strip() for document in documents)

    # Step 2: Chunk extracted content
    chunker = DocumentChunker()
    chunks = chunker.split_documents(documents)

    # Step 3: Validate generated chunks
    assert chunks
    assert all(chunk.content.strip() for chunk in chunks)
    assert all(len(chunk.content) <= 800 for chunk in chunks)

    # Step 4: Validate metadata preservation
    for chunk in chunks:
        assert chunk.source == pdf_path.name
        assert chunk.page_number is not None

    print(f"\nPDF pages extracted: {len(documents)}")
    print(f"Chunks generated: {len(chunks)}")
    print(f"Average chunk size: {sum(len(c.content) for c in chunks) / len(chunks):.2f}")
