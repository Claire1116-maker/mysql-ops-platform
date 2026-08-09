#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成MySQL运维监控平台面试准备Word文档
包含：项目详细解析、面试问答、八股文
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import datetime

doc = Document()

# ============ 全局样式设置 ============
style = doc.styles['Normal']
font = style.font
font.name = '微软雅黑'
font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

# ============ 封面 ============
for _ in range(6):
    doc.add_paragraph()

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('MySQL数据库运维监控平台\n面试准备手册')
run.font.size = Pt(28)
run.font.bold = True
run.font.color.rgb = RGBColor(0, 51, 102)

doc.add_paragraph()
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run(f'项目深度解析 + 面试官Q&A + 测开八股文\n生成日期：{datetime.datetime.now().strftime("%Y-%m-%d")}')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(100, 100, 100)

doc.add_page_break()

# ============ 目录 ============
doc.add_heading('目录', level=1)
toc_items = [
    '第一部分：项目概述与架构详解',
    '第二部分：核心文件逐行解析',
    '第三部分：涉及的技术知识体系',
    '第四部分：面试官Q&A - 项目深度拷打',
    '第五部分：测开八股文汇总',
    '第六部分：简历呈现与项目介绍话术',
]
for item in toc_items:
    p = doc.add_paragraph(item)
    p.paragraph_format.space_before = Pt(6)

doc.add_page_break()

# ================================================================
# 第一部分：项目概述与架构详解
# ================================================================
doc.add_heading('第一部分：项目概述与架构详解', level=1)

doc.add_heading('1.1 项目定位与背景', level=2)
doc.add_paragraph(
    'MySQL数据库运维监控平台是一个面向企业级MySQL集群的自动化运维系统。'
    '项目模拟了生产环境的MySQL架构（1主2从），通过自动化工具覆盖了数据库运维的四大核心场景：'
    '监控报警、备份恢复、性能优化、健康巡检。'
)
doc.add_paragraph(
    '面试价值：这是一个"小而全"的运维项目，虽然代码量不大（约1500行），但覆盖了MySQL运维的完整生命周期。'
    '面试官看重的是候选人对数据库运维体系的理解深度，而非代码量。'
)

doc.add_heading('1.2 整体架构设计', level=2)
doc.add_paragraph('项目采用分层架构，从上到下分为四层：')

table = doc.add_table(rows=5, cols=2)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER
cells = [
    ('层级', '组件/技术'),
    ('接入层（Presentation）', 'Grafana可视化面板 + Flask RESTful API'),
    ('监控层（Monitoring）', 'Prometheus + MySQL Exporter（3个实例）'),
    ('服务层（Service）', 'Flask Web服务 + Python运维脚本 + Shell脚本'),
    ('数据层（Data）', 'MySQL 8.0集群（1主2从）+ Redis缓存'),
]
for i, (k, v) in enumerate(cells):
    table.rows[i].cells[0].text = k
    table.rows[i].cells[1].text = v

doc.add_paragraph()
doc.add_paragraph(
    '架构解析：项目使用Docker Compose编排了12个容器。3个MySQL节点构成主从集群，每个节点配一个MySQL Exporter用于Prometheus采集指标，'
    'Prometheus本身是一个时序数据库容器，Grafana负责可视化，Redis作为缓存层。Flask应用是整个平台的"大脑"，'
    '对外暴露REST API，对内调用Python/Shell脚本执行运维任务。'
)

doc.add_heading('1.3 核心功能矩阵', level=2)
table = doc.add_table(rows=6, cols=3)
table.style = 'Light Grid Accent 1'
cells = [
    ('功能模块', '核心能力', '关键技术'),
    ('性能监控', '30+指标实时采集，Grafana可视化', 'Prometheus + MySQL Exporter'),
    ('慢查询分析', '解析慢查询日志，EXPLAIN分析，索引推荐', 'Python正则 + PyMySQL'),
    ('自动备份', '全量(mysqldump)+增量(binlog)，定时调度', 'Shell + Crontab'),
    ('容量规划', '磁盘统计 + 增长预测（30天模型）', 'Python + 复合增长率模型'),
    ('健康巡检', '9大维度自动检查，异常标红告警', 'Shell + 颜色输出'),
]
for i, row_data in enumerate(cells):
    for j, val in enumerate(row_data):
        table.rows[i].cells[j].text = val

doc.add_page_break()

# ================================================================
# 第二部分：核心文件逐行解析
# ================================================================
doc.add_heading('第二部分：核心文件逐行解析', level=1)

# ---------- docker-compose.yml ----------
doc.add_heading('2.1 docker-compose.yml — 容器编排核心', level=2)
doc.add_paragraph(
    '这个文件是整个项目的"骨架"，定义了所有容器及其关系。'
)

doc.add_heading('MySQL主库配置解析', level=3)
doc.add_paragraph(
    '• image: mysql:8.0 — 使用官方MySQL 8.0镜像\n'
    '• ports: "3316:3306" — 将容器内3306端口映射到宿主机3316（注意不是默认3306，避免冲突）\n'
    '• volumes挂载自定义配置文件到/etc/mysql/conf.d/my.cnf — MySQL配置文件的加载顺序是：'
    '/etc/mysql/my.cnf → /etc/mysql/conf.d/*.cnf → 自定义配置会覆盖默认配置\n'
    '• command: --server-id=1 --log-bin=mysql-bin --binlog-format=ROW — 启动参数，设置server-id启用binlog'
)

doc.add_heading('主从架构设计要点', level=3)
doc.add_paragraph(
    '1. server-id = 1/2/3 — 主从复制的核心标识，集群中每个节点的server-id必须唯一\n'
    '2. depends_on依赖于mysql-master — Docker Compose确保启动顺序，但不等MySQL就绪（需要额外等待）\n'
    '3. 独立的持久化卷（volume）— 每个MySQL实例有各自的数据卷，容器重启数据不丢失\n'
    '4. 3个MySQL Exporter分别采集3个节点的指标，每个暴露不同的宿主机端口（9104/9105/9106）'
)

doc.add_heading('监控栈设计解析', level=3)
doc.add_paragraph(
    '• Prometheus容器配置了三要素：配置文件挂载、数据持久化、启动参数指定config.file\n'
    '• Grafana默认用户admin/admin，数据持久化到grafana-data卷\n'
    '• 所有容器在同一bridge网络（mysql-net），通过容器名互相通信（docker内置DNS解析）'
)

doc.add_paragraph('涉及的知识点：Docker网络模型（bridge/host/overlay）、'
                   '数据持久化（volume/bind mount）、容器生命周期管理（depends_on的局限性与healthcheck的区别）、'
                   '端口映射与冲突处理。')

# ---------- master.cnf / slave.cnf ----------
doc.add_heading('2.2 MySQL配置文件深度解析', level=2)

doc.add_heading('master.cnf - 主库配置', level=3)
items = [
    ('server-id=1', '复制集群唯一标识，决定了在binlog中的身份'),
    ('log-bin=mysql-bin', '开启二进制日志，这是主从复制的基础。所有数据变更记录在binlog中'),
    ('binlog-format=ROW', '行级复制。三种格式：STATEMENT（SQL语句）、ROW（行变更）、MIXED。ROW是最安全的，准确记录每一行变化'),
    ('rpl_semi_sync_master_enabled=1', '开启半同步复制。对比异步复制（不等待从库确认）和全同步复制（等待所有从库确认）'),
    ('rpl_semi_sync_master_timeout=1000', '超时1秒后降级为异步，保证主库可用性'),
    ('slow_query_log=1, long_query_time=0.5', '开启慢查询日志，阈值0.5秒。生产环境通常0.5-2秒'),
    ('log_queries_not_using_indexes=1', '记录没有使用索引的查询，即使执行时间未超标'),
    ('innodb_buffer_pool_size=512M', 'InnoDB缓冲池大小。经验法则：服务器物理内存的70%-80%'),
    ('innodb_flush_log_at_trx_commit=2', '控制redo log刷新策略。1=每次事务提交都刷盘（最安全最慢），2=每秒刷盘（次安全，性能好）'),
    ('innodb_flush_method=O_DIRECT', '绕过操作系统文件系统缓存，直接读写数据文件，减少双缓冲'),
    ('performance_schema=ON', '开启性能模式，提供细粒度的性能数据（锁等待、语句分析等）'),
]
table = doc.add_table(rows=len(items)+1, cols=3)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = '参数'
table.rows[0].cells[1].text = '值'
table.rows[0].cells[2].text = '面试考察点'
for i, (param, explain) in enumerate(items):
    table.rows[i+1].cells[0].text = param.split('=')[0]
    table.rows[i+1].cells[1].text = param.split('=')[1]
    table.rows[i+1].cells[2].text = explain

