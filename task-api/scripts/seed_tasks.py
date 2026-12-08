"""第 2 周实验：批量造任务数据，用于索引与分页实验。

用法（在 task-api 目录下、虚拟环境激活后）：
    python scripts/seed_tasks.py                 # 默认追加 10 万条
    python scripts/seed_tasks.py --count 10000   # 指定条数
    python scripts/seed_tasks.py --truncate      # 先清空 tasks 再造（危险，开发库专用）

设计要点：
- 用 Core 的 insert + 批量值，而不是逐条 add()——ORM 逐条插入 10 万次要几分钟，批量只要几秒
- created_at 由 Python 显式赋值（随机散布在近 400 天），避免同一事务内 now() 全部相同
- 状态按 5:3:2 分布，让条件查询（status='todo'）有区分度
"""

import argparse
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, func, insert, select

from app.core.database import SessionLocal, engine
from app.models.task import Task, TaskStatus
from app.models.user import User

STATUSES = (
    [TaskStatus.todo] * 5 + [TaskStatus.doing] * 3 + [TaskStatus.done] * 2
)
NOW = datetime.now(timezone.utc)


def ensure_demo_user(db) -> None:
    user = db.scalar(select(User).where(User.id == 1))
    if user is None:
        db.execute(
            insert(User).values(
                id=1, username="demo", email="demo@example.com", password_hash="x"
            )
        )
        db.commit()
        print("已创建 demo 用户 (id=1)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=100_000)
    parser.add_argument("--batch", type=int, default=10_000)
    parser.add_argument(
        "--truncate",
        action="store_true",
        help="先清空 tasks 表再造数据（危险操作，仅开发库使用）",
    )
    args = parser.parse_args()

    rng = random.Random(42)  # 固定种子，数据可复现

    with SessionLocal() as db:
        ensure_demo_user(db)

        if args.truncate:
            db.execute(delete(Task.__table__))  # type: ignore[arg-type]
            db.commit()
            print("已清空旧任务（--truncate）")

        start = db.scalar(select(func.count()).select_from(Task)) or 0
        print(f"当前已有 {start} 条，追加 {args.count} 条…")

        total = start
        target = start + args.count
        while total < target:
            n = min(args.batch, target - total)
            rows = [
                {
                    "owner_id": 1,
                    "title": f"任务 {total + i:06d}",
                    "description": None,
                    "status": rng.choice(STATUSES).value,
                    "due_at": None,
                    "created_at": NOW - timedelta(
                        seconds=rng.randint(0, 400 * 24 * 3600),
                        microseconds=rng.randint(0, 999_999),
                    ),
                }
                for i in range(n)
            ]
            db.execute(insert(Task.__table__), rows)  # type: ignore[arg-type]
            db.commit()
            total += n
            print(f"  已插入 {total}/{target}")

    # 用新会话统计，走一遍真实查询路径
    with SessionLocal() as db:
        count = db.scalar(select(func.count()).select_from(Task))
        print(f"完成：tasks 表共 {count} 行")


if __name__ == "__main__":
    main()
