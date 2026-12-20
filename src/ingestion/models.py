import uuid
from pydantic import BaseModel
from datetime import datetime


# Pydantic checks the supplied values against the declared types

class DocumentMetadata(BaseModel):

    file_name: str
    file_type: str
    document_id: uuid.UUID
    department: str
    version: int
    uploaded_by: str
    upload_timestamp: datetime
    file_hash: str


class DocumentContent(BaseModel):
    content: str
    source : str
    page_number: int | None
    row_number: int | None