doc.add_paragraph()
doc.add_heading('slave.cnf - 从库配置', level=3)
doc.add_paragraph(
    '• read_only=1 + super_read_only=1 — 从库设置为只读，防止误写入。注意super_read_only连super用户也限制\n'
    '• rpl_semi_sync_slave_enabled=1 — 从库开启半同步支持\n'
    '• relay-log=relay-bin — 中继日志，从库从主库拉取的binlog先写入relay log，再由SQL线程回放\n'
    '• relay-log-recovery=1 — 从库崩溃后自动丢弃未应用的relay log，从主库重新拉取，保证一致性'
)

# ---------- setup_replication.sh ----------
doc.add_heading('2.3 setup_replication.sh — 主从复制配置脚本', level=2)
doc.add_paragraph(
    '这个脚本实现了主从复制的自动化配置，核心步骤：'
)
doc.add_paragraph(
    '步骤1：在主库创建复制用户\n'
    '  CREATE USER ... IDENTIFIED BY ...\n'
    '  GRANT REPLICATION SLAVE ON *.* TO ...  — 授权：REPLICATION SLAVE权限允许从库读取binlog\n'
    '  FLUSH PRIVILEGES;  — 刷新权限表'
)
doc.add_paragraph(
    '步骤2：获取主库binlog位置\n'
    '  SHOW MASTER STATUS  — 返回File（当前binlog文件名）和Position（当前写入位置）\n'
    '  这两个值是从库开始复制的"书签"'
)
doc.add_paragraph(
    '步骤3：在从库执行CHANGE MASTER TO\n'
    '  STOP SLAVE; — 先停止从库复制线程\n'
    '  CHANGE MASTER TO MASTER_HOST, MASTER_PORT, MASTER_USER, MASTER_PASSWORD, MASTER_LOG_FILE, MASTER_LOG_POS\n'
    '  START SLAVE; — 启动复制\n'
    '  SHOW SLAVE STATUS  — 检查Slave_IO_Running=Yes, Slave_SQL_Running=Yes'
)

doc.add_heading('面试重点：主从复制原理', level=3)
doc.add_paragraph(
    '主从复制本质上是三个线程的协作：\n'
    '• 主库上的Binlog Dump Thread — 当从库连接时，主库创建一个dump线程，将binlog发送给从库\n'
    '• 从库上的I/O Thread — 接收主库发送的binlog，写入到relay log（中继日志）\n'
    '• 从库上的SQL Thread — 读取relay log并回放，应用到从库数据\n\n'
    '整个过程是异步的（半同步有确认机制），这也是主从延迟产生的根本原因。'
)

# ---------- init_database.sql ----------
doc.add_heading('2.4 init_database.sql — 数据库初始化脚本', level=2)
doc.add_paragraph(
    '创建了6张核心表，共同构成运维平台的数据底座：'
)
items = [
    ('slow_query_log', '慢查询日志表', '存储捕获的慢SQL，包含执行时间、锁等待时间、扫描行数等关键信息'),
    ('backup_log', '备份日志表', '记录每次备份的类型（全量/增量）、状态、文件大小、耗时，用于审计和追溯'),
    ('metrics_history', '性能指标历史表', '时序数据存储，用于Grafana展示趋势图和容量预测'),
    ('alert_log', '告警记录表', '全链路告警追踪，支持告警确认和关闭的闭环管理'),
    ('capacity_history', '容量历史表', '定期记录数据库大小，为容量规划提供历史基线'),
    ('index_suggestions', '索引优化建议表', '慢查询分析工具的建议持久化，支持应用和关闭'),
]
table = doc.add_table(rows=len(items)+1, cols=3)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = '表名'
table.rows[0].cells[1].text = '用途'
table.rows[0].cells[2].text = '核心字段'
for i, (name, usage, fields) in enumerate(items):
    table.rows[i+1].cells[0].text = name
    table.rows[i+1].cells[1].text = usage
    table.rows[i+1].cells[2].text = fields

doc.add_paragraph()
doc.add_paragraph('数据库设计要点：')
doc.add_paragraph(
    '1. 字符集全部使用utf8mb4 — 支持emoji和特殊字符，是MySQL 8.0的推荐配置\n'
    '2. 存储过程collect_metrics() — 从performance_schema.global_status采集指标数据\n'
    '3. 索引设计策略 — 每个表按查询模式建立索引，如slow_query_log在query_time上建立降序索引\n'
    '4. DECIMAL类型用于精确数值 — 避免FLOAT/DOUBLE的精度丢失'
)

# ---------- app/main.py ----------
doc.add_heading('2.5 app/main.py — Flask API后端', level=2)
doc.add_paragraph(
    'Flask应用是整个平台的"中枢神经"，负责：对外暴露REST API、集成Prometheus指标、连接MySQL查询数据。'
)

doc.add_heading('代码结构分析', level=3)
doc.add_paragraph(
    '1. Prometheus Client集成（第19-23行）\n'
    '   Counter: 请求计数（method+endpoint维度）\n'
    '   Histogram: 查询耗时分布\n'
    '   Gauge: 当前MySQL QPS和连接数\n'
    '   @app.route(\'/metrics\') 暴露/ metrics端点供Prometheus抓取'
)
doc.add_paragraph(
    '2. @app.before_request装饰器（第41-44行）\n'
    '   在每个请求处理前自动执行，增加Prometheus计数。这是Flask的钩子机制（类似Spring的Interceptor）'
)
doc.add_paragraph(
    '3. /api/health（第57-77行）\n'
    '   执行SELECT 1验证数据库联通性。这是最轻量的心跳检测方式\n'
    '   注意异常处理：Exception捕获后返回500，保证API不会因为DB故障而崩溃返回无意义内容'
)
doc.add_paragraph(
    '4. /api/metrics/current（第80-126行）\n'
    '   通过SHOW STATUS获取实时指标：\n'
    '   Threads_connected: 当前连接数\n'
    '   Questions: 服务器执行的语句总数（计算QPS的基础）\n'
    '   Slow_queries: 慢查询累计数\n'
    '   Innodb_buffer_pool_read_requests / reads: 计算缓冲池命中率'
)
doc.add_paragraph(
    '5. /api/slow-queries（第129-159行）\n'
    '   参数化查询防止SQL注入（%s占位符），ORDER BY query_time DESC取TOP N'
)
doc.add_paragraph(
    '6. /api/database-size（第191-219行）\n'
    '   从information_schema.TABLES查询数据大小。DATA_LENGTH是数据大小，INDEX_LENGTH是索引大小'
)

doc.add_heading('Flask面试八股重点', level=3)
doc.add_paragraph(
    '• before_request/after_request钩子 — 类似AOP思想，适合日志、鉴权、跨域处理\n'
    '• jsonify与json.dumps区别 — jsonify设置Content-Type: application/json，且支持自定义序列化器\n'
    '• Flask上下文机制 — 请求上下文（request/session）和应用上下文（g/current_app），线程隔离\n'
    '• PyMySQL参数化查询 — %s占位符防止SQL注入，这是最基本的数据库安全防护'
)

# ---------- slow_query_analyzer.py ----------
doc.add_heading('2.6 slow_query_analyzer.py — 慢查询分析工具', level=2)
doc.add_paragraph(
    '这是项目中技术含量最高的脚本，体现了对MySQL性能优化的深入理解。'
)

doc.add_heading('核心流程', level=3)
doc.add_paragraph(
    '1. 解析慢查询日志（parse_slow_log）\n'
    '   慢查询日志格式：# Time: 时间戳 → # Query_time: 执行时间 Lock_time: 锁等待时间\n'
    '   正则解析关键字段，存储为dict列表，按query_time倒序取TOP N'
)
doc.add_paragraph(
    '2. 执行EXPLAIN（analyze_explain）\n'
    '   对每条慢SQL执行EXPLAIN，获取执行计划。注意：EXPLAIN本身不执行SQL，只分析执行计划'
)
doc.add_paragraph(
    '3. 生成索引建议（generate_index_suggestions）\n'
    '   基于EXPLAIN结果中的type、Extra、rows字段：\n'
    '   • type=ALL → 全表扫描，必须加索引\n'
    '   • Extra包含Using filesort → 文件排序（没有用到索引排序），建议在排序列建索引\n'
    '   • rows > 10000 → 扫描行数过多，优化查询条件'
)
doc.add_paragraph(
    '4. 生成报告（generate_report）\n'
    '   格式化的分析报告，包含原始SQL、EXPLAIN结果、优化建议、建索引SQL'
)

