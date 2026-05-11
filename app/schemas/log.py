from datetime import datetime
from uuid import UUID

from app.schemas.response import CamelModel


class ApplicationLogRequest(CamelModel):
    service_name: str
    level: str
    message: str
    endpoint: str | None = None
    method: str | None = None
    metadata: dict | None = None


class ApplicationLogResponse(CamelModel):
    id: UUID
    service_name: str
    level: str
    message: str
    endpoint: str | None = None
    method: str | None = None
    metadata: dict | None = None
    created_at: datetime