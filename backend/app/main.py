"""FastAPI entry point.

Layers:
  app/api       HTTP: routing, request/response models, auth  (this package)
  app/services  business rules, no HTTP and no SQL
  app/data      repositories that hold the hand-written SQL
"""
from fastapi import APIRouter, FastAPI

from app.api.errors import register_error_handlers
from app.api.routes import categories, customers, health, orders, products

app = FastAPI(
    title="Python Monolith Shop API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)
register_error_handlers(app)

api = APIRouter(prefix="/api")
for module in (health, categories, products, customers, orders):
    api.include_router(module.router)
app.include_router(api)
