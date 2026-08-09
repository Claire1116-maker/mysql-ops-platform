#!/bin/bash
# MySQL主从复制配置脚本

set -e

MASTER_HOST="mysql-master"
MASTER_PORT="3306"
MASTER_USER="root"
MASTER_PASSWORD="root123"

SLAVE1_HOST="mysql-slave1"
SLAVE1_PORT="3306"
SLAVE2_HOST="mysql-slave2"
SLAVE2_PORT="3306"

REPL_USER="repl"
REPL_PASSWORD="repl123"

echo "========================================="
echo "配置MySQL主从复制"
echo "========================================="

# 等待MySQL容器启动
echo "[1] 等待MySQL服务启动..."
sleep 10

# 在主库创建复制用户
echo "[2] 在主库创建复制用户..."
docker exec mysql-master mysql -uroot -p${MASTER_PASSWORD} <<EOF
CREATE USER IF NOT EXISTS '${REPL_USER}'@'%' IDENTIFIED BY '${REPL_PASSWORD}';
GRANT REPLICATION SLAVE ON *.* TO '${REPL_USER}'@'%';
FLUSH PRIVILEGES;
EOF

# 获取主库binlog位置
echo "[3] 获取主库binlog位置..."
MASTER_STATUS=$(docker exec mysql-master mysql -uroot -p${MASTER_PASSWORD} -e "SHOW MASTER STATUS\G")
MASTER_LOG_FILE=$(echo "$MASTER_STATUS" | grep "File:" | awk '{print $2}')
MASTER_LOG_POS=$(echo "$MASTER_STATUS" | grep "Position:" | awk '{print $2}')

echo "Master Log File: ${MASTER_LOG_FILE}"
echo "Master Log Pos: ${MASTER_LOG_POS}"

# 配置从库1
echo "[4] 配置从库1..."
docker exec mysql-slave1 mysql -uroot -p${MASTER_PASSWORD} <<EOF
STOP SLAVE;
CHANGE MASTER TO
    MASTER_HOST='${MASTER_HOST}',
    MASTER_PORT=${MASTER_PORT},
    MASTER_USER='${REPL_USER}',
    MASTER_PASSWORD='${REPL_PASSWORD}',
    MASTER_LOG_FILE='${MASTER_LOG_FILE}',
    MASTER_LOG_POS=${MASTER_LOG_POS};
START SLAVE;
EOF

# 配置从库2
echo "[5] 配置从库2..."
docker exec mysql-slave2 mysql -uroot -p${MASTER_PASSWORD} <<EOF
STOP SLAVE;
CHANGE MASTER TO
    MASTER_HOST='${MASTER_HOST}',
    MASTER_PORT=${MASTER_PORT},
    MASTER_USER='${REPL_USER}',
    MASTER_PASSWORD='${REPL_PASSWORD}',
    MASTER_LOG_FILE='${MASTER_LOG_FILE}',
    MASTER_LOG_POS=${MASTER_LOG_POS};
START SLAVE;
EOF

# 检查从库状态
echo "[6] 检查从库复制状态..."
echo "从库1状态:"
docker exec mysql-slave1 mysql -uroot -p${MASTER_PASSWORD} -e "SHOW SLAVE STATUS\G" | grep -E "Slave_IO_Running|Slave_SQL_Running|Seconds_Behind_Master"

echo ""
echo "从库2状态:"
docker exec mysql-slave2 mysql -uroot -p${MASTER_PASSWORD} -e "SHOW SLAVE STATUS\G" | grep -E "Slave_IO_Running|Slave_SQL_Running|Seconds_Behind_Master"

echo ""
echo "========================================="
echo "主从复制配置完成！"
echo "========================================="
