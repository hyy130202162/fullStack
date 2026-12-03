"""集中导入所有模型，Alembic autogenerate 才能发现全部表。"""

from app.core.database import Base
from app.models.tag import Tag, task_tags
from app.models.task import Task, TaskStatus
from app.models.user import User

__all__ = ["Base", "User", "Task", "TaskStatus", "Tag", "task_tags"]
