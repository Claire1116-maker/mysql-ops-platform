#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL容量规划工具
功能：统计数据库磁盘使用、预测增长趋势
"""

import pymysql
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import argparse


class CapacityPlanner:
    def __init__(self, host, port, user, password):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.conn = None

    def connect(self):
        """连接MySQL数据库"""
        self.conn = pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            charset='utf8mb4'
        )

    def get_database_size(self):
        """获取所有数据库大小"""
        sql = """
        SELECT
            TABLE_SCHEMA AS 'Database',
            ROUND(SUM(DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS 'Size(MB)'
        FROM information_schema.TABLES
        GROUP BY TABLE_SCHEMA
        ORDER BY SUM(DATA_LENGTH + INDEX_LENGTH) DESC;
        """
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

    def get_table_size(self, database):
        """获取指定数据库的表大小"""
        sql = f"""
        SELECT
            TABLE_NAME AS 'Table',
            ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS 'Size(MB)',
            ROUND(DATA_LENGTH / 1024 / 1024, 2) AS 'Data(MB)',
            ROUND(INDEX_LENGTH / 1024 / 1024, 2) AS 'Index(MB)',
            TABLE_ROWS AS 'Rows'
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = '{database}'
        ORDER BY (DATA_LENGTH + INDEX_LENGTH) DESC;
        """
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

    def predict_growth(self, database, days=30):
        """预测数据库增长趋势（基于历史数据）"""
        # 这里简化处理，实际应该从历史监控数据中获取
        # 假设每日增长率为2%
        current_size = self.get_database_size()
        target_db = next((db for db in current_size if db['Database'] == database), None)

        if not target_db:
            return None

        current_mb = target_db['Size(MB)']
        daily_growth_rate = 0.02  # 2%

        predictions = []
        for day in range(days + 1):
            predicted_size = current_mb * ((1 + daily_growth_rate) ** day)
            date = datetime.now() + timedelta(days=day)
            predictions.append({
                'date': date.strftime('%Y-%m-%d'),
                'size_mb': round(predicted_size, 2)
            })

        return predictions

    def generate_report(self, output_file=None):
        """生成容量规划报告"""
        print("=" * 80)
        print("MySQL容量规划报告")
        print(f"生成时间: {datetime.now()}")
        print("=" * 80)

        # 1. 数据库总览
        print("\n[1] 数据库磁盘使用情况")
        db_sizes = self.get_database_size()
        total_size = sum(db['Size(MB)'] for db in db_sizes)

        print(f"{'数据库':<30} {'大小(MB)':<15}")
        print("-" * 45)
        for db in db_sizes:
            print(f"{db['Database']:<30} {db['Size(MB)']:<15}")
        print("-" * 45)
        print(f"{'总计':<30} {total_size:<15.2f}")

        # 2. 业务数据库详细分析
        print("\n[2] ops_monitor数据库表统计")
        table_sizes = self.get_table_size('ops_monitor')
        if table_sizes:
            print(f"{'表名':<30} {'大小(MB)':<12} {'数据(MB)':<12} {'索引(MB)':<12} {'行数':<12}")
            print("-" * 78)
            for table in table_sizes:
                print(f"{table['Table']:<30} {table['Size(MB)']:<12} {table['Data(MB)']:<12} "
                      f"{table['Index(MB)']:<12} {table['Rows']:<12}")

        # 3. 容量增长预测
        print("\n[3] 容量增长预测（未来30天）")
        predictions = self.predict_growth('ops_monitor', days=30)
        if predictions:
            print(f"当前大小: {predictions[0]['size_mb']} MB")
            print(f"7天后预计: {predictions[7]['size_mb']} MB")
            print(f"30天后预计: {predictions[30]['size_mb']} MB")

            growth_30d = predictions[30]['size_mb'] - predictions[0]['size_mb']
            print(f"预计增长: {growth_30d:.2f} MB")

        # 4. 建议
        print("\n[4] 容量规划建议")
        if total_size > 80000:  # 80GB
            print("  ⚠ 数据库总大小超过80GB，建议考虑数据归档或分库分表")
        elif total_size > 50000:  # 50GB
            print("  ⚠ 数据库总大小接近50GB，建议制定数据治理策略")
        else:
            print("  ✓ 数据库容量正常")

        # 检查大表
        if table_sizes:
            large_tables = [t for t in table_sizes if t['Size(MB)'] > 1000]
            if large_tables:
                print(f"  ⚠ 发现{len(large_tables)}张超过1GB的大表，建议：")
                for table in large_tables:
                    print(f"    - {table['Table']}: 考虑分区或归档历史数据")

        print("\n" + "=" * 80)

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()


def main():
    parser = argparse.ArgumentParser(description='MySQL容量规划工具')
    parser.add_argument('--host', default='localhost', help='MySQL主机地址')
    parser.add_argument('--port', type=int, default=3306, help='MySQL端口')
    parser.add_argument('--user', default='root', help='MySQL用户名')
    parser.add_argument('--password', default='root123', help='MySQL密码')
    parser.add_argument('--output', help='输出报告文件路径')

    args = parser.parse_args()

    planner = CapacityPlanner(
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password
    )

    try:
        planner.connect()
        planner.generate_report(args.output)
    finally:
        planner.close()


if __name__ == '__main__':
    main()
