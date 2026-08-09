#!/bin/bash
# MySQL增量备份脚本（基于binlog）

set -e

# 配置参数
BACKUP_DIR="/var/backup/mysql/incremental"
MYSQL_HOST="localhost"
MYSQL_PORT="3306"
MYSQL_USER="root"
MYSQL_PASSWORD="root123"
BINLOG_DIR="/var/lib/mysql"
RETENTION_DAYS=3
DATE=$(date +%Y%m%d_%H%M%S)

# 创建备份目录
mkdir -p ${BACKUP_DIR}

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始增量备份..."

# 刷新日志，生成新的binlog文件
mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} -e "FLUSH LOGS;"

# 获取当前binlog文件
CURRENT_BINLOG=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW MASTER STATUS\G" | grep File | awk '{print $2}')

echo "当前binlog文件: ${CURRENT_BINLOG}"

# 复制所有binlog文件（除了当前正在使用的）
for binlog in $(ls ${BINLOG_DIR}/mysql-bin.* 2>/dev/null | grep -v ${CURRENT_BINLOG} | grep -v "\.index$"); do
    if [ -f "${binlog}" ]; then
        BINLOG_NAME=$(basename ${binlog})
        TARGET_FILE="${BACKUP_DIR}/${BINLOG_NAME}_${DATE}"

        if [ ! -f "${BACKUP_DIR}/${BINLOG_NAME}"* ]; then
            cp ${binlog} ${TARGET_FILE}
            echo "已备份: ${BINLOG_NAME}"
        fi
    fi
done

# 清理过期的增量备份
find ${BACKUP_DIR} -name "mysql-bin.*" -mtime +${RETENTION_DAYS} -delete

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 增量备份完成"
