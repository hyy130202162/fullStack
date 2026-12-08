# task-api

任务管理系统后端（FastAPI + SQLAlchemy 2.1 + PostgreSQL 16 + Alembic）。
第 1 周：建表、迁移、CRUD；第 2 周：索引与查询优化（见 `docs/第2周实验报告.md`）。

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

## 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/tasks` | 列表，`limit`/`offset` 分页（浅翻页用） |
| GET | `/api/tasks/cursor` | 列表，游标分页（`cursor` + `limit`，深翻页用） |
| POST | `/api/tasks` | 新建（入参 `TaskCreate`） |
| GET | `/api/tasks/{id}` | 详情 |
| PATCH | `/api/tasks/{id}` | 更新（入参 `TaskUpdate`，只传要改的字段） |
| DELETE | `/api/tasks/{id}` | 软删除 |
| GET | `/api/health` | 健康检查（顺带验证数据库连通） |

## 第 2 周：索引与游标分页

```powershell
# 造 10 万条实验数据（追加模式；加 --truncate 会先清空）
python scripts/seed_tasks.py

# 建索引前后的执行计划对比（psql）
psql -U taskuser -d taskdb -h 127.0.0.1 -f scripts/explain_baseline.sql
psql -U taskuser -d taskdb -h 127.0.0.1 -f scripts/explain_after.sql
```

结论：复合索引 `(status, created_at)` 让筛选+排序从 18.5ms → 0.2ms；
OFFSET 深分页索引救不了（仍扫 5 万行），游标分页（keyset）0.064ms 与页深无关。
详见 `docs/第2周实验报告.md`。

## 第 1 周实验

1. 生成初始迁移：`alembic revision --autogenerate -m "init tables"`
2. 升级：`alembic upgrade head`
3. 验证四张表：`psql -U taskuser -d taskdb -c "\dt"`
4. **回滚实验**：`alembic downgrade base` → 表应全部消失 → 再 `alembic upgrade head`
5. **加字段实验**：给 `Task` 加 `priority` → `alembic revision --autogenerate -m "add priority"` → `upgrade` → `downgrade -1` → 观察字段被删除
