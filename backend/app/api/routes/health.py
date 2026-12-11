from fastapi import APIRouter, Depends

from app.config import get_settings
from app.data.db import Db, get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
def health(db: Db = Depends(get_db)):
    settings = get_settings()
    return {
        "status": "ok",
        "env": settings.app_env,
        "database": db.scalar("SELECT current_database()"),
    }
