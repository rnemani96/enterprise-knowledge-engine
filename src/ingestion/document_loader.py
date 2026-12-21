""" The document loader is responsible for
extracting text from different file formats and
converting it into a consistent structure that downstream components can process
"""

from pathlib import Path
import docx
import pymupdf
import logging
import pandas as pd
from src.ingestion.models import  DocumentContent



logger = logging.getLogger(__name__)

class DocumentLoader:

    def load_txt(self, file_path):
        logger.info(f"Loading text document from {file_path}")
        file_path = Path(file_path)
        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            text = file_path.read_text(encoding="utf-8")
            document=   DocumentContent(
                        content= text,
                        source= file_path.name,
                        page_number= None,
                        row_number= None )

            logger.info(f"Text Document loaded from {file_path}")
            return document
        except UnicodeDecodeError:
            logger.exception("Unable to decode TXT file: %s", file_path.name)
            raise


    def load_pdf(self, file_path):
        logger.info(f"Loading pdf document from {file_path}")
        file_path = Path(file_path)
        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        documents =[]
        try:
            with pymupdf.open(file_path) as pdf:
                for pagenumber, page in enumerate(pdf,start =1):
                    content = page.get_text("text")
                    if not content.strip(): continue

                    document = DocumentContent(
                        content= content,
                        source= file_path.name,
                        page_number= pagenumber,
                        row_number= None
                    )
                    documents.append(document)
                logger.info("PDF loading completed: %s | Pages: %d",file_path.name,len(documents))

            return documents

        except Exception:
            logger.exception(f"PDF loading failed {file_path.name}")
            raise


    def load_docx(self, file_path):
        logger.info(f"Loading docx document from {file_path}")
        file_path = Path(file_path)

        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")
        paragraph_texts =[]

        try:
            docx_document = docx.Document(file_path)
            for paragraph in docx_document.paragraphs:
                paragraph_text = paragraph.text.replace("\n", " ")
                if paragraph.text.strip() != "":
                    paragraph_texts.append(paragraph_text)
            for doc_table in docx_document.tables:
                table_text = []
                for row in doc_table.rows:
                    row_text =[]
                    for cell in row.cells:
                        row_text.append(cell.text.strip())
                    table_text.append(" | ".join(row_text))
                paragraph_texts.append("\n".join(table_text))
            document_content = DocumentContent(
                content= "\n".join(paragraph_texts),
                source= file_path.name,
                page_number= None,
                row_number= None

            )
            logger.info("DOCX loading completed: %s", file_path.name)
            return document_content
        except Exception:
            logger.exception(f"Document loading failed {file_path.name}")
            raise


    def load_csv(self, file_path):
        logger.info(f"Loading csv document from {file_path}")
        file_path = Path(file_path)
        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            df = pd.read_csv(file_path, encoding="utf-8-sig")
            logger.info("CSV loading completed: %s", file_path.name)
            documents = []
            for index, row in df.iterrows():
                if row.isna().all():
                    continue
                row_text = []
                for column, value in row.items():
                    if pd.notna(value):
                        row_text.append(f"{column}: {value}")
                content = "\n".join(row_text)
                if not content.strip(): continue

                document = DocumentContent(
                    content= content,
                    source= file_path.name,
                    page_number= None,
                    row_number= index+2

                )
                documents.append(document)
            logger.info("CSV loading completed: %s", file_path.name)
            return documents
        except Exception:
            logger.exception(f"CSV loading failed {file_path.name}")
            raise



