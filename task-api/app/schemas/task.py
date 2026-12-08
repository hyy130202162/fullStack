from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    """入参：只允许客户端设置这些字段，避免越权写 owner_id / deleted_at。"""

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    due_at: datetime | None = None
    tag_names: list[str] = Field(default_factory=list)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    due_at: datetime | None = None


class TaskOut(BaseModel):
    """出参：显式声明字段，避免把 ORM 内部字段直接暴露出去。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    title: str
    description: str | None
    status: TaskStatus
    due_at: datetime | None
    created_at: datetime
    tags: list[str] = Field(default_factory=list)


class TaskPage(BaseModel):
    """游标分页出参：next_cursor 为空表示没有下一页。"""

    items: list[TaskOut]
    next_cursor: str | None = None
