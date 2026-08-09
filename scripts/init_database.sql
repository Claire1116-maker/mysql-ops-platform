-- MySQL运维监控平台数据库初始化脚本

CREATE DATABASE IF NOT EXISTS ops_monitor CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE ops_monitor;

-- 1. 慢查询日志表
CREATE TABLE IF NOT EXISTS slow_query_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    sql_text TEXT NOT NULL COMMENT 'SQL语句',
    query_time DECIMAL(10, 3) NOT NULL COMMENT '执行时间(秒)',
    lock_time DECIMAL(10, 3) NOT NULL COMMENT '锁等待时间(秒)',
    rows_examined INT NOT NULL COMMENT '扫描行数',
    rows_sent INT NOT NULL COMMENT '返回行数',
    db_name VARCHAR(64) COMMENT '数据库名',
    user_name VARCHAR(64) COMMENT '用户名',
    host_name VARCHAR(128) COMMENT '主机名',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
    INDEX idx_query_time (query_time DESC),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='慢查询日志表';

-- 2. 备份日志表
CREATE TABLE IF NOT EXISTS backup_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    backup_type ENUM('full', 'incremental') NOT NULL COMMENT '备份类型',
    backup_file VARCHAR(512) NOT NULL COMMENT '备份文件路径',
    file_size VARCHAR(32) COMMENT '文件大小',
    status ENUM('success', 'failed', 'running') NOT NULL COMMENT '备份状态',
    duration INT COMMENT '耗时(秒)',
    error_message TEXT COMMENT '错误信息',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '备份时间',
    INDEX idx_created_at (created_at DESC),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='备份日志表';

-- 3. 性能指标历史表
CREATE TABLE IF NOT EXISTS metrics_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    metric_name VARCHAR(64) NOT NULL COMMENT '指标名称',
    metric_value DECIMAL(20, 2) NOT NULL COMMENT '指标值',
    instance VARCHAR(64) NOT NULL COMMENT '实例标识',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '采集时间',
    INDEX idx_metric_name (metric_name),
    INDEX idx_created_at (created_at DESC),
    INDEX idx_instance (instance)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能指标历史表';

-- 4. 告警记录表
CREATE TABLE IF NOT EXISTS alert_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    alert_type VARCHAR(64) NOT NULL COMMENT '告警类型',
    alert_level ENUM('info', 'warning', 'critical') NOT NULL COMMENT '告警级别',
    alert_message TEXT NOT NULL COMMENT '告警信息',
    instance VARCHAR(64) NOT NULL COMMENT '实例标识',
    status ENUM('open', 'closed', 'acknowledged') DEFAULT 'open' COMMENT '告警状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '告警时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_status (status),
    INDEX idx_created_at (created_at DESC),
    INDEX idx_alert_level (alert_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警记录表';

-- 5. 数据库容量历史表
CREATE TABLE IF NOT EXISTS capacity_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    database_name VARCHAR(64) NOT NULL COMMENT '数据库名',
    table_name VARCHAR(64) COMMENT '表名',
    data_size_mb DECIMAL(20, 2) NOT NULL COMMENT '数据大小(MB)',
    index_size_mb DECIMAL(20, 2) NOT NULL COMMENT '索引大小(MB)',
    total_size_mb DECIMAL(20, 2) NOT NULL COMMENT '总大小(MB)',
    table_rows BIGINT COMMENT '表行数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
    INDEX idx_database (database_name),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='数据库容量历史表';

-- 6. 索引优化建议表
CREATE TABLE IF NOT EXISTS index_suggestions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    database_name VARCHAR(64) NOT NULL COMMENT '数据库名',
    table_name VARCHAR(64) NOT NULL COMMENT '表名',
    suggestion_type VARCHAR(32) NOT NULL COMMENT '建议类型',
    suggestion_text TEXT NOT NULL COMMENT '建议内容',
    suggested_sql TEXT COMMENT '建议的SQL',
    status ENUM('pending', 'applied', 'rejected') DEFAULT 'pending' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_status (status),
    INDEX idx_table (database_name, table_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='索引优化建议表';

-- 插入测试数据
INSERT INTO slow_query_log (sql_text, query_time, lock_time, rows_examined, rows_sent, db_name) VALUES
('SELECT * FROM users WHERE age > 18 AND city = "Beijing"', 1.234, 0.001, 50000, 1200, 'test_db'),
('SELECT COUNT(*) FROM orders WHERE created_at > "2026-01-01"', 0.856, 0.002, 30000, 1, 'test_db'),
('UPDATE products SET stock = stock - 1 WHERE id = 12345', 0.678, 0.150, 1, 1, 'test_db');

INSERT INTO backup_log (backup_type, backup_file, file_size, status, duration) VALUES
('full', '/var/backup/mysql/full/full_backup_20260606_080000.sql.gz', '1.2GB', 'success', 180),
('incremental', '/var/backup/mysql/incremental/mysql-bin.000123', '256MB', 'success', 30),
('full', '/var/backup/mysql/full/full_backup_20260605_080000.sql.gz', '1.1GB', 'success', 175);

-- 创建用于监控的存储过程
DELIMITER $$

CREATE PROCEDURE collect_metrics()
BEGIN
    -- 记录当前连接数
    INSERT INTO metrics_history (metric_name, metric_value, instance)
    SELECT 'connections', VARIABLE_VALUE, 'master'
    FROM performance_schema.global_status
    WHERE VARIABLE_NAME = 'Threads_connected';

    -- 记录QPS
    INSERT INTO metrics_history (metric_name, metric_value, instance)
    SELECT 'qps', VARIABLE_VALUE, 'master'
    FROM performance_schema.global_status
    WHERE VARIABLE_NAME = 'Questions';
END$$

DELIMITER ;

-- 授权
GRANT ALL PRIVILEGES ON ops_monitor.* TO 'root'@'%';
FLUSH PRIVILEGES;

SELECT '数据库初始化完成！' AS message;
