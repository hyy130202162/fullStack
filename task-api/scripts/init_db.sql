-- 第 1 周：建学习用账号和库
-- 在 pgAdmin 里：右键服务器 PostgreSQL 16 → Query Tool → 粘贴执行

-- 1) 学习专用账号（如果已存在会报错，可先 DROP USER taskuser;）
DROP DATABASE IF EXISTS taskdb;
DROP USER IF EXISTS taskuser;

CREATE USER taskuser WITH PASSWORD 'task123456';
CREATE DATABASE taskdb OWNER taskuser ENCODING 'UTF8';

-- 2) 验证
-- \l taskdb
-- \du taskuser
