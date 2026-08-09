# 项目部署与使用指南

## 一、环境准备

### 1. 安装Docker和Docker Compose
```bash
# Windows环境安装Docker Desktop
# 下载地址：https://www.docker.com/products/docker-desktop

# 验证安装
docker --version
docker-compose --version
```

### 2. 克隆项目
```bash
cd G:\运维面试
git clone <your-repo-url> mysql-ops-platform
cd mysql-ops-platform
```

## 二、快速启动

### 1. 启动MySQL集群和监控服务
```bash
# 启动所有容器
docker-compose up -d

# 查看容器状态
docker-compose ps
```

### 2. 配置主从复制
```bash
# 等待MySQL容器完全启动（约30秒）
sleep 30

# 执行主从配置脚本
bash scripts/setup_replication.sh
```

### 3. 初始化数据库
```bash
# 在主库执行初始化脚本
docker exec -i mysql-master mysql -uroot -proot123 < scripts/init_database.sql
```

### 4. 安装Python依赖
```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 5. 启动Flask监控平台
```bash
python app/main.py
```

## 三、访问服务

- **Flask API**: http://localhost:5000
- **Grafana**: http://localhost:3000 (账号: admin / admin)
- **Prometheus**: http://localhost:9090
- **MySQL Master**: localhost:3306
- **MySQL Slave1**: localhost:3307
- **MySQL Slave2**: localhost:3308

## 四、核心功能演示

### 1. 慢查询分析
```bash
# 模拟生成慢查询
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
SELECT SLEEP(2), u.* FROM slow_query_log u WHERE query_time > 0.5;"

# 执行慢查询分析
python scripts/optimize/slow_query_analyzer.py \
    --host localhost \
    --port 3306 \
    --log-file /path/to/mysql-slow.log \
    --limit 10
```

### 2. 数据库备份
```bash
# 执行全量备份
bash scripts/backup/full_backup.sh

# 执行增量备份
bash scripts/backup/incremental_backup.sh

# 查看备份记录
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
SELECT * FROM backup_log ORDER BY created_at DESC LIMIT 5;"
```

### 3. 健康检查
```bash
# 执行健康巡检
bash scripts/monitor/check_health.sh

# 查看巡检报告
cat /var/log/mysql_health_check_*.log
```

### 4. 容量规划
```bash
# 生成容量规划报告
python scripts/capacity/capacity_planning.py \
    --host localhost \
    --port 3306
```

### 5. 调用API接口
```bash
# 健康检查
curl http://localhost:5000/api/health

# 获取当前指标
curl http://localhost:5000/api/metrics/current

# 获取慢查询列表
curl http://localhost:5000/api/slow-queries?limit=5

# 获取备份状态
curl http://localhost:5000/api/backup-status

# 获取数据库大小
curl http://localhost:5000/api/database-size
```

## 五、Grafana配置

### 1. 添加Prometheus数据源
1. 登录Grafana (http://localhost:3000)
2. Configuration → Data Sources → Add data source
3. 选择Prometheus
4. URL填写: http://prometheus:9090
5. 点击Save & Test

### 2. 导入MySQL监控面板
1. 点击左侧"+"→ Import
2. 输入Dashboard ID: 7362 (MySQL Overview)
3. 选择Prometheus数据源
4. 点击Import

### 3. 查看核心指标
- MySQL QPS/TPS
- 连接数
- 慢查询统计
- InnoDB缓冲池命中率
- 主从复制延迟

## 六、定时任务配置

### 1. Linux Crontab配置
```bash
# 编辑crontab
crontab -e

# 添加定时任务
# 每日凌晨2点全量备份
0 2 * * * /path/to/mysql-ops-platform/scripts/backup/full_backup.sh

# 每小时增量备份
0 * * * * /path/to/mysql-ops-platform/scripts/backup/incremental_backup.sh

# 每日早上8点健康检查
0 8 * * * /path/to/mysql-ops-platform/scripts/monitor/check_health.sh

# 每周一容量规划
0 9 * * 1 python /path/to/mysql-ops-platform/scripts/capacity/capacity_planning.py
```

### 2. Windows任务计划程序
1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器（每日/每周）
4. 操作选择"启动程序"
5. 选择对应的.sh或.py脚本

## 七、故障演练

### 1. 模拟主从延迟
```bash
# 在从库停止复制
docker exec mysql-slave1 mysql -uroot -proot123 -e "STOP SLAVE SQL_THREAD;"

# 在主库写入大量数据
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
INSERT INTO metrics_history (metric_name, metric_value, instance)
SELECT 'test', RAND()*100, 'master' FROM (SELECT 1 UNION SELECT 2) t1, 
(SELECT 1 UNION SELECT 2) t2, (SELECT 1 UNION SELECT 2) t3;"