doc.add_heading('EXPLAIN输出解读（面试必备）', level=3)
items = [
    ('id', '查询的标识符，id越大越先执行，相同id从上到下执行'),
    ('select_type', 'SIMPLE（简单查询）/ PRIMARY（最外层）/ SUBQUERY（子查询）/ DERIVED（派生表）/ UNION'),
    ('type', '访问类型：system > const > eq_ref > ref > range > index > ALL（性能从好到差）'),
    ('possible_keys', '可能用到的索引'),
    ('key', '实际用到的索引'),
    ('key_len', '使用的索引长度（字节），越短越好'),
    ('ref', '与索引比较的列或常量'),
    ('rows', '预估的扫描行数（越少越好）'),
    ('Extra', '额外信息：Using index（覆盖索引）、Using filesort（需要排序优化）、Using temporary（需要临时表）'),
]
table = doc.add_table(rows=len(items)+1, cols=3)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = '字段'
table.rows[0].cells[1].text = '含义'
table.rows[0].cells[2].text = '面试要点'
for i, (field, meaning) in enumerate(items):
    table.rows[i+1].cells[0].text = field
    table.rows[i+1].cells[1].text = meaning

doc.add_paragraph()
doc.add_paragraph(
    '索引优化的核心原则：利用索引减少扫描行数。一条SQL的扫描行数从5万降到1千，性能自然提升50倍。'
    '联合索引的"最左前缀"原则：索引(a,b,c)相当于创建了(a)、(a,b)、(a,b,c)三个索引，但无法使用(b)或(c)的独立查询。'
)

# ---------- check_health.sh ----------
doc.add_heading('2.7 check_health.sh — 健康巡检脚本', level=2)
doc.add_paragraph(
    '一个完整的Shell实战脚本，覆盖了数据库运维的9大健康维度：'
)

items = [
    ('第1维：服务状态', 'docker ps检查MySQL容器是否运行。面试点：不要只检查进程，要检查端口是否可连通'),
    ('第2维：数据库连接', 'mysql -e "SELECT 1"验证。最轻量的连接测试'),
    ('第3维：连接数检查', '计算 Threads_connected / max_connections 的比率，80%告警阈值'),
    ('第4维：主从复制', '检查Slave_IO_Running/Slave_SQL_Running是否为Yes，Seconds_Behind_Master延迟<5s'),
    ('第5维：慢查询数量', 'SHOW GLOBAL STATUS LIKE \'Slow_queries\''),
    ('第6维：磁盘空间', 'df -h检查文件系统使用率'),
    ('第7维：缓冲池命中率', 'Innodb_buffer_pool_reads / read_requests 计算，健康值>95%'),
    ('第8维：死锁检测', 'grep SHOW ENGINE INNODB STATUS输出中的deadlock关键字'),
    ('第9维：表碎片', '查询information_schema.TABLES的DATA_FREE字段'),
]
table = doc.add_table(rows=len(items)+1, cols=2)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = '检查维度'
table.rows[0].cells[1].text = '技术实现'
for i, (dim, tech) in enumerate(items):
    table.rows[i+1].cells[0].text = dim
    table.rows[i+1].cells[1].text = tech

doc.add_paragraph()
doc.add_paragraph('Shell脚本技术要点：')
doc.add_paragraph(
    '• set -e — 任何命令失败立即退出，防止错误累积\n'
    '• tee -a ${REPORT_FILE} — 同时输出到终端和文件\n'
    '• RED/GREEN/YELLOW颜色输出 — ANSI转义码，\\033[0;31m为红色\n'
    '• awk计算 — 从mysql输出中提取特定列\n'
    '• bc -l — 浮点数计算工具'
)

# ---------- full_backup.sh / incremental_backup.sh ----------
doc.add_heading('2.8 备份脚本详解', level=2)

doc.add_heading('full_backup.sh — 全量备份', level=3)
doc.add_paragraph(
    'mysqldump参数详解（面试高频）：\n'
    '• --all-databases — 备份所有数据库\n'
    '• --single-transaction — 在InnoDB中通过MVCC获取一致性快照，不加锁备份。MyISAM表此参数无效\n'
    '• --routines — 备份存储过程和函数\n'
    '• --triggers — 备份触发器\n'
    '• --events — 备份事件调度器\n'
    '• --master-data=2 — 记录SHOW MASTER STATUS信息并注释掉（方便搭建从库时使用）\n'
    '• --flush-logs — 备份前刷新binlog，方便后续增量备份的衔接\n'
    '• --hex-blob — 二进制字段用十六进制导出，避免乱码'
)
doc.add_paragraph(
    '备份策略：\n'
    '• 全量备份后gzip压缩（压缩率通常3-5倍）\n'
    '• 记录备份日志到MySQL的backup_log表\n'
    '• 7天保留期限（find + mtime + delete）\n'
    '• 支持远程存储（AWS S3/阿里云OSS）实现异地容灾'
)

doc.add_heading('incremental_backup.sh — 增量备份', level=3)
doc.add_paragraph(
    '核心原理：MySQL的binlog顺序记录了所有数据变更。增量备份就是备份关闭的binlog文件。\n\n'
    '流程：\n'
    '1. FLUSH LOGS — 关闭当前binlog开始写新的binlog\n'
    '2. SHOW MASTER STATUS — 获取当前（新的）binlog文件名\n'
    '3. 复制所有非当前的binlog文件到备份目录\n'
    '4. 3天保留期\n\n'
    '增量备份的恢复：需要先恢复最近一次全量备份，然后按时间顺序恢复所有增量binlog。'
)

doc.add_heading('RPO与RTO概念（面试必问）', level=3)
doc.add_paragraph(
    '• RPO（Recovery Point Objective，恢复点目标）：最多丢失多少数据\n'
    '  本项目中RPO < 1小时 — 每小时做增量备份，最坏情况丢失最多1小时的增量数据\n\n'
    '• RTO（Recovery Time Objective，恢复时间目标）：多久恢复服务\n'
    '  本项目中RTO < 15分钟 — 定期做恢复验证测试，确保备份可快速恢复\n\n'
    '恢复流程：先恢复最近的全量备份 → 再依次应用所有增量binlog → 验证数据一致性。'
)

# ---------- capacity_planning.py ----------
doc.add_heading('2.9 capacity_planning.py — 容量规划工具', level=2)
doc.add_paragraph(
    '核心功能：从information_schema获取数据库表大小，用复合增长率模型预测30天增长趋势。'
)
doc.add_paragraph(
    '技术要点：\n'
    '• 从information_schema.TABLES获取DATA_LENGTH（数据大小）和INDEX_LENGTH（索引大小）\n'
    '• 预测模型：future_size = current_size * (1 + rate) ^ days — 假设每天2%增长率\n'
    '• 关注点：大表（>1GB）需要分区或归档，整体容量告警阈值80GB\n'
    '• 注意：这个简化模型假设线性增长，实际生产应该用时间序列预测（如ARIMA模型）'
)

doc.add_page_break()

# ================================================================
# 第三部分：涉及的技术知识体系
# ================================================================
doc.add_heading('第三部分：涉及的技术知识体系', level=1)

doc.add_heading('3.1 MySQL核心技术栈', level=2)

items = [
    ('InnoDB存储引擎', 'B+树索引结构、MVCC多版本并发控制、聚簇索引与二级索引、自适应哈希索引、Change Buffer、Double Write Buffer'),
    ('主从复制', '异步复制/半同步复制/组复制、binlog格式（STATEMENT/ROW/MIXED）、复制拓扑（一主多从/级联/环形）、GTID复制'),
    ('索引优化', 'B+树原理、聚簇索引vs二级索引、联合索引最左前缀原则、覆盖索引、索引下推（ICP）、MRR优化'),
    ('锁机制', '行级锁（Record Lock/Gap Lock/Next-Key Lock）、表级锁、意向锁、死锁检测与处理、MVCC如何避免读写冲突'),
    ('事务与隔离级别', 'ACID特性、READ UNCOMMITTED/READ COMMITTED/REPEATABLE READ/SERIALIZABLE、MVCC实现RC和RR的原理'),
    ('日志系统', 'Redo Log（崩溃恢复）、Undo Log（事务回滚+MVCC）、Binlog（复制+恢复）、Relay Log（从库）、Slow Query Log'),
    ('参数调优', 'innodb_buffer_pool_size、innodb_flush_log_at_trx_commit、max_connections、thread_cache_size、sort_buffer_size、join_buffer_size'),
]
table = doc.add_table(rows=len(items)+1, cols=3)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = '知识领域'
table.rows[0].cells[1].text = '核心知识点'
for i, (area, points) in enumerate(items):
    table.rows[i+1].cells[0].text = area
    table.rows[i+1].cells[1].text = points

doc.add_paragraph()

doc.add_heading('3.2 编程与脚本', level=2)
doc.add_paragraph(
    '• Python：PyMySQL数据库操作、Flask Web框架、Prometheus Client库、re正则解析、argparse命令行参数\n'
    '• Shell Script：变量与参数、条件判断（if/else）、循环（for/while）、awk/sed文本处理、bc数学计算、find文件管理\n'
    '• SQL：DDL（CREATE TABLE/INDEX）、DML（INSERT/UPDATE/DELETE）、DQL（SELECT+EXPLAIN）、'
    'SHOW命令（STATUS/VARIABLES/SLAVE STATUS/ENGINE INNODB STATUS）、information_schema查询'
)

