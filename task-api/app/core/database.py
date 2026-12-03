from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# pool_pre_ping：每次取连接前探活，避免拿到已断开的连接
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=settings.debug,  # 开发时打印 SQL，方便观察 N+1
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类，Alembic 靠它的 metadata 做 autogenerate。"""


def get_db():
    """FastAPI 依赖：每个请求一个会话，请求结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
