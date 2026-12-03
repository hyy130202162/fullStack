from fastapi import FastAPI
from sqlalchemy import text

from app.api.tasks import router as tasks_router
from app.core.config import settings
from app.core.database import engine

app = FastAPI(title=settings.app_name)
app.include_router(tasks_router, prefix="/api")


@app.get("/api/health")
def health():
    """健康检查：顺带验证数据库连通，部署阶段会用到。"""
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    return {"status": "ok", "app": settings.app_name}