# 检查延迟
bash scripts/monitor/check_health.sh

# 恢复复制
docker exec mysql-slave1 mysql -uroot -proot123 -e "START SLAVE SQL_THREAD;"
```

### 2. 模拟慢查询
```bash
# 创建测试表并插入大量数据
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
CREATE TABLE IF NOT EXISTS test_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    city VARCHAR(50)
);

INSERT INTO test_data (name, age, city)
SELECT CONCAT('user_', FLOOR(RAND()*10000)), 
       FLOOR(RAND()*60), 
       CONCAT('city_', FLOOR(RAND()*50))
FROM (SELECT 1 UNION SELECT 2) t1,
     (SELECT 1 UNION SELECT 2) t2,
     (SELECT 1 UNION SELECT 2) t3,
     (SELECT 1 UNION SELECT 2) t4,
     (SELECT 1 UNION SELECT 2) t5;
"

# 执行慢查询（无索引全表扫描）
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
SELECT * FROM test_data WHERE city = 'city_10' AND age > 30;"

# 分析慢查询
python scripts/optimize/slow_query_analyzer.py
```

### 3. 备份恢复测试
```bash
# 执行全量备份
bash scripts/backup/full_backup.sh

# 删除测试数据
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
DROP TABLE test_data;"

# 恢复备份（假设备份文件为latest.sql.gz）
gunzip < /var/backup/mysql/full/full_backup_*.sql.gz | \
docker exec -i mysql-master mysql -uroot -proot123

# 验证恢复
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
SELECT COUNT(*) FROM test_data;"
```

## 八、性能优化实战

### 1. 索引优化
```bash
# 使用慢查询分析工具找出需要优化的SQL
python scripts/optimize/slow_query_analyzer.py

# 根据建议创建索引
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
CREATE INDEX idx_test_data_city_age ON test_data(city, age);"

# 再次执行查询验证性能提升
docker exec mysql-master mysql -uroot -proot123 ops_monitor -e "
EXPLAIN SELECT * FROM test_data WHERE city = 'city_10' AND age > 30;"
```

### 2. 参数调优
```bash
# 查看当前配置
docker exec mysql-master mysql -uroot -proot123 -e "
SHOW VARIABLES LIKE 'innodb_buffer_pool_size';"

# 修改配置（重启生效）
# 编辑 config/mysql/master.cnf
innodb_buffer_pool_size = 1G

# 重启容器
docker-compose restart mysql-master
```

## 九、监控告警配置

### Prometheus告警规则
创建文件 `config/prometheus/alert_rules.yml`:

```yaml
groups:
  - name: mysql_alerts
    rules:
      - alert: MySQLDown
        expr: up{job="mysql-master"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "MySQL实例宕机"

      - alert: MySQLSlowQueries
        expr: rate(mysql_global_status_slow_queries[5m]) > 10
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "慢查询数量异常"

      - alert: MySQLConnectionsHigh
        expr: mysql_global_status_threads_connected / mysql_global_variables_max_connections > 0.8
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "MySQL连接数过高"
```

## 十、常见问题

### 1. 容器启动失败
```bash
# 查看日志
docker-compose logs mysql-master

# 清理并重新启动
docker-compose down -v
docker-compose up -d
```

### 2. 主从复制中断
```bash
# 查看从库状态
docker exec mysql-slave1 mysql -uroot -proot123 -e "SHOW SLAVE STATUS\G"

# 重新配置复制
bash scripts/setup_replication.sh
```

### 3. Python脚本执行失败
```bash
# 检查依赖
pip list

# 重新安装
pip install -r requirements.txt --force-reinstall
```

## 十一、项目展示建议

面试时可以重点展示以下内容：

1. **架构设计**: Docker Compose编排的1主2从架构
2. **自动化脚本**: 展示备份、监控、优化脚本的执行效果
3. **监控可视化**: Grafana实时监控面板
4. **慢查询优化**: 从发现问题到优化的完整流程
5. **容量规划**: 展示容量分析和增长预测报告
6. **高可用**: 主从切换和故障恢复演示

## 十二、项目亮点总结

- ✅ 完整的MySQL运维体系（监控、备份、优化、巡检）
- ✅ 自动化程度高（Shell + Python脚本）
- ✅ 生产级架构（主从复制、半同步）
- ✅ 可视化监控（Prometheus + Grafana）
- ✅ 实战性强（慢查询优化、容量规划、故障演练）
- ✅ 代码规范（注释完整、异常处理、日志记录）