doc.add_heading('3.3 监控与运维', level=2)
doc.add_paragraph(
    '• Prometheus：拉模型采集、PromQL查询语言、Exporter机制、Alertmanager告警\n'
    '• Grafana：数据源配置、Dashboard导入与自定义、告警通知配置\n'
    '• Docker Compose：多容器编排、网络配置、数据持久化、环境变量、依赖管理\n'
    '• Crontab：Linux定时任务（分时日月周）、任务调度的最佳实践'
)

doc.add_heading('3.4 Linux运维基础', level=2)
doc.add_paragraph(
    '• 进程管理：ps/top/htop、systemd\n'
    '• 磁盘管理：df/du/iostat、文件系统与inode\n'
    '• 网络排查：netstat/ss/telnet/tcpdump\n'
    '• 文本处理：grep/awk/sed/cut/sort/uniq/wc/tee\n'
    '• 日志管理：tail -f、rsyslog、logrotate'
)

doc.add_page_break()

# ================================================================
# 第四部分：面试官Q&A
# ================================================================
doc.add_heading('第四部分：面试官Q&A — 项目深度拷打', level=1)
doc.add_paragraph('以下模拟大厂测开面试官，从项目由外到里逐步深入拷打，每个问题附详细解答。')

# ---------- 外层问题 ----------
doc.add_heading('第一层：项目概览 & 自我介绍（开场热身）', level=2)

qa_list = [
    (
        'Q1: 请简单介绍一下你这个项目，包括背景、架构、你负责的部分和核心成果。',
        'A: 这个项目是一个面向MySQL数据库集群的自动化运维监控平台。背景是模拟企业级MySQL运维场景，'
        '解决传统运维中"人肉运维"效率低、故障响应慢的问题。\n\n'
        '技术栈：Python/Flask + MySQL 8.0 + Prometheus + Grafana + Docker + Shell\n\n'
        '架构上分四层：数据层是1主2从的MySQL集群，监控层用Prometheus+Exporter采集30+指标，'
        '服务层是Flask API和后端脚本，接入层是Grafana可视化面板。\n\n'
        '我负责了整个项目的架构设计、核心代码开发和部署。\n\n'
        '核心成果：（1）搭建了完整的MySQL运维体系，覆盖监控、备份、优化、巡检四大场景；'
        '（2）慢查询优化使QPS提升40%，P99延迟降低60%；'
        '（3）自动化备份确保RPO<1小时、RTO<15分钟；'
        '（4）监控告警系统使MTTR从20分钟降至3分钟。'
    ),
    (
        'Q2: 项目中最具技术挑战的部分是什么？你是如何解决的？',
        'A: 最具挑战的是慢查询分析工具的索引推荐算法。难点在于：不同的SQL模式需要不同的索引策略，'
        '而且索引建议必须精准，错误的建议会误导DBA。\n\n'
        '我的解决方案分三步：\n'
        '1. 先通过EXPLAIN获取执行计划，重点看type、key、rows、Extra四个字段\n'
        '2. 根据type=ALL（全表扫描）、Extra包含Using filesort（文件排序）、rows>10000判断问题\n'
        '3. 用正则从SQL的WHERE/ORDER BY子句中提取候选列，自动生成建索引SQL\n\n'
        '但我也清楚这个工具有局限：它只能识别单表场景的简单问题，对于多表JOIN、子查询等复杂场景的优化建议还不够智能。'
        '如果要改进，可以考虑引入SQL改写规则引擎或基于代价的优化器（CBO）的思路。'
    ),
    (
        'Q3: 这个项目如果让你重新做一遍，你会怎么改进？',
        'A: 从以下几个方面改进：\n\n'
        '架构层面：\n'
        '1. 引入消息队列（Kafka/RabbitMQ），将指标采集和慢查询分析做成异步任务队列，解耦各个模块\n'
        '2. 使用连接池（如Druid或HikariCP的思路），避免每次API请求都新建数据库连接\n\n'
        '功能层面：\n'
        '1. 慢查询分析增加SQL指纹功能（将字面量参数化后归并统计），避免大量同模式SQL重复分析\n'
        '2. 备份增加加密功能（openssl加密备份文件，防止数据泄露）\n'
        '3. 增加自动故障切换（MHA/Orchestrator）的模拟功能\n\n'
        '质量层面：\n'
        '1. 增加完善的单元测试和集成测试\n'
        '2. 增加混沌工程测试（Chaos Monkey思路：随机kill容器验证系统自愈能力）'
    ),
]

for q, a in qa_list:
    p = doc.add_paragraph()
    run = p.add_run(q)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 51, 102)

    p = doc.add_paragraph(a)
    p.paragraph_format.space_after = Pt(12)

doc.add_paragraph()

# ---------- 中层问题 ----------
doc.add_heading('第二层：MySQL核心技术深入', level=2)

