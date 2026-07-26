from datetime import datetime
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError

# LOGGING CONFIGURATION

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

# STANDARD ERROR RESPONSE

def error_response(*, status_code: int, message: str, request: Request, errors: list | None = None):

    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "status_code": status_code,
            "message": message,
            "errors": errors or [],
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    )

# REGISTER ALL EXCEPTION HANDLERS

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger.warning(f"HTTP Exception: {exc.detail}")
        return error_response(status_code=exc.status_code, message=exc.detail, request=request)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning("Validation Error")
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(
                    str(loc)
                    for loc in error["loc"]
                ),
                "message": error["msg"],
                "type": error["type"]
            })
        return error_response(status_code=422, message="Validation failed.", request=request, errors=errors)

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        logger.error(exc)
        message = "Database integrity error."
        if "sku" in str(exc).lower():
            message = "Duplicate SKU already exists."
        return error_response(
            status_code=409,
            message=message,
            request=request
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.exception(exc)
        return error_response(status_code=500, message="An unexpected internal server error occurred.", request=request )
