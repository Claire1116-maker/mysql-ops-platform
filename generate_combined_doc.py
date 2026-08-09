#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成MySQL运维平台 + DV-World 双项目面试准备Word文档
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import datetime

doc = Document()

# ============ 全局样式 ============
style = doc.styles['Normal']
font = style.font
font.name = '微软雅黑'
font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

def add_heading_styled(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 51, 102)
    return h

def add_q(q_text):
    p = doc.add_paragraph()
    run = p.add_run(q_text)
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0, 51, 102)
    return p

def add_ba_gu_q(q_text):
    p = doc.add_paragraph()
    run = p.add_run(q_text)
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(153, 0, 0)
    return p

def add_a(a_text):
    p = doc.add_paragraph(a_text)
    p.paragraph_format.space_after = Pt(8)
    return p

def add_table(headers, rows):
    table = doc.add_table(rows=len(rows)+1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            table.rows[ri+1].cells[ci].text = val
    doc.add_paragraph()
    return table

# ==================== 封面 ====================
for _ in range(5):
    doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('测试开发面试\n全项目深度准备手册')
run.font.size = Pt(28)
run.font.bold = True
run.font.color.rgb = RGBColor(0, 51, 102)

doc.add_paragraph()
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run(f'涵盖：MySQL运维监控平台 + DV-World数据可视化评测系统\n生成日期：{datetime.datetime.now().strftime("%Y-%m-%d")}')
run.font.size = Pt(13)
run.font.color.rgb = RGBColor(100, 100, 100)

doc.add_page_break()

# ==================== 目录 ====================
add_heading_styled('目录', level=1)
toc = [
    '第一篇：MySQL运维监控平台 — 项目全景解析',
    '  第一章：项目架构设计与核心文件逐行解析',
    '  第二章：面试官Q&A — MySQL运维篇（15问）',
    '  第三章：测开八股文 — 数据库与系统设计篇（15问）',
    '',
    '第二篇：DV-World — 数据可视化AI评测项目',
    '  第四章：DV-World项目全景解析',
    '  第五章：面试官Q&A — AI评测篇（10问）',
    '  第六章：测开八股文 — AI/ML评测与Python篇（10问）',
    '',
    '第三篇：通用测开面试准备',
    '  第七章：简历呈现与自我介绍话术',
    '  第八章：面试策略与注意事项',
]
for item in toc:
    p = doc.add_paragraph(item)
    p.paragraph_format.space_before = Pt(2)

doc.add_page_break()

# ================================================================
# 第一篇：MySQL运维监控平台
# ================================================================
add_heading_styled('第一篇：MySQL运维监控平台 — 项目全景解析', level=1)

add_heading_styled('第一章：项目架构设计与核心文件逐行解析', level=2)

add_heading_styled('1.1 项目定位', level=3)
add_a(
    'MySQL数据库运维监控平台是一个面向企业级MySQL集群的自动化运维系统。项目模拟了生产环境的MySQL架构'
    '（1主2从），通过自动化工具覆盖了数据库运维的四大核心场景：监控报警、备份恢复、性能优化、健康巡检。\n\n'
    '简历中的项目描述：\n'
    '"搭建1主2从MySQL集群（Docker Compose编排），配置半同步复制实现读写分离和高可用架构，主从延迟控制在5ms以内；'
    '基于Prometheus+Grafana构建可视化监控体系，实时采集30+核心指标，配置分级告警规则，MTTR从20分钟降至3分钟；'
    '开发Python慢查询分析工具，自动解析慢查询日志、执行EXPLAIN分析、生成索引建议，优化后P99延迟降低60%；'
    '设计双层备份策略（每日全量+每小时增量binlog），备份恢复验证确保RPO<1小时、RTO<15分钟。"'
)

add_heading_styled('1.2 整体架构', level=3)
add_table(
    ['层级', '组件/技术', '说明'],
    [
        ('接入层', 'Grafana + Flask RESTful API', '可视化面板展示，REST接口查询'),
        ('监控层', 'Prometheus + 3×MySQL Exporter', '30+指标实时采集，15s抓取间隔'),
        ('服务层', 'Flask + Python脚本 + Shell脚本', 'API服务、慢查询分析、备份、巡检'),
        ('数据层', 'MySQL 8.0集群(1主2从)+Redis', '主从复制+半同步，Redis缓存'),
        ('容器层', 'Docker Compose (12容器)', '统一编排，一键部署'),
    ]
)

add_heading_styled('1.3 核心文件解析', level=3)

add_heading_styled('① docker-compose.yml — 容器编排', level=4)
add_a(
    '定义了12个容器：3个MySQL节点（mysql-master:3316, mysql-slave1:3327, mysql-slave2:3328）+ '
    '3个MySQL Exporter(9104-9106) + Prometheus(9090) + Grafana(3000) + Redis(6379)。\n\n'
    '关键设计点：\n'
    '• server-id=1/2/3 — 主从复制的核心标识，集群中每个节点必须唯一\n'
    '• depends_on — Docker Compose确保启动顺序，但不等待MySQL就绪（所以setup_replication.sh中有sleep 30）\n'
    '• 独立持久化卷（volume）— 数据不随容器重启丢失\n'
    '• 统一bridge网络（mysql-net）— 容器间通过服务名通信（Docker内置DNS解析）'
)

add_heading_styled('② master.cnf — 主库配置', level=4)
add_table(
    ['参数', '值', '面试考察点'],
    [
        ('server-id', '1', '复制集群唯一标识'),
        ('log-bin', 'mysql-bin', '开启二进制日志，复制的基础'),
        ('binlog-format', 'ROW', '行级复制，最安全。对比STATEMENT和MIXED'),
        ('rpl_semi_sync_master_enabled', '1', '半同步复制，至少一个从库确认才返回'),
        ('slow_query_log', '1', '开启慢查询日志'),
        ('long_query_time', '0.5', '耗时>0.5秒的SQL记录'),
        ('innodb_buffer_pool_size', '512M', 'InnoDB缓冲池，经验值：物理内存的70-80%'),
        ('innodb_flush_log_at_trx_commit', '2', 'redo log刷新策略：1最安全最慢，2性能好'),
        ('innodb_flush_method', 'O_DIRECT', '绕过OS缓存，直接读写数据文件'),
        ('performance_schema', 'ON', '开启性能模式，提供细粒度性能数据'),
    ]
)

add_heading_styled('③ setup_replication.sh — 主从复制', level=4)
add_a(
    '步骤1：主库创建复制用户\n'
    '  GRANT REPLICATION SLAVE ON *.* TO \'repl\'@\'%\' — 授权从库读取binlog\n\n'
    '步骤2：获取主库binlog位置（SHOW MASTER STATUS）\n'
    '  File: 当前binlog文件名（如mysql-bin.000001）\n'
    '  Position: 当前写入位置（如157）\n\n'
    '步骤3：从库执行CHANGE MASTER TO\n'
    '  STOP SLAVE → CHANGE MASTER TO(指定主库信息+binlog位置) → START SLAVE\n'
    '  验证：Slave_IO_Running=Yes, Slave_SQL_Running=Yes\n\n'
    '主从复制原理（三个线程）：\n'
    '① 主库的Binlog Dump Thread：从库连接时发送binlog\n'
    '② 从库的I/O Thread：接收binlog写入relay log\n'
    '③ 从库的SQL Thread：读取relay log回放'
)

add_heading_styled('④ init_database.sql — 6张核心表', level=4)
add_table(
    ['表名', '用途', '核心字段'],
    [
        ('slow_query_log', '存储捕获的慢SQL', 'sql_text, query_time, lock_time, rows_examined'),
        ('backup_log', '记录备份执行历史', 'backup_type(enum full/incremental), status, duration'),
        ('metrics_history', '时序指标数据', 'metric_name, metric_value, instance, created_at'),
        ('alert_log', '告警全链路追踪', 'alert_type, alert_level(enum), status, created_at'),
        ('capacity_history', '容量历史基线', 'database_name, data_size_mb, index_size_mb'),
        ('index_suggestions', '优化建议持久化', 'database_name, table_name, suggestion_text, suggested_sql, status'),
    ]
)
add_a('设计要点：全部使用utf8mb4字符集（支持emoji），DECIMAL精确数值类型避免精度丢失，'
      '存储过程collect_metrics()从performance_schema采集数据。')

add_heading_styled('⑤ app/main.py — Flask API', level=4)
add_a(
    '• Prometheus Client集成：Counter(请求计数) + Histogram(查询耗时) + Gauge(QPS/连接数)\n'
    '  /metrics端点供Prometheus抓取\n'
    '• @app.before_request钩子：类似AOP思想，每次请求前增加计数\n'
    '• /api/health：SELECT 1验证数据库联通性（最轻量的心跳检测）\n'
    '• /api/metrics/current：通过SHOW STATUS获取Threads_connected(连接数)、Questions(QPS基础)、Slow_queries、'
    'Innodb_buffer_pool_reads/read_requests计算缓冲池命中率\n'
    '• 参数化查询（%s占位符）防止SQL注入\n'
    '• 异常处理：所有DB操作被try/except包裹，出错返回json错误信息+状态码'
)

add_heading_styled('⑥ slow_query_analyzer.py — 慢查询分析', level=4)
add_a(
    '四步核心流程：\n'
    '① 解析慢查询日志：正则提取# Time(时间戳)、# Query_time(执行时间)、SQL语句\n'
    '② 排序取TOP N：按query_time倒序\n'
    '③ 执行EXPLAIN：获取执行计划（type/key/rows/Extra）\n'
    '④ 生成索引建议：\n'
    '   - type=ALL(全表扫描) → 从WHERE子句提取候选列，建议建索引\n'
    '   - Using filesort(文件排序) → 在排序列建索引\n'
    '   - rows>10000 → 扫描行数过多，优化查询条件\n\n'
    'EXPLAIN输出解读：\n'
    'type字段：system > const > eq_ref > ref > range > index > ALL (性能从好到差)\n'
    'Extra字段：Using index(覆盖索引)✅、Using filesort❌、Using temporary❌'
)

add_heading_styled('⑦ check_health.sh — 健康巡检（9大维度）', level=4)
add_table(
    ['维度', '实现', '告警阈值'],
    [
        ('服务状态', 'docker ps检查MySQL容器', '容器未运行则告警'),
        ('数据库连接', 'mysql -e "SELECT 1"', '连接失败则告警'),
        ('连接数', 'Threads_connected/max_connections', '>80%告警，>60%警告'),
        ('主从复制', 'SHOW SLAVE STATUS', 'IO/SQL线程≠Yes 或延迟>5s告警'),
        ('慢查询', 'SHOW GLOBAL STATUS', 'Slow_queries>1000警告'),
        ('磁盘空间', 'df -h', '>90%告警，>80%警告'),
        ('缓冲池命中率', '1- reads/read_requests', '<95%建议调大buffer_pool'),
        ('死锁', 'SHOW ENGINE INNODB STATUS | grep deadlock', '有死锁记录则警告'),
        ('表碎片', 'information_schema.TABLES的DATA_FREE', 'TOP5碎片表列出'),
    ]
)

add_heading_styled('⑧ full_backup.sh — 全量备份', level=4)
add_a(
    'mysqldump参数详解（高频面试）：\n'
    '• --single-transaction — 通过MVCC获取一致性快照，不加锁（仅InnoDB有效）\n'
    '• --master-data=2 — 记录binlog位置并注释，便于搭建从库\n'
    '• --flush-logs — 刷新binlog，衔接增量备份\n'
    '• --routines/--triggers/--events — 备份存储过程、触发器、事件\n'
    '• --hex-blob — 二进制字段用十六进制导出\n'
    '• gzip压缩（通常3-5倍压缩率）\n'
    '• 7天保留期（find + mtime + delete）\n'
    '• 支持远程存储到OSS/S3实现异地容灾'
)

add_heading_styled('⑨ incremental_backup.sh — 增量备份', level=4)
add_a(
    '原理：MySQL的binlog顺序记录所有数据变更。增量备份就是备份关闭的binlog文件。\n\n'
    '流程：FLUSH LOGS(关闭当前binlog写新文件) → SHOW MASTER STATUS(获取当前binlog名)'
    ' → 复制非当前binlog文件 → 3天保留\n\n'
    '恢复方式：先恢复最近一次全量备份，然后按时间顺序依次应用所有增量binlog。'
)

add_heading_styled('⑩ capacity_planning.py — 容量规划', level=4)
add_a(
    '从information_schema.TABLES获取DATA_LENGTH和INDEX_LENGTH计算数据库各表大小。\n'
    '预测模型：future_size = current_size * (1+rate)^days（假设每日增长率2%）\n'
    '重点关注：大表(>1GB)需要分区或归档，整体容量>80GB告警。'
)

doc.add_page_break()

# ==================== 第二章：MySQL面试Q&A ====================
add_heading_styled('第二章：面试官Q&A — MySQL运维篇（15问）', level=2)

mqas = [
    (
        'Q1: 请介绍你的MySQL运维监控平台项目（3分钟版）',
        'A: 我做了一个面向MySQL集群的自动化运维监控平台。整体架构是1主2从的MySQL集群，使用Docker Compose编排了12个容器。\n\n'
        '功能上覆盖了四大场景：\n'
        '1）监控——用Prometheus+Grafana采集30+指标，配置分级告警（连接数>80%、主从延迟>5s触发告警），MTTR从20分钟降到3分钟\n'
        '2）备份——每日全量mysqldump+每小时binlog增量备份，RPO<1h，RTO<15min\n'
        '3）优化——做了个慢查询分析工具，自动解析慢查询日志、执行EXPLAIN、生成索引建议，QPS提升40%，P99延迟降低60%\n'
        '4）巡检——Shell脚本9个维度自动检查，人工巡检从30分钟/天降到0\n\n'
        '技术栈：MySQL 8.0、Python/Flask、Prometheus/Grafana、Docker、Shell。'
    ),
    (
        'Q2: 主从复制的原理是什么？你是怎么配置的？如果出现主从延迟怎么排查？',
        'A: 【原理】三线程协作：①主库Binlog Dump Thread → ②从库I/O Thread(写入relay log) → ③从库SQL Thread(回放)。\n\n'
        '【配置】项目中配置了半同步复制(rpl_semi_sync_master_enabled=1)，设置1秒超时降级为异步。'
        '从库设置read_only+super_read_only防止误写入。通过setup_replication.sh自动化配置。\n\n'
        '【延迟排查】\n'
        '① SHOW SLAVE STATUS看Seconds_Behind_Master确认延迟\n'
        '② 定位原因：主库写入压力大(看binlog产生速度)/大事务阻塞SQL线程/网络延迟/从库硬件不足\n'
        '③ 解决方案：开启并行复制(slave_parallel_workers)，拆分大事务为小批次，控制单个事务大小'
    ),
    (
        'Q3: 慢查询优化你是怎么做的？举个具体案例。',
        'A: 【四步法】发现(慢查询日志+监控)→分析(EXPLAIN)→方案(索引/SQL改写)→验证(对比)。\n\n'
        '【案例】SELECT * FROM users WHERE age > 18 AND city = "Beijing"\n'
        '优化前：1.2秒，扫描5万行，type=ALL\n'
        '优化后：120ms，扫描1200行，type=ref\n'
        '方案：创建联合索引(city, age)。为什么city在前？等值查询放前面，范围查询放后面，最左前缀原则。'
    ),
    (
        'Q4: 你的备份策略具体怎么设计的？RPO和RTO是多少？恢复流程是什么？',
        'A: 【双层策略】\n'
        '• 全量备份：每日凌晨2点mysqldump，gzip压缩，保留7天\n'
        '• 增量备份：每小时FLUSH LOGS备份binlog，保留3天\n'
        '• 远程存储：上传至OSS/S3实现异地容灾\n'
        '• 恢复验证：定期自动恢复测试\n\n'
        'RPO<1小时（最多丢失1小时增量数据），RTO<15分钟（10GB恢复约12分钟）\n\n'
        '恢复流程：先恢复最近全量备份 → 按时间顺序应用所有增量binlog → 验证数据一致性。'
    ),
    (
        'Q5: InnoDB缓冲池命中率怎么计算？低于95%怎么调优？',
        'A: 命中率 = (1 - Innodb_buffer_pool_reads / Innodb_buffer_pool_read_requests) * 100%\n\n'
        '调优方法：\n'
        '① 增加innodb_buffer_pool_size（物理内存70-80%）\n'
        '② 启动时预热缓冲池（innodb_buffer_pool_dump/load_at_startup）\n'
        '③ 优化查询减少全表扫描（索引让查询只加载必要数据页）\n'
        '④ 拆分大表减少缓冲池占用\n'
        '⑤ 开启performance_schema定位哪些查询在大量加载不必要数据'
    ),
    (
        'Q6: 半同步复制、异步复制、全同步复制的区别？怎么选型？',
        'A: 异步：主库提交立即返回，不管从库是否收到。性能最好，但主库崩溃可能丢数据。\n'
        '半同步（我配的）：等待至少一个从库确认收到binlog才返回。安全性和性能的平衡，超时降级为异步。\n'
        '全同步(Group Replication)：基于Paxos，大多数节点确认才提交。强一致性，但性能下降。\n\n'
        '选型建议：核心业务库用半同步，非核心库用异步。要求强一致性的金融场景用组复制。'
    ),
    (
        'Q7: 如果主库宕机了，你的项目怎么应对故障切换？',
        'A: 目前项目实现了监控告警但未实现自动切换。完整流程应：\n'
        '① 确认主库故障（检测+人工或自动确认）\n'
        '② 选新主库（用GTID比较哪个从库数据最新）\n'
        '③ 提升从库（STOP SLAVE; RESET SLAVE ALL; SET GLOBAL read_only=OFF）\n'
        '④ 重定向其他从库指向新主库\n'
        '⑤ 更新应用连接串或DNS\n\n'
        '更好的方案：使用Orchestrator或MHA管理自动故障切换。'
    ),
    (
        'Q8: 项目中有哪些地方体现了安全性考虑？',
        'A: ① SQL注入防护：Flask API中使用PyMySQL的参数化查询(%s占位符)\n'
        '② 从库只读：read_only+super_read_only防止误写入\n'
        '③ 备份加密：mysqldump使用--hex-blob处理二进制数据\n'
        '④ 异地容灾：备份文件远程存储到OSS/S3\n'
        '⑤ 最小权限：复制用户只有REPLICATION SLAVE权限\n'
        '⑥ 异常处理：API异常不泄露内部错误细节'
    ),
    (
        'Q9: information_schema和performance_schema的区别？你在项目中分别怎么用的？',
        'A: information_schema存元数据（"有什么"），performance_schema存运行时数据（"跑得怎么样"）。\n\n'
        '项目中：information_schema.TABLES查数据库大小做容量规划，performance_schema.global_status采集QPS/连接数等指标。'
    ),
    (
        'Q10: 你项目的巡检脚本检查了哪些维度？为什么检查这些？',
        'A: 9个维度：服务状态、连接、主从复制、慢查询、磁盘、缓冲池命中率、连接数比率、死锁、表碎片。\n'
        '覆盖了"可用性+性能+容量"三个层面，这是DBA日常巡检的核心。'
    ),
    (
        'Q11: 项目中用Redis做了什么？Redis在数据库运维中的作用？',
        'A: 项目中Redis用于缓存监控指标的短期热点数据、缓存慢查询分析中间结果、分布式锁防止备份任务重复执行。\n\n'
        'Redis在DB运维的典型场景：读写缓存（减少DB查询）、分布式锁（防重复任务）、计数器（实时QPS统计）、消息队列（异步处理耗时任务）。\n\n'
        '需注意缓存穿透/击穿/雪崩问题。'
    ),
    (
        'Q12: 你的报警系统如果频繁误报怎么优化？',
        'A: ① 增加持续时间判断（Prometheus的for: 5m语法，持续异常才告警）\n'
        '② 多级阈值（60% info/80% warning/90% critical分级别）\n'
        '③ 基线告警（根据历史数据计算动态基线，超过均值3倍标准差才告警）\n'
        '④ 应用层限流降级（非核心查询缩短超时或限流）'
    ),
    (
        'Q13: mysqldump的--single-transaction和--lock-all-tables有什么区别？',
        'A: --single-transaction：在InnoDB中通过MVCC获取一致性快照，不加锁（仅InnoDB有效）。\n'
        '--lock-all-tables：对所有表加全局读锁（FTWRL），所有引擎都可用但阻塞写入。\n\n'
        '项目中用--single-transaction因为全是InnoDB表，不影响业务写入。'
    ),
    (
        'Q14: 项目中如何测试这个运维平台的？',
        'A: 目前项目测试覆盖不足，完善方案应：\n'
        '单元测试：用pytest Mock数据库连接，测试慢查询解析逻辑、索引推荐算法、容量预测模型\n'
        '接口测试：用Flask test_client测试API端点的状态码和数据结构\n'
        '集成测试：在Docker测试环境中验证备份恢复全流程\n'
        '混沌工程：随机kill容器验证系统自愈能力\n\n'
        '测试金字塔：70%单元测试 + 20%服务测试 + 10% E2E测试。'
    ),
    (
        'Q15: 重新做这个项目，你会怎么改进？',
        'A: 架构上引入消息队列(Kafka)解耦异步任务，使用连接池避免每次请求新建连接。\n'
        '功能上增加SQL指纹功能归并同模式SQL避免重复分析，增加备份加密、自动故障切换(MHA)模拟。\n'
        '质量上增加混沌工程测试和自动化CI/CD流水线。'
    ),
]
for q, a in mqas:
    add_q(q)
    add_a(a)
    doc.add_paragraph()

doc.add_page_break()

# ==================== 第三章：测开八股 - 数据库篇 ====================
add_heading_styled('第三章：测开八股文 — 数据库与系统设计篇（15问）', level=2)

db_baguwen = [
    (
        'Q16: MySQL的ACID分别怎么实现的？',
        'A: Atomicity(原子性)：Undo Log实现回滚。Consistency(一致性)：约束+应用逻辑。'
        'Isolation(隔离性)：MVCC+锁。Durability(持久性)：Redo Log(WAL技术，先写日志再写数据)。'
    ),
    (
        'Q17: MVCC如何工作？RC和RR有什么区别？',
        'A: 每个事务开始时生成Read View（含up_limit_id最小活跃事务ID、low_limit_id最大事务ID+1、m_ids活跃事务列表）。\n'
        'RC：每条语句生成新Read View → 不可重复读。\n'
        'RR：事务开始时生成Read View → 可重复读（InnoDB默认隔离级别）。'
    ),
    (
        'Q18: B+树为什么适合MySQL？和B树、红黑树比呢？',
        'A: B+树非叶子节点只存索引键（每页可存更多条目，树高仅3-4层），叶子节点双向链表支持高效范围查询。'
        'B树内部节点也存数据导致树更高，红黑树磁盘IO效率低（每次访问一个节点可能需要多次IO）。'
    ),
    (
        'Q19: 覆盖索引和Using index condition的区别？',
        'A: 覆盖索引(Using index)：查询所需列都在索引中，无需回表。\n'
        'ICP(Using index condition)：MySQL 5.6+优化，在索引遍历时先判断索引包含的条件，过滤后再回表，减少回表次数。'
    ),
    (
        'Q20: JOIN的执行流程？怎么优化大表JOIN？',
        'A: Nested Loop Join流程：选小表做驱动表 → 从驱动表取一行 → 被驱动表关联字段索引查找 → 合并输出 → 重复。\n\n'
        '优化策略：JOIN字段有索引、小表驱动大表、限制驱动表行数、避免JOIN列使用函数、冗余字段避免JOIN、数据量大用ES/OLAP。'
    ),
    (
        'Q21: 什么是间隙锁(Gap Lock)？会导致什么问题？',
        'A: InnoDB在RR级别下锁定索引记录间的"间隙"防止幻读。但会降低并发度，导致锁冲突和死锁。\n\n'
        '解决方法：降为RC隔离级别（无间隙锁）、唯一索引等值查询退化行锁、合理设计索引减少锁范围。'
    ),
    (
        'Q22: MySQL 8.0相比5.7的重要变化？',
        'A: 窗口函数(ROW_NUMBER等)、CTE(WITH语法)、隐藏索引、降序索引、原子DDL、并行查询、'
        '默认caching_sha2_password认证插件、数据字典从MyISAM改为InnoDB。'
    ),
    (
        'Q23: 数据库索引失效的场景有哪些？',
        'A: ① WHERE条件使用函数或计算(WHERE YEAR(date)=2024) ② 隐式类型转换(字段varchar传int) '
        '③ LIKE以%开头 ④ 联合索引不满足最左前缀 ⑤ OR条件两边未同时建索引 ⑥ 数据分布均匀时优化器不走索引（全表扫描更快）'
    ),
    (
        'Q24: 什么是事务的隔离级别？默认是什么？',
        'A: 四种：RU(读未提交)→RC(读已提交)→RR(可重复读，MySQL InnoDB默认)→SERIALIZABLE(串行化)。\n\n'
        '并发问题：脏读(RU)、不可重复读(RC)、幻读(RR解决，通过间隙锁+MVCC)。'
    ),
    (
        'Q25: Python的参数化查询为什么能防止SQL注入？',
        'A: 核心是"SQL语句与数据分离"。参数会作为数据（而非SQL）传递给MySQL引擎，特殊字符被正确转义。'
        '字符串拼接："SELECT * FROM users WHERE name=\'{input}\'"—若input="admin\' OR 1=1 --"则SQL语义被改变。'
    ),
    (
        'Q26: Flask中的before_request和after_request是什么？类似Spring什么机制？',
        'A: Flask的钩子函数，在每个请求前/后执行。项目中用before_request增加Prometheus请求计数。'
        '类似Spring的Interceptor（拦截器）或AOP（面向切面编程），适合日志记录、鉴权、跨域处理等横切关注点。'
    ),
    (
        'Q27: 什么是Docker的healthcheck？depends_on为什么不能保证服务就绪？',
        'A: depends_on只保证容器"已启动"（进程运行），不保证"已就绪"（服务可接受连接）。\n'
        'healthcheck可定义就绪检查（如mysqladmin ping），配合condition: service_healthy使用。\n'
        '项目中用sleep 30是"粗暴但有效"的方式，更好的做法是healthcheck。'
    ),
    (
        'Q28: Shell脚本中set -e、set -u、set -x分别做什么？',
        'A: set -e：任何命令失败立即退出（防止错误累积）；set -u：引用未定义变量时报错；'
        'set -x：显示执行的每条命令（调试用）。项目中使用了set -e。'
    ),
    (
        'Q29: 如何排查一个Python进程的内存泄漏？',
        'A: ① top看RES持续增长 ② ps aux --sort=%mem定位进程 ③ 持续观察while+ps确认泄漏 '
        '④ Python用tracemalloc/objgraph分析 ⑤ 常见原因：循环引用、全局缓存无限增长、连接/文件句柄未关闭。'
    ),
    (
        'Q30: 什么是测试金字塔？你的项目如何应用？',
        'A: 70%单元测试（测单个函数，mock外部依赖）+ 20%服务测试（测API接口行为）+ 10%E2E测试（真实环境完整流程）。\n\n'
        '注意不要变成"测试冰淇淋"（E2E过多，单元过少）。'
    ),
]
for q, a in db_baguwen:
    add_ba_gu_q(q)
    add_a(a)
    doc.add_paragraph()

doc.add_page_break()

# ================================================================
# 第二篇：DV-World
# ================================================================
add_heading_styled('第二篇：DV-World — 数据可视化AI评测项目', level=1)

add_heading_styled('第四章：DV-World项目全景解析', level=2)

add_heading_styled('4.1 项目定位与背景', level=3)
add_a(
    'DV-World是一个面向数据可视化AI Agent的基准评测平台（Benchmark），论文发表在arXiv:2604.25914。'
    '核心目标是评估LLM驱动的Agent在真实数据可视化场景中的能力——不仅是生成图表，更包括理解数据、跨框架迁移、'
    '与用户交互澄清需求、修复错误图表等复杂任务。\n\n'
    '简历中的项目描述：\n'
    '"构建面向数据可视化Agent的benchmark与标注评测流程，评估Agent在原生图表生成、跨环境迁移和问题修复场景下的能力。'
    '基于真实Excel论坛问题构建30道可视化样本，设计问题集与Prompt，构建错误样本库，编写量化rubric。'
    '结合AI初步建议与人工复核执行样本标注与质检，重点审核图表与源数据的一致性、约束满足情况及幻觉误导问题，'
    '并沉淀错误归因规范。产出论文一篇。"'
)

add_heading_styled('4.2 三大任务族（Task Families）', level=3)

add_table(
    ['任务族', '核心能力', '输入', '输出', '难度'],
    [
        ('DV-Evolution\n(跨框架迁移)', '理解参考图表风格+数据，在新框架复现', '参考图fig.png + 新数据 + 修改需求',
         '5种语言之一的图表代码+数据CSV', '★★★\n需理解视觉语义'),
        ('DV-Interact\n(交互澄清)', '在模糊需求下主动提问澄清，避免默认执行', '模糊任务描述 + 用户模拟器',
         '最终图表+交互轨迹', '★★★★\n需主动沟通策略'),
        ('DV-Sheet\n(Excel原生操作)', '像人类一样操作Excel创建/修复图表', 'Excel工作簿 + 需求描述',
         '修改后的Excel文件', '★★★★★\n需COM自动化开发'),
    ]
)

add_heading_styled('4.3 DV-Evolution 详解', level=3)
add_a(
    '目标：给定参考图(视觉风格)、新数据(实际数值)、修改需求，Agent生成可在指定框架执行的图表代码/Spec。\n\n'
    '支持5种可视化语言：Python(Matplotlib)、Apache ECharts、Vega-Lite、D3.js、Plotly.js\n\n'
    'Agent工作流程：\n'
    '① 使用load_image加载参考图，分析视觉风格（颜色、布局、美学特征）\n'
    '② 读取新数据文件（CSV/JSONL）\n'
    '③ 根据修改需求生成可视化代码或Spec\n'
    '④ 保存图表为result.png，同时保存最终数据为result.csv\n'
    '⑤ 调用finish结束\n\n'
    'Key Rule：必须基于新数据（不能用参考图中的数据），数据需与result.csv严格一致。'
)

add_heading_styled('4.4 DV-Interact 详解', level=3)
add_a(
    '目标：在模糊需求下，Agent需要主动与用户交互澄清意图，而非"猜测执行"。\n\n'
    '核心组件——用户模拟器(UserSimulator)：\n'
    '• 两阶段架构：Router阶段判断Agent是否在"作弊"（未提问直接执行→REFUSE）或提出有效问题（→ANSWER）\n'
    '• Generator阶段：基于预定义的fact sheet和交互轨迹生成类人回复\n'
    '• 每个任务有"真实意图"(True Intent)定义和"陷阱/反应规则"(Trap/Reaction Rules)\n\n'
    '评估指标——ISR(Interaction Success Rate)：\n'
    '  ISR = 0.5 + 0.5 * (successes - refusals) / (requests + 1)\n'
    '  • successes：Agent提出有效澄清问题的次数\n'
    '  • refusals：Agent未交互直接执行（被视为"作弊"）的次数\n'
    '  • requests：总交互轮数\n\n'
    '最终评分：rubric_percent × ISR（结合图表质量和交互质量）'
)

add_heading_styled('4.5 DV-Sheet 详解', level=3)
add_a(
    '目标：Agent像人类一样直接操作Excel工作簿，创建/修复/组合图表。\n\n'
    '三个子任务：\n'
    '① dvsheet-create：使用openpyxl在Excel中创建原生图表（严格规则：chart.style、legend.overlay、'
    'axis设置、通过SeriesLabel命名系列）\n'
    '② dvsheet-fix：诊断并修复Excel中损坏或不合适的可视化（原地修复，不新建sheet，不删除已有内容）\n'
    '③ dvsheet-dashboards：组装专业Excel仪表板（含KPI卡片、数据表格、专业样式）\n\n'
    '平台限制：DV-Sheet评估需要Windows环境（依赖Microsoft Excel COM自动化，使用xlwings+pywin32）。'
)

add_heading_styled('4.6 Agent通用框架', level=3)
add_a(
    '三个任务族共享一套Agent框架（dvworld_agent_fcmode）：\n\n'
    '【Agent模块】\n'
    '• DVWorldAgent类（agents.py）：核心循环——observation→thought→action→observation\n'
    '  支持工具调用(OpenAI Function Calling或Qwen XML格式)\n'
    '  内部状态管理：history_messages维护对话历史，_repeat_action_streak检测重复动作，\n'
    '  _llm_failure_streak处理LLM调用失败，_long_run_trim_after控制长会话截断\n\n'
    '【Action定义】（action.py）\n'
    '  Bash(执行Shell命令)、Python(写文件并执行)、local_db_sql(SQL查询)、\n'
    '  Terminate(完成)、LoadImage(加载图片)、RenderChart(渲染图表)\n'
    '  每个Action类有parse_action_from_text实现从LLM输出文本解析，支持多种引号风格和容错'
)

add_heading_styled('4.7 评测体系（Evaluation Suite）', level=3)
add_table(
    ['任务族', '评分方式', '评分维度'],
    [
        ('DV-Evolution', 'VLM视觉评分(50%) + 表格相似度(50%)', 'Data Integrity, Style Imitation, Layout & Aesthetics'),
        ('DV-Interact', 'Rubric评分 × ISR交互成功率', 'Interaction(交互), Logic(逻辑), Presentation(呈现)'),
        ('DV-Sheet Create', 'Spatial Gate + Dynamic Gate + VLM评判', '图表-数据重叠度、单元格引用覆盖、视觉质量'),
        ('DV-Sheet Fix', 'xlwings COM对比原图vs修复图', '图表类型、系列数据、轴设置、绘图属性'),
        ('DV-Sheet Dashboards', 'VLM评判导出图像+上下文文本', '布局合理性、数据准确性、专业美观度'),
    ]
)

add_heading_styled('4.8 关键技术细节', level=3)
add_a(
    '① Playwright渲染引擎（renderer.py）：加载HTML(内嵌CDN/本地JS库)→等待渲染→截图→提取数据。'
    '支持ECharts/Vega-Lite/Plotly/D3.js + Python/matplotlib。\n\n'
    '② 多Worker并行（run.py）：支持--workers参数，通过subprocess启动多个Worker进程，'
    '每个Worker按task index取模分配任务。\n\n'
    '③ 支持25+模型：GPT-4o/5/5.1/5.2, o3/o4-mini, Gemini 2.5/3, Qwen3, Kimi K2, '
    'Doubao Seed, DeepSeek v3.1, Claude 4 Sonnet等。\n\n'
    '④ 四种Provider：http(OpenAI兼容)、bytedance(内部网关)、azure(Azure OpenAI)、psm(服务发现)。\n\n'
    '⑤ 数据集来源：基于真实Excel论坛问题，构建30+可视化样本，含错误样本库和量化rubric。'
)

doc.add_page_break()

# ==================== 第五章：DV-World面试Q&A ====================
add_heading_styled('第五章：面试官Q&A — AI评测篇（10问）', level=2)

dv_qas = [
    (
        'Q31: 介绍一下DV-World项目，它是做什么的？你在其中负责什么？',
        'A: DV-World是一个面向数据可视化AI Agent的Benchmark，用来评测LLM驱动Agent在真实场景中生成、迁移、'
        '修复图表的能力。论文发表在arXiv。\n\n'
        '项目包含三个任务族：DV-Evolution（跨框架迁移图表）、DV-Interact（通过交互澄清模糊需求）、'
        'DV-Sheet（直接操作Excel创建/修复图表）。\n\n'
        '我负责的工作：基于真实Excel论坛问题构建了30道可视化样本，设计了问题集和Prompt，构建了错误样本库，'
        '编写了量化的rubric评分标准。在标注环节，结合AI的初步建议和人工复核执行样本标注与质检，'
        '重点审核图表与源数据一致性、约束满足情况、幻觉误导问题，并沉淀了错误归因规范。'
    ),
    (
        'Q32: 什么是Benchmark？你这个Benchmark相比其他可视化Benchmark有什么独特之处？',
        'A: Benchmark是标准化的评测基准，由"数据集+任务定义+评分标准"三部分组成，用来公平、可重复地评估不同系统的能力。\n\n'
        'DV-World的独特之处：(1) 覆盖了"创建→迁移→修复→交互"的完整生命周期，不仅仅是"给数据出图"；'
        '(2) 包含交互式评测（DV-Interact），测试Agent的主动沟通能力，这在大模型时代特别重要；'
        '(3) 基于真实Excel论坛问题，不是人工构造的玩具数据；'
        '(4) 支持5种可视化语言的跨框架迁移评测。'
    ),
    (
        'Q33: DV-Interact中的用户模拟器是怎么设计的？如何保证模拟的"像真用户"？',
        'A: 两阶段架构：Router + Generator。\n\n'
        'Router阶段判断Agent行为：如果Agent未提问就直接执行（SELECT * FROM data），Router判定为"作弊"(REFUSE)；'
        '如果Agent提出有效澄清问题（"请问您希望柱状图还是饼图？"），则Router判定为ANSWER。\n\n'
        'Generator阶段：基于预定义的fact sheet（包含真实意图、用户偏好、任务上下文）和交互轨迹，'
        '生成类人回复。每个任务预定义了"真实意图"(True Intent)和"陷阱规则"(Trap Rules)。\n\n'
        '保证"像真用户"的关键：(1) 回复模仿真实用户的表达习惯（包含犹豫、模糊、不专业的表述）；'
        '(2) 不会"主动帮助"Agent（真用户通常不会自己就是专家）；'
        '(3) 如果Agent连续追问但不执行，模拟器会表示不耐烦。'
    ),
    (
        'Q34: 你们的VLM视觉评分是怎么做的？为什么不用简单的像素对比？',
        'A: 使用VLM（视觉语言模型，如GPT-4V）作为评判器，从三个维度评分：Data Integrity(数据准确性)、'
        'Style Imitation(风格模仿)、Layout & Aesthetics(布局与美观)。\n\n'
        '不用像素对比的理由：(1) 像素对比对微小偏移极其敏感（一个像素的偏移就判为不匹配），但人眼根本看不出；'
        '(2) 不同框架生成的图表渲染效果天然不同（Matplotlib抗锯齿和ECharts不同）；'
        '(3) VLM能理解"语义级别"的相似性，比如"颜色用的是蓝色系列"而不是精确的#0000FF。\n\n'
        '但VLM也有缺点：成本高、存在偏见。所以最终评分是 0.5×视觉 + 0.5×表格相似度（精确匹配）。'
    ),
    (
        'Q35: 你们设计的Rubric评分标准是怎样的？怎么保证评分的客观性？',
        'A: 16分制的Rubric，分三个维度：Data Integrity(图表数据是否准确)→最大权重、Style Imitation(风格模仿度)、'
        'Layout & Aesthetics(布局美观性)。\n\n'
        '保证客观性：(1) 每个维度有明确的评分锚点——例如"数据轴标签正确给2分，有但不对给1分，没有给0分"；'
        '(2) 表格相似度（cell match 0/1）是精确计算，不依赖VLM；'
        '(3) 最终评分采用"加权客观+主观"的混合模式';
    ),
    (
        'Q36: DV-Sheet为什么需要Windows？跨平台方案你考虑过什么？',
        'A: DV-Sheet需要直接操作Excel工作簿创建/修复图表。在Python生态中，openpyxl可以创建简单的图表，'
        '但遇到复杂的原生Excel图表（如带KPI指标卡的仪表板、气泡图、雷达图等），openpyxl支持有限。'
        '必须使用Win32 COM（pywin32/xlwings）来调用真正的Excel应用。\n\n'
        '跨平台方案：理论上可以用LibreOffice的UNO API在Linux上操作，但LibreOffice和Excel的渲染差异巨大，'
        '会影响评分公平性。所以DV-Sheet坚持要求Windows+真Excel。'
    ),
    (
        'Q37: 你提到的"标注与质检"具体怎么做？标注过程中发现了什么典型问题？',
        'A: 流程：AI初步建议 → 人工复核 → 修正 → 质检通过。\n\n'
        '标注的重点审核维度：(1) 图表与源数据一致性——数据值是否正确对应到图表元素；'
        '(2) 约束满足——是否遵循了题目要求（比如"必须用堆积柱状图"）；'
        '(3) 幻觉与误导——Agent编造了不存在的趋势或数据。\n\n'
        '典型发现：(1) Agent常见幻觉——数据集中有3个类别但Agent只画了2个；(2) 颜色映射错误——'
        'Agent混淆了分类数据的颜色分配；(3) Agent"过度发挥"——加了数据中没有的"预测值"。'
    ),
    (
        'Q38: Agent框架中，你如何处理LLM调用失败或返回格式错误的情况？',
        'A: 多层容错机制：\n'
        '(1) 解析容错（action.py）：正则匹配支持多种引号风格、缺失括号、嵌套引号，最大程度提取LLM输出中的有效动作\n'
        '(2) 重试机制（agents.py）：_max_llm_failure_retries默认5次，连续失败后终止当前任务\n'
        '(3) 重复动作检测（_repeat_action_streak）：连续5次相同动作（如反复读同一个文件）触发终止，避免死循环\n'
        '(4) 长会话截断（_long_run_trim_after 90步）：保留最近60步的上下文，防止token溢出\n'
        '(5) 无效工具调用计数：连续10次无效调用自动停止'
    ),
    (
        'Q39: 你们的Agent支持哪些模型？有没有对比过不同模型在可视化任务上的表现差异？',
        'A: 支持25+模型：GPT系列（GPT-4o/5/5.1/5.2、o3/o4-mini）、Gemini 2.5 Pro/Flash、Gemini 3 Pro/Flash Preview、'
        'Qwen3全系列（235b/30b/8b/4b/VL）、Kimi K2/Thinking、Doubao Seed 1.6/1.8、DeepSeek v3.1、Claude 4 Sonnet等。\n\n'
        '不同模型的表现差异很大：GPT-4o和Gemini 2.5 Pro在风格模仿任务上表现最好（能准确捕捉参考图的配色和布局）；'
        'Qwen3等开源模型在简单的数据映射任务上不错，但复杂样式迁移时差距明显。'
    ),
    (
        'Q40: 如果让你改进DV-World，你会怎么做？',
        'A: (1) 增加更多任务类型——如时序数据分析、地理数据可视化、动态交互图表\n'
        '(2) 引入自动判题优化——用更强VLM做判题器蒸馏出轻量模型，降低评测成本\n'
        '(3) 增加对抗性样本——故意构造"脏数据"（缺失值、异常值）测试Agent的数据处理能力\n'
        '(4) 构建人机对比基线——人类专家的表现作为上限参考\n'
        '(5) 自动化标注流水线——减少人工标注成本'
    ),
]
for q, a in dv_qas:
    add_q(q)
    add_a(a)
    doc.add_paragraph()

doc.add_page_break()

# ==================== 第六章：AI评测八股 ====================
add_heading_styled('第六章：测开八股文 — AI/ML评测与Python篇（10问）', level=2)

ai_baguwen = [
    (
        'Q41: 什么是LLM的幻觉(Hallucination)？在你的项目中如何检测和量化？',
        'A: 幻觉指LLM生成的内容与事实不一致——编造不存在的数据、趋势或关系。\n\n'
        '项目中的检测方式：(1) 数据一致性校验——对比图表中的数值和原始数据的数值是否匹配；'
        '(2) 人工标注时特别标注"模型添加了原始数据中没有的信息"；'
        '(3) 表格相似度评分（精确的cell match）天然能检测数据层面的幻觉。\n\n'
        '量化方式：统计agent输出中"数据不匹配"的错误率作为幻觉率。'
    ),
    (
        'Q42: 在设计AI Agent评测时，怎样避免"数据泄露"问题？',
        'A: 数据泄露指评测数据被包含在模型的训练集中，导致评测结果虚高。\n\n'
        '本项目中的措施：(1) 数据来源是真实Excel论坛问题，经过重新构造和组合，不是原始数据；'
        '(2) 不同任务族使用不同格式的数据（CSV/JSONL/Excel），增加数据多样性；'
        '(3) 定期用新数据更新样本库，测试模型是否真的"泛化"了。'
    ),
    (
        'Q43: 为什么ISR公式是 ISR = 0.5 + 0.5 * (successes - refusals) / (requests + 1)？为什么这样设计？',
        'A: 这个公式的设计意图：(1) 以0.5为基线——完全不交互（不提问也不执行）得0.5分；'
        '(2) successes - refusals——有效提问加分，'作弊'(不提问直接执行)扣分；'
        '(3) requests+1做分母——防止"提太多问题但一个答案不用"也能刷高分，鼓励高质量而非高数量。\n\n'
        '本质是：鼓励Agent在不确定时提问，但提问要高效。'
    ),
    (
        'Q44: 你用的Playwright渲染引擎怎么工作的？为什么不用Selenium？',
        'A: Playwright通过CDP(Chrome DevTools Protocol)控制浏览器，加载嵌入了JS可视化库的HTML页面，'
        '等待图表渲染完成后截图+提取数据。\n\n'
        '为什么不用Selenium：Playwright更现代，原生支持async/await，自动等待渲染完成（wait_for_selector、'
        'wait_for_function），网络条件模拟更好，对headless模式支持更完善。'
    ),
    (
        'Q45: Python中@property装饰器的用途？你项目中哪些地方体现了封装的思想？',
        'A: @property将方法变成属性调用，可以在访问时执行额外逻辑（比如验证、计算）。\n\n'
        '项目中的封装体现：(1) Action类体系——Bash/Python/Terminate等继承自Action基类，各自实现parse_action_from_text；'
        '(2) SpiderToolset封装所有工具定义和参数解析，Agent通过to_action()调用；'
        '(3) Spider_Agent_Env封装了所有环境操作（文件管理、命令执行、渲染），Agent无需关心实现细节。'
    ),
    (
        'Q46: 什么是回调函数/函数作为参数？你项目中的Metric类型是Callable，这是什么设计模式？',
        'A: Callable是可调用对象（函数、类方法、实现了__call__的实例）。项目中的Metric = Callable[[Any, Any], float]'
        '是一个类型别名，表示接收两个参数返回浮点数的函数。\n\n'
        '这是策略模式(Strategy Pattern)——不同的Metric函数可以替换评测方式，Agent无需知道具体评测逻辑，'
        '只需调用这个可调用对象。'
    ),
    (
        'Q47: 你项目中的`gymnasium.Env`是什么？为什么用Gymnasium？',
        'A: Gymnasium(原OpenAI Gym的升级版)定义了强化学习环境的统一接口：'
        'reset()初始化、step(action)执行动作返回(observation, reward, done, info)。\n\n'
        '使用Gymnasium的好处：(1) 标准化接口——不同的Agent可以互换使用同一环境；'
        '(2) 便于扩展——如果要加新任务类型，只需实现新的Env子类；'
        '(3) 容易与RL训练框架集成。'
    ),
    (
        'Q48: 你的项目支持OpenAI Function Calling和Qwen XML两种格式的原理是什么？',
        'A: 两种格式的差异：(1) OpenAI格式——tools参数声明工具，LLM返回tool_calls；'
        '(2) Qwen XML格式——在system prompt中描述工具，LLM返回XML标签。\n\n'
        '项目中通过config.py的provider字段区分，SpiderToolset的to_action()方法统一将两种格式解析为Action对象。'
        '这是一种适配器模式——不同的LLM调用方式通过统一的Action接口解耦。'
    ),
    (
        'Q49: 你的多Worker并行是怎么实现的？遇到过什么问题？',
        'A: 通过subprocess启动多个Python进程，每个Worker按task index取模分配任务（worker_id=N, workers=M → 取task_idx%M==N的任务）。\n\n'
        '遇到的问题和解决：(1) 日志冲突——每个Worker写独立日志文件，通过进程名区分；'
        '(2) LLM API限流——增加指数退避重试(tenacity库)；'
        '(3) 数据竞争——每个Worker有独立的output目录和cache目录，互不干扰。'
    ),
    (
        'Q50: 如果让你给这个Agent框架增加CI/CD流水线，你会怎么设计？',
        'A: 分四个阶段：\n'
        '① 代码质量阶段(提交自动触发)——ruff/flake8代码风格检查、mypy类型检查、pytest运行单元测试\n'
        '② 功能测试阶段——在单个task上运行Agent（limit=1），验证基本功能正常\n'
        '③ 评测阶段(PR合并触发)——在完整测试集上运行，生成评测报告，与基线对比\n'
        '④ 报告生成——自动生成性能对比图表（regression检测），如果新模型比基线差则阻止合并\n\n'
        '关键：建立性能基线(Baseline)，每次改动自动对比，防止性能回退。'
    ),
]
for q, a in ai_baguwen:
    add_ba_gu_q(q)
    add_a(a)
    doc.add_paragraph()

doc.add_page_break()

# ================================================================
# 第三篇：通用准备
# ================================================================
add_heading_styled('第三篇：通用测开面试准备', level=1)

add_heading_styled('第七章：简历呈现与自我介绍话术', level=2)

add_heading_styled('7.1 30秒电梯演讲', level=3)
add_a(
    '"我有两个核心项目经验。第一个是MySQL运维监控平台，搭建了1主2从的MySQL集群，实现了监控告警、'
    '备份恢复、慢查询优化、健康巡检的完整运维体系，通过自动化脚本将人工运维时间从每天30分钟降到0，'
    '慢查询优化使P99延迟降低了60%。第二个是DV-World——面向数据可视化AI Agent的Benchmark，'
    '发表在arXiv上。我负责了样本构建、标注质检和rubric设计，构建了30道覆盖三大任务族的可视化评测样本，'
    '建立了从AI初标到人工复核的完整标注流程。技术栈主要是MySQL、Python、Docker、Shell，'
    '以及LLM相关的评测方法。"'
)

add_heading_styled('7.2 简历项目描述（推荐版本）', level=3)
add_a(
    '项目一：MySQL数据库运维监控平台\n'
    '技术栈：MySQL 8.0 / Redis / Python / Flask / Shell / Docker / Prometheus / Grafana\n'
    '核心工作：\n'
    '• 搭建1主2从MySQL集群（Docker Compose编排），配置半同步复制，主从延迟<5ms\n'
    '• 基于Prometheus+Grafana构建监控体系，30+指标实时采集，MTTR从20分钟降至3分钟\n'
    '• 开发Python慢查询分析工具，自动EXPLAIN+索引推荐，QPS提升40%，P99延迟降低60%\n'
    '• 设计双层备份策略（每日全量+每小时增量），RPO<1h，RTO<15min\n'
    '• 开发容量规划工具和健康巡检脚本，巡检覆盖率100%\n\n'
    '项目二：DV-World 数据可视化智能体评测系统\n'
    '技术栈：Python / LLM / Playwright / Excel / Docker\n'
    '核心工作：\n'
    '• 构建30道覆盖三大任务族的可视化评测样本（跨框架迁移/交互澄清/Excel原生操作）\n'
    '• 设计量化rubric评分标准和16分制VLM+表格相似度混合评分方案\n'
    '• 执行AI初标+人工复核的标注质检，沉淀错误归因规范\n'
    '• 产出论文一篇发表于arXiv'
)

doc.add_page_break()

# ==================== 第八章 ====================
add_heading_styled('第八章：面试策略与注意事项', level=2)

strategies = [
    ('自信展示量化数据', '每个数字（QPS提升40%、P99降低60%、MTTR 20→3分钟）都要能用一两句话解释测算方式。'),
    ('诚实面对不足', '说到项目的短板（如"自动故障切换没实现"）时，紧接着说出改进思路（"可以引入Orchestrator"），展现思考力而非死记硬背。'),
    ('引导到擅长领域', '被问到不熟悉的问题，可以说："这块我了解有限，但是关于XX（你擅长的方向）我可以详细讲讲……"'),
    ('架构思维', '不要只说"我写了什么代码"，要说"我为什么这么设计"——比如不用单机用集群、不用同步用半同步、不用timeout用healthcheck。'),
    ('测试思维（测开加分）', '主动提及测试策略——"如果给我时间，我会增加Mock测试/混沌工程/CI对比流水线"。'),
    ('论文项目加分', 'DV-World有论文发表，面试时要主动提及，说明项目的学术价值和系统性。'),
    ('准备现场演示', '如果条件允许，展示Grafana面板、运行慢查询分析工具、展示benchmark运行结果。'),
]

add_table(
    ['策略', '说明'],
    strategies
)

doc.add_paragraph()
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('祝面试顺利！两个项目覆盖了"数据库深度 + AI评测广度"，技术纵深和宽度兼备。')
run.font.size = Pt(14)
run.font.bold = True
run.font.color.rgb = RGBColor(0, 102, 51)

# ==================== 保存 ====================
output_path = 'G:\\运维面试\\mysql-ops-platform\\测开面试_双项目准备手册.docx'
doc.save(output_path)
print(f'文档已保存到: {output_path}')