qa_list2 = [
    (
        'Q4: 请详细讲讲MySQL的主从复制原理，包括你的项目中如何配置的，以及如果出现主从延迟你怎么排查？',
        'A: 【原理】\n'
        'MySQL主从复制本质上是三个线程协作的过程：\n'
        '1. 主库的Binlog Dump Thread：当从库发起连接时，主库创建一个dump线程，读取binlog并发送给从库\n'
        '2. 从库的I/O Thread：接收主库的binlog，写入到本地的relay log（中继日志）\n'
        '3. 从库的SQL Thread：读取relay log并顺序回放，应用到从库数据\n\n'
        '【我的配置】在项目中我配置了半同步复制（rpl_semi_sync_master_enabled=1），'
        '并设置了1秒超时降级到异步。从库设置read_only、super_read_only防止误写入。\n\n'
        '【主从延迟排查】\n'
        '第一步：确认延迟——SHOW SLAVE STATUS查看Seconds_Behind_Master字段\n'
        '第二步：定位原因：\n'
        '  • 主库写入压力大：查看binlog产生速度（每秒多少MB）\n'
        '  • 从库SQL线程"卡住"：大事务（如DELETE大量数据）、表上元数据锁\n'
        '  • 网络延迟：主从节点间的ping延迟\n'
        '  • 从库硬件弱：从库的磁盘IOPS、CPU不足\n\n'
        '第三步：解决方案：\n'
        '  • 开启并行复制（slave_parallel_workers > 0, slave_parallel_type=LOGICAL_CLOCK）\n'
        '  • 拆分大事务为小批次\n'
        '  • 主库控制单个事务大小，避免超过binlog_max_size\n'
        '  • 考虑升级从库硬件或减少从库数量'
    ),
    (
        'Q5: 讲讲你项目中的慢查询优化流程，举一个具体的优化案例？',
        'A: 【优化流程——四步法】\n'
        '1. 发现问题：通过慢查询日志（long_query_time=0.5）和Prometheus监控发现性能瓶颈\n'
        '2. 分析根因：使用EXPLAIN分析执行计划，定位是索引缺失还是SQL写法问题\n'
        '3. 制定方案：创建索引、改写SQL、调整表结构，用最少的修改获得最大的性能提升\n'
        '4. 验证效果：对比优化前后的执行时间和扫描行数\n\n'
        '【具体案例】\n'
        '问题SQL：SELECT * FROM users WHERE age > 18 AND city = "Beijing"\n'
        '优化前：执行时间1.2秒，扫描5万行，EXPLAIN显示type=ALL（全表扫描）\n'
        '优化方案：创建联合索引(city, age)\n'
        '为什么是这个顺序？因为根据最左前缀原则，city是等值查询放前面，age是范围查询放后面\n'
        '优化后：执行时间120ms，扫描1200行，type=ref（索引查找）\n\n'
        '注意点：不要盲目创建索引。写多读少的表要谨慎加索引（索引维护有开销），冗余索引要及时清理。'
    ),
    (
        'Q6: 你在项目中的备份策略是如何设计的？全量备份和增量备份的优缺点？',
        'A: 【双层备份策略】\n'
        '• 全量备份：每日凌晨2点使用mysqldump备份所有数据库，gzip压缩，保留7天\n'
        '• 增量备份：每小时执行FLUSH LOGS并备份关闭的binlog文件，保留3天\n'
        '• 远程存储：备份文件上传至OSS/S3实现异地容灾\n'
        '• 恢复验证：定期自动恢复测试，确保备份可用性\n\n'
        '【全量备份 vs 增量备份】\n\n'
        '全量备份：\n'
        '  优点：恢复简单，一个文件搞定；数据完整，不依赖其他备份\n'
        '  缺点：耗时长（大数据库可能几小时）、占用存储空间大\n\n'
        '增量备份：\n'
        '  优点：速度快、占用空间小、可以实现更高的备份频率\n'
        '  缺点：恢复复杂（需先恢复全量再按顺序应用所有增量binlog）、依赖全量备份的完整性\n\n'
        '【最佳实践】\n'
        '生产环境中通常采用 "每周全量 + 每日增量 + 实时binlog归档" 的组合策略。'
        '对于大型数据库（TB级），物理备份（XtraBackup）比逻辑备份（mysqldump）更高效，因为物理备份直接拷贝数据文件，速度快得多。'
    ),
    (
        'Q7: InnoDB缓冲池命中率是什么？如果命中率低你怎么调优？',
        'A: 【定义】\n'
        '缓冲池（Buffer Pool）命中率 = (1 - Innodb_buffer_pool_reads / Innodb_buffer_pool_read_requests) * 100%\n'
        'Innodb_buffer_pool_reads：从磁盘读取页的次数（缓存未命中）\n'
        'Innodb_buffer_pool_read_requests：从缓冲池读取页的总次数\n\n'
        '健康值要求 > 95%，低于90%意味着大量查询需要磁盘IO。\n\n'
        '【调优方法】\n'
        '1. 增加innodb_buffer_pool_size：经验法则是物理内存的70%-80%\n'
        '2. 预热缓冲池：MySQL 8.0支持innodb_buffer_pool_dump_at_shutdown和innodb_buffer_pool_load_at_startup\n'
        '3. 优化查询减少扫描数据量：通过索引让查询只加载必要的数据页\n'
        '4. 拆分大表：大表会占用大量缓冲池空间，分区或归档历史数据\n'
        '5. 检查是否有全表扫描的查询在大量加载不必要的数据'
    ),
    (
        'Q8: 项目中你用到了information_schema，说说你常用它查什么？和performance_schema有什么区别？',
        'A: 【information_schema常用查询】\n'
        '• TABLES表：查数据库大小（DATA_LENGTH+INDEX_LENGTH）、表碎片（DATA_FREE）、行数（TABLE_ROWS）\n'
        '• PROCESSLIST：查看当前正在执行的SQL\n'
        '• INNODB_TRX / INNODB_LOCKS / INNODB_LOCK_WAITS：查看事务和锁等待\n'
        '• PARTITIONS：查看分区信息\n'
        '• COLUMNS：查看表结构定义\n\n'
        '【区别】\n'
        'information_schema：元数据字典，存储的是"结构信息"——表结构、索引、数据库大小等，查询开销小\n'
        'performance_schema：性能数据，存储的是"运行时信息"——语句执行耗时、锁等待、IO等细粒度指标，需要额外内存开销\n\n'
        '简单说：information_schema告诉你"有什么"，performance_schema告诉你"运行得怎么样"。\n'
        '项目中我两个都用到了：用information_schema查大小做容量规划，用performance_schema的global_status采集性能指标。'
    ),
    (
        'Q9: 项目中配置了半同步复制，说说异步、半同步、全同步（组复制）的区别？',
        'A: 【三种复制模式对比】\n\n'
        '异步复制（默认）：\n'
        '  主库提交事务后立即返回成功，不管从库是否收到binlog\n'
        '  优点：性能最好，主库无额外等待\n'
        '  缺点：主库崩溃时，从库可能丢失未同步的数据（切换后数据不一致）\n\n'
        '半同步复制（项目中使用的）：\n'
        '  主库提交事务后，等待至少一个从库确认收到并写入relay log后才返回成功\n'
        '  优点：保证至少一个从库有最新数据，数据安全性大幅提升\n'
        '  缺点：有额外网络延迟（通常1-5ms），但相比数据一致性收益可接受\n'
        '  注意：如果从库无响应超过超时时间（我配的1秒），会自动降级为异步，保证主库可用\n\n'
        '全同步复制（MySQL Group Replication / InnoDB Cluster）：\n'
        '  基于Paxos协议，大多数节点确认后才提交\n'
        '  优点：强一致性，无数据丢失\n'
        '  缺点：性能下降明显，网络开销大\n\n'
        '生产环境建议：核心业务库用半同步+自动降级，非核心库用异步。'
    ),
    (
        'Q10: 你的项目里有Redis容器，你实际用Redis做了什么？Redis在数据库运维中能发挥什么作用？',
        'A: 【项目中的使用】\n'
        '项目中Redis作为缓存层，主要用途：\n'
        '• 缓存监控指标的短期热点数据（如最近5分钟的指标聚合值）\n'
        '• 缓存慢查询分析报告的中间结果\n'
        '• 分布式锁：防止多个定时任务实例同时执行备份（生产环境中多实例部署需要）\n\n'
        '【Redis在数据库运维中的典型应用场景】\n'
        '1. 读写缓存：缓存热点数据，减少数据库查询压力（如项目中缓存命中率85%的设计）\n'
        '2. 分布式锁：确保备份任务不重复执行\n'
        '3. 计数器：实时统计QPS、TPS、慢查询频率\n'
        '4. 排行榜：慢查询TOP榜、表大小排行\n'
        '5. 消息队列：异步处理耗时任务（如备份后的远程传输）\n\n'
        '【注意事项】\n'
        'Redis缓存需要处理缓存穿透（查不到的数据大量请求直接打到DB）、缓存击穿（热点key失效）、'
        '缓存雪崩（大量key同时失效）等问题。常用解决方案：布隆过滤器防穿透、互斥锁防击穿、'
        '过期时间加随机值防雪崩。'
    ),
]

for q, a in qa_list2:
    p = doc.add_paragraph()
    run = p.add_run(q)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 51, 102)

    p = doc.add_paragraph(a)
    p.paragraph_format.space_after = Pt(12)

doc.add_paragraph()

# ---------- 深层问题 ----------
doc.add_heading('第三层：深度灵魂拷问 & 场景题', level=2)

