-- 第 2 周实验基线：复合索引创建前的执行计划
-- 用法: psql -U taskuser -d taskdb -h 127.0.0.1 -f scripts/explain_baseline.sql

\pset pager off

\echo '========== 查询 A：条件 + 排序（模拟按状态筛选任务列表）=========='
\echo '只有 owner_id 单列索引，status 和 created_at 都帮不上'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, created_at
FROM tasks
WHERE status = 'todo' AND deleted_at IS NULL
ORDER BY created_at DESC
LIMIT 20;

\echo ''
\echo '========== 查询 B：深分页 OFFSET 50000（第 2500 页）=========='
\echo 'OFFSET 要先把前 50020 行排好序再丢弃，页码越深越慢'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, created_at
FROM tasks
WHERE deleted_at IS NULL
ORDER BY created_at DESC
LIMIT 20 OFFSET 50000;
