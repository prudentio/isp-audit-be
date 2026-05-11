from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_db
from app.middleware.jwt_auth import JwtPayload, get_current_user
from app.models.application_log import ApplicationLogs
from app.schemas.log import (
    ApplicationLogRequest,
    ApplicationLogResponse
)
from app.schemas.response import SuccessResponse

router = APIRouter()


@router.post(
    "",
    response_model=SuccessResponse
)
async def create_log(
    request: ApplicationLogRequest,
    user: Annotated[JwtPayload, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db)
):
    log = ApplicationLogs(
        service_name=request.service_name,
        level=request.level,
        message=request.message,
        endpoint=request.endpoint,
        method=request.method,
        metadata=request.metadata
    )

    db.add(log)

    await db.commit()

    return SuccessResponse(
        message="Log created"
    )


@router.get(
    "",
    response_model=SuccessResponse[list[ApplicationLogResponse]]
)
async def get_logs(
    user: Annotated[JwtPayload, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ApplicationLogs)
        .order_by(ApplicationLogs.created_at.desc())
    )

    logs = result.scalars().all()

    return SuccessResponse(
        status_code=200,
        data=[
            ApplicationLogResponse(
                id=log.id,
                service_name=log.service_name,
                level=log.level,
                message=log.message,
                endpoint=log.endpoint,
                method=log.method,
                metadata=log.metadata_json,
                created_at=log.created_at,
            )
            for log in logs
        ]
    )