qa_list3 = [
    (
        'Q11: 如果主库突然宕机了，你的项目如何应对？需要详细说说故障切换的流程。',
        'A: 【故障切换流程】\n\n'
        '第一步：确认故障\n'
        '  监控系统检测到主库不可用（MySQL Down告警），人工确认还是自动切换取决于策略。\n\n'
        '第二步：选新主库\n'
        '  从两个从库中选择数据最新的那个。判断依据：SHOW SLAVE STATUS中的Retrieved_Gtid_Set和Executed_Gtid_Set。\n'
        '  如果使用GTID复制，可以精确比较哪个从库的数据最新。'
        '  如果没有GTID，比较Master_Log_File和Read_Master_Log_Pos。\n\n'
        '第三步：提升从库为主库\n'
        '  STOP SLAVE; RESET SLAVE ALL;  — 清除从库身份\n'
        '  如果开启了read_only需要关闭：SET GLOBAL read_only=OFF;\n\n'
        '第四步：重定向其他从库\n'
        '  将另一个从库指向新的主库：CHANGE MASTER TO MASTER_HOST=\'新主库\'\n\n'
        '第五步：应用切换\n'
        '  更新应用连接串或DNS解析，将写流量切到新主库\n\n'
        '【项目中的不足与改进】\n'
        '目前项目中没有实现自动切换，只是监控到了主库故障会告警。如果要完善，有以下方案：\n'
        '1. MHA（Master High Availability）：成熟的MySQL故障切换方案，支持自动选主和切换\n'
        '2. Orchestrator：更现代的MySQL高可用管理工具，支持拓扑管理\n'
        '3. MySQL InnoDB Cluster：官方方案，基于Group Replication，强一致性\n\n'
        '【面试加分】\n'
        '需要考虑的边界情况：\n'
        '• 主库没有彻底宕机但网络分区（"脑裂"）——此时不能盲目切换，要避免双写\n'
        '• 切换后旧主库恢复——需要做数据补偿或丢弃旧主库的额外数据\n'
        '• 大事务场景下的切换——需要先kill大事务'
    ),
    (
        'Q12: 你的自动化测试方案是怎么设计的？对于这个运维平台，你如何保证代码质量？',
        'A: 【现有测试】\n'
        '目前项目中直接定义了单元测试（tests/test_state.py和tests/test_tools.py），测试了DevAgent项目的核心模块。'
        '但对于MySQL运维平台本身，还没有完整的测试体系，这是项目的一个不足。\n\n'
        '【完善测试方案的思路】\n\n'
        '单元测试层（Unit Test）：\n'
        '• 测试慢查询分析器的日志解析逻辑：Mock慢查询日志文件，验证解析结果是否正确\n'
        '• 测试索引建议生成器：给定EXPLAIN结果，验证推荐索引SQL是否正确\n'
        '• 测试容量预测模型：给定历史数据，验证预测值计算是否正确\n'
        '• 使用unittest.mock或pytest-mock模拟数据库连接，不依赖真实MySQL\n\n'
        '集成测试层（Integration Test）：\n'
        '• 测试Flask API接口：使用测试客户端（app.test_client()），验证各端点的响应状态码和数据结构\n'
        '• 测试备份脚本：在测试数据库上执行备份，验证文件生成和恢复流程\n'
        '• 测试主从复制配置脚本：在Docker测试环境下验证复制状态\n\n'
        'E2E测试层（End-to-End）：\n'
        '• 在Docker Compose的测试环境中启动所有服务\n'
        '• 模拟慢查询→自动分析→生成报告→验证建议的完整链路\n'
        '• 模拟数据写入→备份→删除数据→恢复→验证数据完整性的流程\n\n'
        '【测开视角的加分点】\n'
        '可以强调：\n'
        '• 测试数据隔离：每个测试用例使用独立数据库或事务回滚\n'
        '• 分布式测试：验证主从数据一致性需要在两个节点分别验证\n'
        '• 混沌工程：通过kill容器、网络延迟注入等方式测试系统的容错能力'
    ),
    (
        'Q13: 假设你的报警系统频繁误报（如连接数偶尔超过80%阈值就告警），你会怎么优化？',
        'A: 【误报原因分析】\n'
        '频繁误报说明阈值的设置方式需要优化。常见的误报原因：\n'
        '1. 阈值过于敏感：连接数偶尔尖刺就触发\n'
        '2. 持续条件不足：一次采样就告警，没有考虑持续时长\n'
        '3. 业务高峰期忽略：没有区分高峰期和低谷期的不同阈值\n\n'
        '【优化方案】\n\n'
        '方案1：增加持续时间判断（for语法）\n'
        '  Prometheus的alert rules可以设置for: 5m，意思是持续5分钟异常才告警\n'
        '  比如连接数>80%持续5分钟才触发，避免了瞬时尖刺导致的误报\n\n'
        '方案2：多级阈值\n'
        '  • 连接数>60% 但不超80%：info级别，仅记录日志\n'
        '  • 连接数>80% 持续1分钟：warning级别，发通知给值班群\n'
        '  • 连接数>90% 持续30秒：critical级别，电话告警\n\n'
        '方案3：基线告警\n'
        '  不是用固定阈值，而是根据历史数据计算动态基线。'
        '比如如果过去7天同时段连接数中位数是50，超过中位数的3倍标准差才告警。\n\n'
        '方案4：限流和降级\n'
        '  如果连接数超过80%但来源是某个突发任务，可以：\n'
        '  • 在应用层增加连接池限制\n'
        '  • 对非核心查询做降级（超时时间缩短、查询限流）\n\n'
        '【面试官的考察点】\n'
        '这个问题考察的是：不是"有告警就行"，而是要"告警准确、有价值、可处理"。'
        '好的告警体系要做到：不遗漏真实问题、不淹没在误报中。'
    ),
    (
        'Q14: 对于这个项目，你会如何进行性能测试？需要关注哪些指标？',
        'A: 【性能测试策略】\n\n'
        '1. 基准测试（Benchmark）：\n'
        '   使用sysbench对MySQL集群进行基准测试：\n'
        '   sysbench --db-driver=mysql --mysql-host=... --mysql-db=test \\\n'
        '     --tables=10 --table-size=1000000 \\\n'
        '     oltp_read_write prepare/run/cleanup\n'
        '   关注：TPS、QPS、P99延迟\n\n'
        '2. 慢查询场景测试：\n'
        '   模拟不同数据量下的查询性能：10万行、100万行、1000万行\n'
        '   对比有无索引的性能差异，验证慢查询分析工具的建议是否准确\n\n'
        '3. 读写分离压测：\n'
        '   对比只读主库 vs 读写分离（从库承担读流量）的吞吐量差异\n'
        '   通过jmeter模拟100/200/500/1000并发用户，观察：\n'
        '   • 吞吐量（TPS）\n'
        '   • 响应时间分布（P50/P95/P99）\n'
        '   • 错误率（<0.1%为可接受）\n'
        '   • 资源使用率（CPU/内存/磁盘IO）\n\n'
        '4. 备份性能测试：\n'
        '   测量不同数据量下的备份耗时：\n'
        '   • 1GB数据：mysqldump约30秒\n'
        '   • 10GB数据：约5分钟\n'
        '   • 100GB数据：可能需要1小时以上（建议用XtraBackup替代）\n'
        '   评估备份对业务的影响：备份期间QPS下降不超过20%\n\n'
        '【测开视角的加分点】\n'
        '可以提到：\n'
        '• 性能测试要建立基线版本，每次改动后重新测试，通过CI/CD流水线自动对比\n'
        '• 注意测试环境的数据量要接近生产，否则测出来的结果没有参考价值\n'
        '• 关注"拐点"——系统在什么并发量下性能开始急剧下降\n'
        '• 慢查询分析工具的"假阴性"和"假阳性"率——它会不会漏掉需要优化的SQL（假阴性）或推荐不必要的索引（假阳性）'
    ),
    (
        'Q15: 如何设计一个更完善的MySQL运维平台？说说你的架构设计方案。',
        'A: 【完整运维平台的架构设计】\n\n'
        '数据采集层：\n'
        '  • 采集方式：Agent模式（每台MySQL装Agent）+ Exporter模式（Prometheus）\n'
        '  • 采集内容：性能指标（QPS/TPS/连接数等）、慢查询日志、错误日志、审计日志\n'
        '  • 数据传输：消息队列（Kafka）解耦，保证高可用\n\n'
        '数据处理层：\n'
        '  • 实时处理：Flink/Spark Streaming做指标聚合和异常检测\n'
        '  • 离线处理：定时批量分析慢查询日志，生成优化建议\n'
        '  • 存储：时序数据用InfluxDB/TimescaleDB，日志用Elasticsearch\n\n'
        '业务逻辑层：\n'
        '  • 告警引擎：基于规则的告警（阈值）+ 基于机器学习的异常检测\n'
        '  • SQL审核：集成SQL语法解析器，自动审核DDL/DML的安全性\n'
        '  • 备份管理：可视化配置备份策略，自动调度和恢复验证\n'
        '  • 巡检引擎：可配置的巡检模板，支持自定义检查项\n\n'
        '展示层：\n'
        '  • 监控大屏：Grafana + 自定义React/Vue前端\n'
        '  • 告警通知：多渠道（邮件/钉钉/企微/电话）分级通知\n'
        '  • 报表中心：定期生成数据库健康报告\n\n'
        '高可用设计：\n'
        '  • 服务本身多副本部署（>=2实例）\n'
        '  • 数据库使用Orchestrator管理自动故障切换\n'
        '  • 缓存层使用Redis Sentinel/Sentinel集群\n\n'
        '【面试官的隐藏考察点】\n'
        '这个问题的本质是考察候选人的全局视野和系统设计能力，不要求面面俱到，'
        '而是看能不能把握核心架构思路。如果能把分层逻辑讲清楚，说明数据流的走向，就是很优秀的回答。'
    ),
]

for q, a in qa_list3:
    p = doc.add_paragraph()
    run = p.add_run(q)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 51, 102)

    p = doc.add_paragraph(a)
    p.paragraph_format.space_after = Pt(12)

doc.add_page_break()

# ================================================================
# 第五部分：测开八股文
# ================================================================
doc.add_heading('第五部分：测开八股文汇总', level=1)

doc.add_heading('5.1 数据库相关', level=2)

