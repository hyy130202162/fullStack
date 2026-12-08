-- 第 2 周实验对比：复合索引创建后的执行计划
-- 用法: psql -U taskuser -d taskdb -h 127.0.0.1 -f scripts/explain_after.sql

\pset pager off

\echo '========== 查询 A（复测）：条件 + 排序 =========='
\echo '期望: Index Scan 走 ix_tasks_status_created，不再全表扫描、不再排序'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, created_at
FROM tasks
WHERE status = 'todo' AND deleted_at IS NULL
ORDER BY created_at DESC
LIMIT 20;

\echo ''
\echo '========== 最左前缀验证：只用 created_at 范围（不含 status）========='
\echo '期望: 不能用 (status, created_at) 的最左匹配 → 改用 ix_tasks_created_id'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, created_at
FROM tasks
WHERE deleted_at IS NULL
ORDER BY created_at DESC
LIMIT 20;

\echo ''
\echo '========== 查询 B（复测）：深分页 OFFSET 50000 =========='
\echo '期望: 依然慢——索引救不了 OFFSET，这正是要换游标分页的原因'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, created_at
FROM tasks
WHERE deleted_at IS NULL
ORDER BY created_at DESC
LIMIT 20 OFFSET 50000;

\echo ''
\echo '========== 查询 C：游标分页（keyset）取"下一页" =========='
\echo 'cursor 值取第 2500 页末尾（先查出来再代入）：'
SELECT created_at, id FROM tasks
WHERE deleted_at IS NULL
ORDER BY created_at DESC, id DESC
LIMIT 1 OFFSET 50000;

\echo ''
\echo '期望: 走 ix_tasks_created_id 的范围扫描，不见 Sort 节点，耗时与页码深浅无关'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, created_at
FROM tasks
WHERE deleted_at IS NULL
  AND (created_at, id) < ('2026-05-21 21:48:14.319231+08'::timestamptz, 24410)
ORDER BY created_at DESC, id DESC
LIMIT 20;
