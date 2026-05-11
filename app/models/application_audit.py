import uuid
from sqlalchemy import Column, DateTime, Text, text, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.infrastructure.db.base import Base

class AuditLogs(Base):
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )

    service_name = Column(
        Text,
        nullable=False
    )

    module = Column(
        Text,
        nullable=False
    )

    action = Column(
        Text,
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    created_by = Column(
        Text,
        nullable=False
    )

    metadata_json = Column(
        "metadata",
        JSON,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=False
    )