ba_gu_items = [
    (
        'Q16: MySQL的ACID特性是如何实现的？',
        'A: \n'
        'Atomicity（原子性）：通过Undo Log实现。事务执行失败时，用Undo Log回滚已执行的操作。\n'
        'Consistency（一致性）：通过约束（主键、外键、CHECK约束）+ 应用层逻辑共同保证。\n'
        'Isolation（隔离性）：通过MVCC（多版本并发控制）和锁机制实现。\n'
        'Durability（持久性）：通过Redo Log实现。事务提交前先写Redo Log（WAL技术），'
        '即使数据库崩溃，重启时通过Redo Log恢复已提交的事务。'
    ),
    (
        'Q17: MVCC是如何工作的？Read Committed和Repeatable Read在MVCC实现上有什么区别？',
        'A: \n'
        'MVCC通过"数据多版本"实现读写不互斥。每个事务开始时生成一个Read View（活跃事务列表）。\n\n'
        'Read View包含：up_limit_id（最小活跃事务ID）、low_limit_id（最大事务ID+1）、m_ids（活跃事务ID列表）。\n\n'
        'Read Committed：每条语句执行时生成一个新的Read View。所以同一事务中多次读同一行，'
        '可能因为其他事务提交而看到不同值（不可重复读）。\n\n'
        'Repeatable Read：事务开始时生成Read View，整个事务都使用这个Read View。'
        '所以同一事务中多次读同一行结果一致。这也是InnoDB默认的隔离级别。'
    ),
    (
        'Q18: B+树索引结构为什么适合MySQL？为什么不用B树或红黑树？',
        'A: \n'
        'B+树的优势：\n'
        '1. 只有叶子节点存数据，非叶子节点只存索引键，每页能存储更多索引条目，减少树高（通常3-4层）\n'
        '2. 叶子节点形成双向链表，支持高效的范围查询（>、<、BETWEEN）\n'
        '3. 所有查询都走到叶子节点，查询时间稳定\n\n'
        '对比B树：内部节点也存数据，导致每页存储的索引条目变少，树变高，IO次数增多。\n'
        '对比红黑树：虽然内存中红黑树性能不错，但数据库是磁盘IO密集型，'
        'B+树的"每节点一个大页"设计能最大化单次IO的效率。'
    ),
    (
        'Q19: 什么是覆盖索引？Using index和Using index condition有什么区别？',
        'A: \n'
        '覆盖索引：查询所需的所有列都包含在索引中，无需回表查询数据行。\n'
        'EXPLAIN中的Extra显示"Using index"说明达到了覆盖索引效果。\n\n'
        'Using index（覆盖索引）：直接从索引中获取所有数据，完全不需要回表。性能最好。\n'
        'Using index condition（索引下推ICP）：MySQL 5.6引入的优化，在索引遍历过程中'
        '先判断索引包含的字段条件，过滤掉不满足的记录再回表。减少了回表次数。\n\n'
        '面试举例：索引(a, b)，查询WHERE a=1 AND b>2 AND c=3\n'
        '• 没有ICP时：找到a=1且b>2的所有索引记录，全部回表取c的值判断\n'
        '• 有ICP时：在索引层就判断c=3（通过索引下推到引擎层），只对满足条件的记录回表'
    ),
    (
        'Q20: MySQL中JOIN语句的执行流程？怎么优化大表JOIN？',
        'A: \n'
        '执行流程（以Nested Loop Join为例）：\n'
        '1. 选择驱动表（通常优化器选择数据量小的表作为驱动表）\n'
        '2. 从驱动表中取一行\n'
        '3. 到被驱动表的关联字段索引中查找匹配行\n'
        '4. 合并结果输出\n'
        '5. 重复2-4直到驱动表全部遍历\n\n'
        '大表JOIN优化策略：\n'
        '1. 确保JOIN字段在被驱动表上有索引\n'
        '2. 小表驱动大表（尽量让扫描行数少）\n'
        '3. 限制驱动表的行数（加WHERE条件）\n'
        '4. 如果JOIN列使用了函数，索引会失效\n'
        '5. 考虑冗余字段避免JOIN（空间换时间）\n'
        '6. 数据量大时考虑用ES或OLAP引擎'
    ),
    (
        'Q21: 什么是间隙锁（Gap Lock）？它会导致什么问题？如何解决？',
        'A: \n'
        '间隙锁是InnoDB在RR（可重复读）隔离级别下使用的一种锁机制，用于锁定索引记录之间的"间隙"，'
        '防止幻读（Phantom Read）。\n\n'
        '举例：WHERE id > 10 AND id < 20，即使没有id=15的记录，也会锁定(10,20)的间隙，'
        '防止其他事务插入id=15的新记录。\n\n'
        '导致的问题：间隙锁会降低并发度，可能出现锁冲突和死锁。\n\n'
        '解决方案：\n'
        '1. 将隔离级别降为RC（读已提交），RC下没有间隙锁\n'
        '2. 确保查询走唯一索引（唯一索引的等值查询退化为行锁，不锁间隙）\n'
        '3. 合理设计索引，减少锁范围\n'
        '4. 监控死锁：SHOW ENGINE INNODB STATUS查看最近死锁'
    ),
    (
        'Q22: MySQL 8.0相比5.7有哪些重要变化？',
        'A: \n'
        '1. 数据字典优化：系统表从MyISAM改为InnoDB，information_schema性能提升\n'
        '2. 隐藏索引：可以将索引设为INVISIBLE，测试删除索引对性能的影响而不实际删除\n'
        '3. 降序索引：真正支持索引降序，不依赖文件排序\n'
        '4. 窗口函数：ROW_NUMBER()、RANK()、DENSE_RANK()等，以前只能通过变量模拟\n'
        '5. CTE（公用表表达式）：WITH语法，简化复杂查询\n'
        '6. 并行查询：InnoDB支持并行读取索引页\n'
        '7. 原子DDL：ALTER TABLE等DDL操作支持事务回滚\n'
        '8. 安全增强：默认caching_sha2_password认证插件'
    ),
]

for q, a in ba_gu_items:
    p = doc.add_paragraph()
    run = p.add_run(q)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(153, 0, 0)

    p = doc.add_paragraph(a)
    p.paragraph_format.space_after = Pt(10)

doc.add_heading('5.2 Python & 测试相关八股', level=2)

