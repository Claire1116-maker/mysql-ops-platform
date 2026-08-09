#!/bin/bash
# MySQL数据库健康检查脚本

set -e

# 配置参数
MYSQL_HOST="localhost"
MYSQL_PORT="3306"
MYSQL_USER="root"
MYSQL_PASSWORD="root123"
REPORT_FILE="/var/log/mysql_health_check_$(date +%Y%m%d).log"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "========================================" | tee -a ${REPORT_FILE}
echo "MySQL数据库健康检查报告" | tee -a ${REPORT_FILE}
echo "检查时间: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a ${REPORT_FILE}
echo "========================================" | tee -a ${REPORT_FILE}

# 1. 检查MySQL服务状态
echo -e "\n[1] MySQL服务状态检查" | tee -a ${REPORT_FILE}
if docker ps | grep -q mysql-master; then
    echo -e "${GREEN}✓ MySQL服务运行正常${NC}" | tee -a ${REPORT_FILE}
else
    echo -e "${RED}✗ MySQL服务未运行${NC}" | tee -a ${REPORT_FILE}
    exit 1
fi

# 2. 检查数据库连接
echo -e "\n[2] 数据库连接检查" | tee -a ${REPORT_FILE}
if mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} -e "SELECT 1" >/dev/null 2>&1; then
    echo -e "${GREEN}✓ 数据库连接正常${NC}" | tee -a ${REPORT_FILE}
else
    echo -e "${RED}✗ 数据库连接失败${NC}" | tee -a ${REPORT_FILE}
    exit 1
fi

# 3. 检查当前连接数
echo -e "\n[3] 连接数检查" | tee -a ${REPORT_FILE}
CURRENT_CONNECTIONS=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW STATUS LIKE 'Threads_connected'" | awk 'NR==2 {print $2}')
MAX_CONNECTIONS=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW VARIABLES LIKE 'max_connections'" | awk 'NR==2 {print $2}')
CONNECTION_RATIO=$(awk "BEGIN {printf \"%.2f\", ($CURRENT_CONNECTIONS/$MAX_CONNECTIONS)*100}")

echo "当前连接数: ${CURRENT_CONNECTIONS}" | tee -a ${REPORT_FILE}
echo "最大连接数: ${MAX_CONNECTIONS}" | tee -a ${REPORT_FILE}
echo "连接使用率: ${CONNECTION_RATIO}%" | tee -a ${REPORT_FILE}

if (( $(echo "$CONNECTION_RATIO > 80" | bc -l) )); then
    echo -e "${RED}✗ 警告：连接数使用率超过80%${NC}" | tee -a ${REPORT_FILE}
elif (( $(echo "$CONNECTION_RATIO > 60" | bc -l) )); then
    echo -e "${YELLOW}⚠ 注意：连接数使用率超过60%${NC}" | tee -a ${REPORT_FILE}
else
    echo -e "${GREEN}✓ 连接数正常${NC}" | tee -a ${REPORT_FILE}
fi

# 4. 检查主从复制状态
echo -e "\n[4] 主从复制状态检查" | tee -a ${REPORT_FILE}
SLAVE_STATUS=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW SLAVE STATUS\G" 2>/dev/null || echo "")

if [ -z "$SLAVE_STATUS" ]; then
    echo "当前为主库，无需检查复制状态" | tee -a ${REPORT_FILE}
else
    SLAVE_IO=$(echo "$SLAVE_STATUS" | grep "Slave_IO_Running:" | awk '{print $2}')
    SLAVE_SQL=$(echo "$SLAVE_STATUS" | grep "Slave_SQL_Running:" | awk '{print $2}')
    SECONDS_BEHIND=$(echo "$SLAVE_STATUS" | grep "Seconds_Behind_Master:" | awk '{print $2}')

    echo "Slave_IO_Running: ${SLAVE_IO}" | tee -a ${REPORT_FILE}
    echo "Slave_SQL_Running: ${SLAVE_SQL}" | tee -a ${REPORT_FILE}
    echo "主从延迟: ${SECONDS_BEHIND}秒" | tee -a ${REPORT_FILE}

    if [ "$SLAVE_IO" = "Yes" ] && [ "$SLAVE_SQL" = "Yes" ] && [ "$SECONDS_BEHIND" -lt 5 ]; then
        echo -e "${GREEN}✓ 主从复制正常${NC}" | tee -a ${REPORT_FILE}
    else
        echo -e "${RED}✗ 主从复制异常${NC}" | tee -a ${REPORT_FILE}
    fi
