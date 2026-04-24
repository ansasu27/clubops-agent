from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import ProgrammingError

from app.api.routes import applications, health, seasons
from app.core.config import get_settings
from app.core.exceptions import AppError

settings = get_settings()

app = FastAPI(title=settings.app_name)
app.include_router(health.router, prefix="/api/v1")
app.include_router(seasons.router, prefix="/api/v1")
app.include_router(applications.router, prefix="/api/v1")


@app.exception_handler(ProgrammingError)
def sqlalchemy_programming_error_handler(_request, exc: ProgrammingError) -> JSONResponse:
    """
    Surface schema drift (missing migrations) as JSON instead of a blank 500 body.
    """
    orig = getattr(exc, "orig", None)
    detail = str(getattr(orig, "pgerror", None) or getattr(orig, "args", [""])[0] or str(exc))
    lowered = detail.lower()
    if "does not exist" in lowered and ("column" in lowered or "relation" in lowered):
        return JSONResponse(
            status_code=503,
            content={
                "code": "DATABASE_SCHEMA_MISMATCH",
                "message": "The database schema does not match this API version. From the backend directory, run: alembic upgrade head",
                "details": {"driver_message": detail[:1000]},
            },
        )
    return JSONResponse(
        status_code=500,
        content={
            "code": "DATABASE_PROGRAMMING_ERROR",
            "message": "A database error occurred while processing the request.",
            "details": {"driver_message": detail[:1000]},
        },
    )


@app.exception_handler(AppError)
def app_error_handler(_request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content=exc.to_body())


@app.exception_handler(RequestValidationError)
def validation_error_handler(_request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"code": "VALIDATION_ERROR", "message": "Request validation failed", "details": exc.errors()},
    )
