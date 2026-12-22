import logging
from src.database.models import Document
from src.database.models import DocumentChunk
logger = logging.getLogger(__name__)

"""** is Python's dictionary unpacking operator."""

class DocumentRepository():

    def __init__(self,db):
        self.db = db

    def create_document(self,document_data:dict):
        try:
            document= Document(**document_data)
            self.db.add(document)
            self.db.commit()
            self.db.refresh(document)
            return document
        except Exception as e:
            self.db.rollback()
            logger.exception(f"Failed to save document metadata")
            raise

    def get_by_id(self,document_id):
        try:
            document=(self.db.query(Document).filter(Document.document_id == document_id)).first()
            return document
        except Exception as e:
            logger.exception(f"Failed to get document id")
            raise

    def get_by_hash(self,document_hash,department):
        try:
            document = (self.db.query(Document).filter(Document.file_hash == document_hash,Document.department == department)).first()
            return document
        except Exception as e:
            logger.exception(f"Failed to get document hash")
            raise

    def get_all(self):
        try:
            document = self.db.query(Document).all()
            return document
        except Exception as e:
            logger.exception(f"Failed to get all documents")
            raise

    def update_document(self,document_id,update_data):
        try:
            #retrieve existing document
            document = self.get_by_id(document_id)
            if document is None:
                return None

            #protect the hash,document id
            protected_fields={"file_hash","document_id"}
            for key, value in update_data.items():
                if key not in protected_fields and hasattr(document,key):
                    setattr(document, key, value)

            #save the changes
            self.db.commit()
            self.db.refresh(document)
            return document
        except Exception as e:
            self.db.rollback()
            logger.exception(f"Failed to update document")
            raise





    def delete_document(self,document_id):
        try:
            document = self.get_by_id(document_id)
            if document is None:
                return False
            self.db.delete(document)
            self.db.commit()

            return True
        except Exception as e:
            self.db.rollback()
            logger.exception(f"Failed to delete document")
            raise

    def create_chunks(self,document_id,chunks):
        try:
            document_chunk_list=[]
            logger.info(f"Creating chunks for document {document_id}")
            for index, chunk in enumerate(chunks):
                document_chunk = DocumentChunk( document_id = document_id,
                                                chunk_index = index,
                                                content = chunk.content,
                                                page_number =chunk.page_number,
                                                row_number =chunk.row_number
                                                )
                document_chunk_list.append(document_chunk)
                self.db.add(document_chunk)
            self.db.commit()
            return document_chunk_list
        except Exception as e:
            self.db.rollback()
            logger.exception(f"Failed to create chunks")
            raise


    def get_chunks_by_document_id(self,document_id):
        try:
            logger.info(f"Getting chunks for document {document_id}")
            chunks = (self.db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id)).order_by(DocumentChunk.chunk_index).all()
            return chunks
        except Exception as e:
            logger.exception(f"Failed to get document id")
            raise

    def delete_chunks_by_document_id(self,document_id):
        try:
            logger.info(f"Deleting chunks for document {document_id}")
            chunks =((self.db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id)).all())
            if not chunks:
                return False
            else:
                for chunk in chunks:
                    self.db.delete(chunk)
                self.db.commit()
                logger.info(f"Deleted chunks for document {document_id}")
                return True
        except Exception as e:
            self.db.rollback()
            logger.exception(f"Failed to delete chunks")
            raise