fi

# 5. 检查慢查询数量
echo -e "\n[5] 慢查询检查" | tee -a ${REPORT_FILE}
SLOW_QUERIES=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW GLOBAL STATUS LIKE 'Slow_queries'" | awk 'NR==2 {print $2}')
echo "慢查询总数: ${SLOW_QUERIES}" | tee -a ${REPORT_FILE}

if [ ${SLOW_QUERIES} -gt 1000 ]; then
    echo -e "${YELLOW}⚠ 注意：慢查询数量较多，建议优化${NC}" | tee -a ${REPORT_FILE}
else
    echo -e "${GREEN}✓ 慢查询数量正常${NC}" | tee -a ${REPORT_FILE}
fi

# 6. 检查磁盘空间
echo -e "\n[6] 磁盘空间检查" | tee -a ${REPORT_FILE}
DISK_USAGE=$(df -h | grep -E '^/dev/' | awk '{print $5}' | head -1 | sed 's/%//')
echo "磁盘使用率: ${DISK_USAGE}%" | tee -a ${REPORT_FILE}

if [ ${DISK_USAGE} -gt 90 ]; then
    echo -e "${RED}✗ 警告：磁盘空间不足${NC}" | tee -a ${REPORT_FILE}
elif [ ${DISK_USAGE} -gt 80 ]; then
    echo -e "${YELLOW}⚠ 注意：磁盘空间紧张${NC}" | tee -a ${REPORT_FILE}
else
    echo -e "${GREEN}✓ 磁盘空间充足${NC}" | tee -a ${REPORT_FILE}
fi

# 7. 检查InnoDB缓冲池命中率
echo -e "\n[7] InnoDB缓冲池命中率检查" | tee -a ${REPORT_FILE}
BUFFER_POOL_READS=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_reads'" | awk 'NR==2 {print $2}')
BUFFER_POOL_READ_REQUESTS=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_read_requests'" | awk 'NR==2 {print $2}')

if [ ${BUFFER_POOL_READ_REQUESTS} -gt 0 ]; then
    HIT_RATIO=$(awk "BEGIN {printf \"%.2f\", (1 - $BUFFER_POOL_READS/$BUFFER_POOL_READ_REQUESTS)*100}")
    echo "缓冲池命中率: ${HIT_RATIO}%" | tee -a ${REPORT_FILE}

    if (( $(echo "$HIT_RATIO < 95" | bc -l) )); then
        echo -e "${YELLOW}⚠ 注意：缓冲池命中率低于95%，建议增加innodb_buffer_pool_size${NC}" | tee -a ${REPORT_FILE}
    else
        echo -e "${GREEN}✓ 缓冲池命中率正常${NC}" | tee -a ${REPORT_FILE}
    fi
fi

# 8. 检查死锁
echo -e "\n[8] 死锁检查" | tee -a ${REPORT_FILE}
DEADLOCKS=$(mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} \
    -e "SHOW ENGINE INNODB STATUS\G" | grep -i "deadlock" | wc -l)
echo "死锁记录数: ${DEADLOCKS}" | tee -a ${REPORT_FILE}

if [ ${DEADLOCKS} -gt 0 ]; then
    echo -e "${YELLOW}⚠ 检测到死锁记录${NC}" | tee -a ${REPORT_FILE}
else
    echo -e "${GREEN}✓ 无死锁记录${NC}" | tee -a ${REPORT_FILE}
fi

# 9. 检查表碎片
echo -e "\n[9] 表碎片检查（TOP 5）" | tee -a ${REPORT_FILE}
mysql -h${MYSQL_HOST} -P${MYSQL_PORT} -u${MYSQL_USER} -p${MYSQL_PASSWORD} ops_monitor <<EOF | tee -a ${REPORT_FILE}
SELECT
    TABLE_NAME,
    ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS 'Size(MB)',
    ROUND(DATA_FREE / 1024 / 1024, 2) AS 'Free(MB)',
    ROUND(DATA_FREE / (DATA_LENGTH + INDEX_LENGTH) * 100, 2) AS 'Fragment(%)'
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'ops_monitor'
    AND DATA_FREE > 0
ORDER BY DATA_FREE DESC
LIMIT 5;
EOF

echo -e "\n========================================" | tee -a ${REPORT_FILE}
echo "健康检查完成" | tee -a ${REPORT_FILE}
echo "========================================" | tee -a ${REPORT_FILE}
