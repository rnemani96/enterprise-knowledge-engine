from src.ingestion.models import DocumentContent
from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging


logger = logging.getLogger(__name__)

class DocumentChunker:
    def __init__(self):
        logger.info(f"Initializing Document Chunker.")
        self.chunk_size = 800
        self.chunk_overlap = 120
        self.length_function = len

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=self.length_function
        )

    def split_documents(self,documents):
        logger.info(f"Splitting Documents.")
        chunks=[]
        try:
            for document in documents:
                if document.content.strip() == "":
                    logger.warning(f"Empty document: {document.source}")
                    continue

                split_text = self.text_splitter.split_text(document.content)
                for chunk in split_text:
                    document_chunk = DocumentContent(
                        source=document.source,
                        content=chunk,
                        page_number=document.page_number,
                        row_number=document.row_number,

                    )
                    chunks.append(document_chunk)
                logger.info(f"Document chunk: {document_chunk.source}")
            return chunks
        except Exception as e:
            logger.error(f"Error while splitting documents: {e}")
            raise
