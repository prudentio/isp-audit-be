from datetime import datetime
from uuid import UUID

from app.schemas.response import CamelModel


class AuditRequest(CamelModel):
    service_name: str
    module: str
    action: str
    description: str
    metadata: dict | None = None


class AuditResponse(CamelModel):
    id: UUID
    service_name: str
    module: str
    action: str
    description: str
    created_by: str
    metadata: dict | None = None
    created_at: datetime