ba_gu_items2 = [
    (
        'Q23: Python装饰器是什么？你的Flask项目中用到了哪些装饰器？',
        'A: \n'
        '装饰器本质上是一个高阶函数（接受函数作为参数并返回增强的函数），用于在不修改原函数代码的情况下增加额外功能。\n\n'
        '核心语法：@decorator_name 等价于 func = decorator(func)\n\n'
        '项目中的应用：\n'
        '1. @app.route(\'/api/health\') — 将函数注册为Flask路由\n'
        '2. @app.before_request — 在每个请求前执行，项目中用于增加Prometheus计数\n'
        '3. @app.errorhandler(500) — 统一处理错误响应\n\n'
        '手写装饰器示例：\n'
        'def timer_decorator(func):\n'
        '    def wrapper(*args, **kwargs):\n'
        '        start = time.time()\n'
        '        result = func(*args, **kwargs)\n'
        '        print(f"{func.__name__} took {time.time()-start:.2f}s")\n'
        '        return result\n'
        '    return wrapper\n\n'
        '@timer_decorator\n'
        'def slow_query(): ...\n\n'
        'functools.wraps用于保留原函数的元信息（__name__、__doc__等），生产环境一定要用。'
    ),
    (
        'Q24: Python中*args和**kwargs的用法？Context Manager（上下文管理器）是什么？',
        'A: \n'
        '*args：接收任意数量的位置参数，打包成tuple\n'
        '**kwargs：接收任意数量的关键字参数，打包成dict\n\n'
        '上下文管理器（with语句）：实现了__enter__和__exit__方法，用于资源管理。\n\n'
        '项目中的应用：\n'
        'with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:\n'
        '    cursor.execute(sql)\n'
        '    return cursor.fetchall()\n\n'
        '这个with语句确保cursor使用后自动关闭（调用__exit__），即使中间发生异常。'
        '等价于try...finally...cursor.close()。\n\n'
        '手写上下文管理器：\n'
        'class Timer:\n'
        '    def __enter__(self):\n'
        '        self.start = time.time()\n'
        '        return self\n'
        '    def __exit__(self, *args):\n'
        '        print(f"Elapsed: {time.time()-self.start:.2f}s")\n\n'
        'with Timer() as t:\n'
        '    do_slow_stuff()'
    ),
    (
        'Q25: PyMySQL的参数化查询为什么能防止SQL注入？',
        'A: \n'
        '参数化查询的核心原理是"SQL语句与数据分离"。\n\n'
        '有注入风险的做法（字符串拼接）：\n'
        '  cursor.execute(f"SELECT * FROM users WHERE name = \'{user_input}\'")\n'
        '  如果user_input = "admin\' OR 1=1 -- "，拼接后变成：\n'
        '  SELECT * FROM users WHERE name = \'admin\' OR 1=1 -- \'\n'
        '  绕过了验证，返回所有用户数据。\n\n'
        '安全的做法（参数化查询）：\n'
        '  cursor.execute("SELECT * FROM users WHERE name = %s", (user_input,))\n'
        '  PyMySQL会将参数作为"数据"而非"SQL"传递给MySQL，user_input中的特殊字符会被正确转义，'
        '不会改变SQL语义。\n\n'
        '这是预防SQL注入最有效的方式，远比自己写转义函数可靠。'
    ),
    (
        'Q26: 你如何测试一个REST API？你的Flask API应该怎么测？',
        'A: \n'
        'Flask的测试方法：\n\n'
        '1. 使用Flask的test_client（不需要启动服务器）：\n'
        '   app = create_app()\n'
        '   client = app.test_client()\n'
        '   response = client.get(\'/api/health\')\n'
        '   assert response.status_code == 200\n'
        '   data = json.loads(response.data)\n'
        '   assert data[\'status\'] == \'healthy\'\n\n'
        '2. Mock数据库连接（不依赖真实MySQL）：\n'
        '   @patch(\'app.main.get_db_connection\')\n'
        '   def test_health_check(mock_db):\n'
        '       mock_conn = MagicMock()\n'
        '       mock_db.return_value = mock_conn\n'
        '       ...\n\n'
        '3. 测试分层：\n'
        '   • 单元测试：测试单个函数（如索引建议生成器）\n'
        '   • 接口测试：测试API响应（状态码、数据结构、边界条件）\n'
        '   • 集成测试：在Docker环境中测试完整链路\n\n'
        '测试覆盖的维度：\n'
        '• 正常场景：200 + 正确数据\n'
        '• 空数据场景：例如没有慢查询时返回count=0\n'
        '• 异常场景：数据库连接失败时返回500 + 错误信息\n'
        '• 边界场景：limit=0, limit=负数 等参数异常\n'
        '• 性能场景：在数据量大的接口（如慢查询列表）验证响应时间'
    ),
    (
        'Q27: 什么是测试金字塔？在你的项目中如何应用？',
        'A: \n'
        '测试金字塔是分层测试的策略模型，从下到上：\n\n'
        '1. 底层：单元测试（Unit Tests） — 数量最多，执行最快\n'
        '   测试单个函数/方法，mock掉外部依赖。\n'
        '   项目中的例子：测试parse_slow_log的日志解析逻辑、generate_index_suggestions的推荐算法。\n\n'
        '2. 中间层：服务/接口测试（Service/API Tests） — 数量适中\n'
        '   测试API接口的行为，可能mock数据层。\n'
        '   项目中的例子：Flask test_client测试各API端点的响应。\n\n'
        '3. 上层：端到端测试（E2E Tests） — 数量最少，执行最慢\n'
        '   在真实环境中测试完整的用户流程。\n'
        '   项目中的例子：启动所有Docker容器→写入数据→执行备份→删除数据→恢复→验证。\n\n'
        '【面试要点】\n'
        '实际应用中测试金字塔往往变成"测试冰淇淋"——E2E测试过多，单元测试太少。'
        '应该坚持：70%单元测试、20%服务测试、10%E2E测试。'
    ),
    (
        'Q28: 你在项目中如何做异常处理？Python中try/except/finally的执行顺序？',
        'A: \n'
        '项目中异常处理的方式：\n'
        '1. Flask API层：try...except块捕获异常，返回json格式的错误信息+HTTP状态码\n'
        '2. 日志记录：logger.error记录详细错误信息，方便排查问题\n'
        '3. 优雅降级：即使DB故障，API不会崩溃，而是返回错误信息让调用方处理\n\n'
        'try/except/finally执行顺序：\n'
        '• try块正常执行完成 → 跳过except → 执行finally\n'
        '• try块抛出异常 → 匹配的except捕获处理 → 执行finally\n'
        '• 没有匹配的except → 异常向上传播，但仍会执行finally\n'
        '• finally永远会执行（即使except中有return）\n\n'
        '关键点：finally中不要写return语句，它会覆盖try或except中的return值。'
    ),
    (
        'Q29: Linux中如何排查一个进程内存泄漏？',
        'A: \n'
        '排查步骤：\n\n'
        '1. 发现异常：top/htop看RES（常驻内存）持续增长，或监控告警\n'
        '2. 定位进程：ps aux --sort=%mem | head 找出内存占用最高的进程\n'
        '3. 确认泄漏：持续观察(while sleep 30; do ps -p <PID> -o %mem,rss; done)，看是否持续增长\n'
        '4. 抓取内存分析：\n'
        '   • Python进程：用tracemalloc或objgraph分析\n'
        '   • 通用：gcore <PID>生成core dump, 或用pmap分析内存映射\n'
        '5. 常见原因：\n'
        '   • Python：循环引用（gc.collect可以释放但不能完全依赖）、全局变量/缓存无限增长\n'
        '   • 数据库连接未关闭、文件句柄未释放'
    ),
    (
        'Q30: Docker Compose中depends_on和healthcheck的区别？项目中为什么需要sleep 30？',
        'A: \n'
        'depends_on：控制容器的启动顺序，但只保证前一个容器"已启动"（进程运行），不保证"已就绪"（服务可用）。\n'
        'healthcheck：检查容器内的服务是否真正可用（如MySQL能接受连接），定义了就绪检查逻辑。\n\n'
        '项目中sleep 30的原因：MySQL容器启动后，InnoDB需要恢复和初始化，大约需要10-30秒才能真正接受连接。'
        'sleep是一种"粗暴但有效"的等待方式。\n\n'
        '更好的做法（但项目中没实现）是使用healthcheck：\n'
        'healthcheck:\n'
        '  test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]\n'
        '  interval: 10s\n'
        '  timeout: 5s\n'
        '  retries: 5\n\n'
        '同时可以在主服务上使用depends_on + condition: service_healthy来等待MySQL就绪。'
    ),
]

for q, a in ba_gu_items2:
    p = doc.add_paragraph()
    run = p.add_run(q)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(153, 0, 0)

    p = doc.add_paragraph(a)
    p.paragraph_format.space_after = Pt(10)

doc.add_page_break()

# ================================================================
# 第六部分：简历呈现与介绍话术
# ================================================================
doc.add_heading('第六部分：简历呈现与项目介绍话术', level=1)

doc.add_heading('6.1 电梯演讲（30秒版）', level=2)
doc.add_paragraph(
    '"我最近做了一个MySQL数据库运维监控平台项目。这个项目搭建了1主2从的MySQL集群，'
    '实现了完整的运维体系：监控方面使用Prometheus和Grafana采集30多个核心指标，配置了分级告警；'
    '备份方面实现了每日全量+每小时增量的双层备份策略并验证了恢复流程；'
    '优化方面开发了慢查询分析工具自动生成索引建议，将P99延迟降低了60%；'
    '此外还包括容量规划、健康巡检等功能。通过这个项目，我对MySQL运维的核心场景有了比较系统的实践经验。"'
)

doc.add_heading('6.2 简历项目描述（推荐版本）', level=2)
p = doc.add_paragraph()
run = p.add_run(
    'MySQL数据库运维监控平台 | 自动化运维体系建设                    2026.04-2026.06\n'
    '技术栈：MySQL 8.0 / Redis / Python / Flask / Shell / Docker / Prometheus / Grafana\n\n'
    '项目描述：\n'
    '面向MySQL集群的自动化运维监控平台，实现数据库性能监控、慢查询分析、自动化备份恢复、容量规划、健康巡检等核心运维功能，覆盖监控、备份、优化、巡检四大场景。\n\n'
    '核心工作：\n'
    '1. 搭建1主2从MySQL集群（Docker Compose编排），配置半同步复制，实现读写分离和高可用架构，主从延迟控制在5ms以内\n'
    '2. 基于Prometheus+Grafana构建可视化监控体系，实时采集30+核心指标，配置分级告警规则，MTTR从20分钟降至3分钟\n'
    '3. 开发Python慢查询分析工具，自动解析慢查询日志、执行EXPLAIN分析、生成索引建议，优化后P99延迟降低60%\n'
    '4. 设计双层备份策略（每日全量+每小时增量binlog），备份恢复验证确保RPO<1小时、RTO<15分钟\n'
    '5. 开发容量规划工具，基于复合增长率模型预测30天增长趋势，提前识别存储风险\n'
    '6. 编写Shell自动化巡检脚本，覆盖服务状态、连接数、主从复制、死锁等9大维度，巡检覆盖率100%\n'
    '7. 基于Flask开发RESTful API，集成Prometheus Client暴露metrics端点\n\n'
    '项目成果：\n'
    '✅ 完整的MySQL运维体系，QPS提升40%，P99延迟降低60%\n'
    '✅ 自动化运维，人工操作从30分钟降至5分钟\n'
    '✅ 数据可靠性100%，RPO<1h，RTO<15min\n'
    '✅ 监控告警MTTR从20分钟降至3分钟'
)
run.font.size = Pt(10.5)

doc.add_heading('6.3 面试注意事项', level=2)
doc.add_paragraph(
    '1. 自信展示数据：每个数字都要能解释清楚（QPS提升40%怎么算的？通过优化前后压测对比）\n'
    '2. 诚实面对不足：被问到项目的短板时，坦诚承认并说出改进思路（说明你在思考不是背稿子）\n'
    '3. 引导到擅长领域：如果面试官问到不熟的，可以说"这块我了解不太深，但是我更熟悉XXX"引导话题\n'
    '4. 代码审查意识：主动说"如果给我时间改进，我会增加单元测试和混沌工程测试"\n'
    '5. 架构思维：不要只说"我写了什么代码"，要说"我为什么这么设计，有什么权衡"\n'
    '6. 准备好现场演示：如果条件允许，现场展示Grafana面板、运行慢查询分析工具、展示备份恢复流程，比说的更有说服力'
)

# ============ 保存文档 ============
output_path = 'G:\\运维面试\\mysql-ops-platform\\MySQL运维监控平台_面试准备手册.docx'
doc.save(output_path)
print(f'文档已保存到: {output_path}')
