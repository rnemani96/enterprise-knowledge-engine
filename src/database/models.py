
import uuid
from datetime import datetime, timezone

from sqlalchemy import String,Integer,DateTime,UUID,UniqueConstraint,Index,ForeignKey,Text
from sqlalchemy.orm import Mapped, mapped_column,relationship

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
    upload_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False,default=lambda: datetime.now(timezone.utc))
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False)

    chunks: Mapped[list["DocumentChunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan"
    )
class DocumentChunk(Base):
    __tablename__="document_chunks"
    __table_args__=()

    chunk_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),ForeignKey("documents.document_id"),nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer,nullable=False)
    content: Mapped[str] = mapped_column(Text,nullable=False)
    page_number: Mapped[int] = mapped_column(Integer,nullable=True)
    row_number: Mapped[int] = mapped_column(Integer,nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc))

    document: Mapped["Document"] = relationship(
        back_populates="chunks"
    )

