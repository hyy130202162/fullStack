# task-api

第 1 周练手项目：任务管理系统后端（FastAPI + SQLAlchemy 2.1 + PostgreSQL 16 + Alembic）。

## 目录结构

```
task-api/
├── app/
│   ├── api/tasks.py        # 路由：列表/创建/详情/更新/软删除
│   ├── core/
│   │   ├── config.py       # pydantic-settings 读 .env
│   │   └── database.py     # engine / SessionLocal / Base / get_db
│   ├── models/             # ORM：users / tasks / tags / task_tags
│   ├── schemas/task.py     # DTO：入参与出参分离
│   └── main.py             # 应用入口
├── alembic/                # 迁移
├── scripts/init_db.sql     # 建库建号
└── .env.example
```

## 快速开始

```powershell
# 1) 建库建号（在 pgAdmin Query Tool 里执行 scripts/init_db.sql）
# 2) 激活虚拟环境
E:\fullStack\task-api\.venv\Scripts\Activate.ps1
# 3) 应用迁移
alembic upgrade head
# 4) 启动
uvicorn app.main:app --reload --port 8000
```

接口文档：http://localhost:8000/docs

## 第 1 周实验

1. 生成初始迁移：`alembic revision --autogenerate -m "init tables"`
2. 升级：`alembic upgrade head`
3. 验证四张表：`psql -U taskuser -d taskdb -c "\dt"`
4. **回滚实验**：`alembic downgrade base` → 表应全部消失 → 再 `alembic upgrade head`
5. **加字段实验**：给 `Task` 加 `priority` → `alembic revision --autogenerate -m "add priority"` → `upgrade` → `downgrade -1` → 观察字段被删除
