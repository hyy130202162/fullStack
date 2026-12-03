from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.models.tag import Tag
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _to_out(task: Task) -> TaskOut:
    # 显式构造：task.tags 是 Tag 对象，直接 model_validate 会撞上 list[str] 校验
    return TaskOut(
        id=task.id,
        owner_id=task.owner_id,
        title=task.title,
        description=task.description,
        status=task.status,
        due_at=task.due_at,
        created_at=task.created_at,
        tags=[t.name for t in task.tags],
    )


@router.get("", response_model=list[TaskOut])
def list_tasks(
    db: Session = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    stmt = (
        select(Task)
        .where(Task.deleted_at.is_(None))
        # 预加载标签，避免逐个任务查一次（N+1）
        .options(selectinload(Task.tags))
        .order_by(Task.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [_to_out(t) for t in db.scalars(stmt).all()]


@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = Task(
        owner_id=1,  # 第 4 周接认证后改为当前用户
        title=payload.title,
        description=payload.description,
        due_at=payload.due_at,
    )
    for name in payload.tag_names:
        tag = db.scalar(select(Tag).where(Tag.name == name))
        if tag is None:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()
        task.tags.append(tag)

    db.add(task)
    db.commit()
    db.refresh(task)
    return _to_out(task)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.scalar(
        select(Task)
        .where(Task.id == task_id, Task.deleted_at.is_(None))
        .options(selectinload(Task.tags))
    )
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    return _to_out(task)


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if task is None or task.deleted_at is not None:
        raise HTTPException(status_code=404, detail="任务不存在")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return _to_out(task)


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """软删除：只打标记，不物理删除。"""
    task = db.get(Task, task_id)
    if task is None or task.deleted_at is not None:
        raise HTTPException(status_code=404, detail="任务不存在")

    from datetime import datetime, timezone

    task.deleted_at = datetime.now(timezone.utc)
    db.commit()
