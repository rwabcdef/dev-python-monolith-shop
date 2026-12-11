from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.errors import BusinessRuleError, ConflictError, NotFoundError, ServiceError

_STATUS: dict[type[ServiceError], int] = {
    NotFoundError: 404,
    BusinessRuleError: 400,
    ConflictError: 409,
}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ServiceError)
    async def _service_error(_: Request, exc: ServiceError) -> JSONResponse:
        return JSONResponse(status_code=_STATUS.get(type(exc), 400), content={"detail": exc.message})
