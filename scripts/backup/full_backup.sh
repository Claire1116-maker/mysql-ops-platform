#!/bin/bash
# MySQL全量备份脚本

set -e

# 配置参数
BACKUP_DIR="/var/backup/mysql/full"
MYSQL_HOST="localhost"
MYSQL_PORT="3306"
MYSQL_USER="root"
MYSQL_PASSWORD="root123"
RETENTION_DAYS=7
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/full_backup_${DATE}.sql.gz"

# 创建备份目录
mkdir -p ${BACKUP_DIR}

# 记录开始时间
START_TIME=$(date +%s)
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始全量备份..."

# 执行全量备份
mysqldump -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    --all-databases \
    --single-transaction \
    --routines \
    --triggers \
    --events \
    --master-data=2 \
    --flush-logs \
    --hex-blob \
    | gzip > ${BACKUP_FILE}

# 检查备份是否成功
if [ $? -eq 0 ]; then
    # 计算备份文件大小
    BACKUP_SIZE=$(du -h ${BACKUP_FILE} | awk '{print $1}')

    # 计算耗时
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 备份成功！"
    echo "  备份文件: ${BACKUP_FILE}"
    echo "  文件大小: ${BACKUP_SIZE}"
    echo "  耗时: ${DURATION}秒"

    # 记录备份日志到MySQL
    mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} ops_monitor <<EOF
INSERT INTO backup_log (backup_type, backup_file, file_size, status, duration, created_at)
VALUES ('full', '${BACKUP_FILE}', '${BACKUP_SIZE}', 'success', ${DURATION}, NOW());
EOF

else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 备份失败！"
    # 记录失败日志
    mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} ops_monitor <<EOF
INSERT INTO backup_log (backup_type, backup_file, status, created_at)
VALUES ('full', '${BACKUP_FILE}', 'failed', NOW());
EOF
    exit 1
fi

# 清理过期备份（保留最近N天）
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 清理过期备份（保留${RETENTION_DAYS}天）..."
find ${BACKUP_DIR} -name "full_backup_*.sql.gz" -mtime +${RETENTION_DAYS} -delete

# 备份到远程存储（可选，需要配置OSS/S3）
# aws s3 cp ${BACKUP_FILE} s3://your-bucket/mysql-backup/

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 全量备份流程完成"
