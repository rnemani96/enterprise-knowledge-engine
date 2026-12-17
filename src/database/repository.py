import logging
from src.database.models import Document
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
            logger.error(f"Failed to get document id")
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

