
import uuid
from datetime import datetime

from sqlalchemy import String,Integer,DateTime,UUID,UniqueConstraint,Index
from sqlalchemy.orm import Mapped, mapped_column

from src.database.base import Base


class Document(Base):
    __tablename__ = "documents"

    __table_args__ = (
        UniqueConstraint("department","file_hash",name="uq_department_file_hash" ),
        Index("ix_documents_file_hash", "file_hash"),
    )

    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_by: Mapped[str] = mapped_column(String(100), nullable=False)
    upload_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False)
