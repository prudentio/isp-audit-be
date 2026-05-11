import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from contextlib import asynccontextmanager
import threading
from app.infrastructure.config import settings
from app.api.routers import api_router
from app.exceptions import CustomHTTPException
from app.schemas.response import ErrorResponse
from app.messaging.rabbit_consumer import start_consumer

def run_consumer():
    try:
        start_consumer()
    except Exception as e:
        print("Rabbit consumer crashed:", repr(e))
        traceback.print_exc()


@asynccontextmanager
async def lifespan(app: FastAPI):
    thread = threading.Thread(target=run_consumer, daemon=True)
    thread.start()
    yield

app = FastAPI(
    title="Audit Service",
    lifespan=lifespan
)

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(CustomHTTPException)
async def custom_http_exception_handler(request: Request, exc: CustomHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.message
        ).model_dump(by_alias=True)
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.detail
        ).model_dump(by_alias=True)
    )


@app.get("/")
async def main_route():
    return {"message": f"The server is running on {settings.PORT}..."}