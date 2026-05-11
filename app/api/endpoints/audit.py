from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_db
from app.middleware.jwt_auth import JwtPayload, get_current_user
from app.models.application_audit import AuditLogs
from app.schemas.audit import AuditRequest, AuditResponse
from app.schemas.response import SuccessResponse

router = APIRouter()


@router.post(
    "",
    response_model=SuccessResponse
)
async def create_audit(
    request: AuditRequest,
    user: Annotated[JwtPayload, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db)
):
    audit = AuditLogs(
        service_name=request.service_name,
        module=request.module,
        action=request.action,
        description=request.description,
        created_by=user.username,
        metadata=request.metadata
    )

    db.add(audit)

    await db.commit()

    return SuccessResponse(
        message="Audit created"
    )


@router.get(
    "",
    response_model=SuccessResponse[list[AuditResponse]]
)
async def get_audits(
    user: Annotated[JwtPayload, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(AuditLogs)
        .order_by(AuditLogs.created_at.desc())
    )

    audits = result.scalars().all()

    return SuccessResponse(
        status_code=200,
        data=[
            AuditResponse(
                id=audit.id,
                service_name=audit.service_name,
                module=audit.module,
                action=audit.action,
                description=audit.description,
                created_by=audit.created_by,
                metadata=audit.metadata_json,
                created_at=audit.created_at,
            )
            for audit in audits
        ]
    )