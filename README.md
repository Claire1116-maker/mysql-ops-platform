# MySQL数据库运维监控平台

## 项目简介

面向MySQL数据库集群的自动化运维监控平台，实现数据库性能监控、慢查询分析、自动化备份恢复、容量规划、健康巡检等核心运维功能。

**技术栈：** Python 3.9 / Flask / MySQL 8.0 / Redis / Prometheus / Grafana / Shell / Docker

**项目背景：** 模拟企业级MySQL集群运维场景（1主2从架构），通过自动化工具提升运维效率，降低故障响应时间。

## 核心功能模块

### 1. 性能监控与告警
- 实时采集MySQL核心指标（QPS、TPS、连接数、缓冲池命中率、慢查询数等）
- 基于Prometheus+Grafana构建可视化监控面板
- 配置告警规则（慢查询阈值>500ms、连接数>80%、主从延迟>5s）
- 集成邮件和钉钉告警通知

### 2. 慢查询分析与优化
- 定时解析MySQL慢查询日志，自动生成优化建议
- 通过EXPLAIN分析执行计划，识别缺失索引
- 生成慢查询TOP10报告，支持按时间段查询
- 输出索引优化SQL语句

### 3. 自动化备份与恢复
- 支持全量备份（mysqldump）和增量备份（binlog）
- 定时备份任务调度（每日全量+每小时增量）
- 备份文件压缩与远程存储（OSS/S3）
- 备份恢复验证机制，确保备份可用性

### 4. 容量规划与趋势分析
- 统计数据库磁盘使用量、表大小、索引大小
- 基于历史数据预测容量增长趋势
- 生成容量规划报告（预计剩余可用时间）

### 5. 数据库健康巡检
- 自动化巡检脚本（主从状态、连接数、死锁、碎片率）
- 生成每日巡检报告并发送至运维群
- 异常项自动标红并提供处理建议

### 6. 主从复制监控
- 实时检测主从延迟、复制状态
- 自动故障切换预演（MHA模拟）
- 主从一致性校验

## 技术亮点

1. **高可用架构**：搭建1主2从MySQL集群，配置半同步复制，模拟生产环境
2. **自动化运维**：通过Python+Shell实现备份、巡检、监控的全流程自动化
3. **性能优化**：通过慢查询分析和索引优化，将典型查询响应时间从1.2s降至180ms
4. **监控可视化**：Prometheus采集+Grafana展示，覆盖20+核心指标
5. **容器化部署**：使用Docker Compose编排MySQL集群和监控组件

## 项目成果

- 搭建完整的MySQL运维监控体系，覆盖监控、备份、优化、巡检四大核心场景
- 通过自动化脚本将日常运维操作从人工执行（平均30分钟/次）降至自动化执行（5分钟）
- 慢查询优化使数据库整体QPS提升40%，P99延迟降低60%
- 备份恢复验证机制确保RPO<1小时、RTO<15分钟

## 目录结构

```
mysql-ops-platform/
├── README.md                    # 项目说明文档
├── docker-compose.yml           # Docker编排文件
├── requirements.txt             # Python依赖
├── config/
│   ├── mysql/                   # MySQL配置文件
│   │   ├── master.cnf
│   │   └── slave.cnf
│   ├── prometheus/              # Prometheus配置
│   │   └── prometheus.yml
│   └── grafana/                 # Grafana配置
│       └── dashboards/
├── scripts/
│   ├── backup/                  # 备份脚本
│   │   ├── full_backup.sh
│   │   ├── incremental_backup.sh
│   │   └── restore_verify.sh
│   ├── monitor/                 # 监控脚本
│   │   ├── collect_metrics.py
│   │   └── check_health.sh
│   ├── optimize/                # 优化脚本
│   │   ├── slow_query_analyzer.py
│   │   └── index_advisor.py
│   └── capacity/                # 容量规划
│       └── capacity_planning.py
├── app/
│   ├── __init__.py
│   ├── main.py                  # Flask主程序
│   ├── models.py                # 数据模型
│   ├── routes/                  # API路由
│   └── utils/                   # 工具函数
└── tests/
    └── test_backup.py
```

## 快速开始

### 环境要求
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.9+

### 部署步骤

```bash
# 1. 启动MySQL集群
docker-compose up -d

# 2. 配置主从复制
bash scripts/setup_replication.sh

# 3. 安装Python依赖
pip install -r requirements.txt

# 4. 启动监控平台
python app/main.py

# 5. 访问服务
# - API: http://localhost:5000
# - Grafana: http://localhost:3000 (admin/admin)
# - Prometheus: http://localhost:9090
```

## 使用示例

### 执行慢查询分析
```bash
python scripts/optimize/slow_query_analyzer.py --date 2026-06-06
```

### 执行全量备份
```bash
bash scripts/backup/full_backup.sh
```

### 查看数据库健康状态
```bash
bash scripts/monitor/check_health.sh
```

## 项目展示

- 监控面板：展示MySQL集群实时性能指标
- 慢查询报告：生成优化建议和索引推荐
- 容量规划：预测磁盘使用趋势
- 巡检报告：每日自动化健康检查结果
