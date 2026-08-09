#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask主程序 - MySQL运维监控平台API
"""

from flask import Flask, jsonify, request
from datetime import datetime
import pymysql
from prometheus_client import Counter, Gauge, Histogram, generate_latest
import logging

app = Flask(__name__)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus指标
request_count = Counter('mysql_ops_requests_total', 'Total requests', ['method', 'endpoint'])
query_duration = Histogram('mysql_query_duration_seconds', 'Query duration')
mysql_qps = Gauge('mysql_qps', 'MySQL QPS')
mysql_connections = Gauge('mysql_connections', 'MySQL connections')

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'root123',
    'database': 'ops_monitor',
    'charset': 'utf8mb4'
}


def get_db_connection():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)


@app.before_request
def before_request():
    """请求前处理"""
    request_count.labels(method=request.method, endpoint=request.path).inc()


@app.route('/')
def index():
    """首页"""
    return jsonify({
        'service': 'MySQL运维监控平台',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
        conn.close()

        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/api/metrics/current', methods=['GET'])
def get_current_metrics():
    """获取当前数据库指标"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 获取连接数
        cursor.execute("SHOW STATUS LIKE 'Threads_connected'")
        threads_connected = cursor.fetchone()['Value']

        # 获取QPS
        cursor.execute("SHOW GLOBAL STATUS LIKE 'Questions'")
        questions = cursor.fetchone()['Value']

        # 获取慢查询数
        cursor.execute("SHOW GLOBAL STATUS LIKE 'Slow_queries'")
        slow_queries = cursor.fetchone()['Value']

        # 获取缓冲池命中率
        cursor.execute("SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_read_requests'")
        read_requests = int(cursor.fetchone()['Value'])

        cursor.execute("SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_reads'")
        reads = int(cursor.fetchone()['Value'])

        hit_ratio = 0
        if read_requests > 0:
            hit_ratio = round((1 - reads / read_requests) * 100, 2)

        cursor.close()
        conn.close()

        # 更新Prometheus指标
        mysql_connections.set(int(threads_connected))

        return jsonify({
            'connections': int(threads_connected),
            'questions': int(questions),
            'slow_queries': int(slow_queries),
            'buffer_pool_hit_ratio': hit_ratio,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"获取指标失败: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/slow-queries', methods=['GET'])
def get_slow_queries():
    """获取慢查询列表"""
    try:
        limit = request.args.get('limit', 10, type=int)

        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        sql = """
        SELECT id, sql_text, query_time, lock_time, rows_examined,
               created_at
        FROM slow_query_log
        ORDER BY query_time DESC
        LIMIT %s
        """
        cursor.execute(sql, (limit,))
        results = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({
            'count': len(results),
            'data': results
        })

    except Exception as e:
        logger.error(f"获取慢查询失败: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/backup-status', methods=['GET'])
def get_backup_status():
    """获取备份状态"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        sql = """
        SELECT backup_type, backup_file, file_size, status,
               duration, created_at
        FROM backup_log
        ORDER BY created_at DESC
        LIMIT 10
        """
        cursor.execute(sql)
        results = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({
            'count': len(results),
            'data': results
        })

    except Exception as e:
        logger.error(f"获取备份状态失败: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/database-size', methods=['GET'])
def get_database_size():
    """获取数据库大小统计"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        sql = """
        SELECT
            TABLE_SCHEMA AS 'database',
            ROUND(SUM(DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS 'size_mb'
        FROM information_schema.TABLES
        GROUP BY TABLE_SCHEMA
        ORDER BY SUM(DATA_LENGTH + INDEX_LENGTH) DESC
        """
        cursor.execute(sql)
        results = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({
            'count': len(results),
            'data': results
        })

    except Exception as e:
        logger.error(f"获取数据库大小失败: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/metrics')
def metrics():
    """Prometheus指标端点"""
    return generate_latest()


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
