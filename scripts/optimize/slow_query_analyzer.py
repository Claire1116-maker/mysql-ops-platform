#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL慢查询分析工具
功能：解析慢查询日志、生成优化建议、推荐索引
"""

import re
import pymysql
from datetime import datetime, timedelta
from collections import defaultdict
import argparse


class SlowQueryAnalyzer:
    def __init__(self, host, port, user, password, database):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.conn = None

    def connect(self):
        """连接MySQL数据库"""
        self.conn = pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            charset='utf8mb4'
        )

    def parse_slow_log(self, log_file, limit=10):
        """解析慢查询日志文件"""
        print(f"[{datetime.now()}] 开始解析慢查询日志: {log_file}")

        slow_queries = []
        current_query = {}

        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                # 解析查询时间
                if line.startswith('# Time:'):
                    if current_query:
                        slow_queries.append(current_query)
                    current_query = {'timestamp': line.split(':', 1)[1].strip()}

                # 解析执行时间
                elif line.startswith('# Query_time:'):
                    parts = line.split()
                    current_query['query_time'] = float(parts[2])
                    current_query['lock_time'] = float(parts[4])
                    current_query['rows_sent'] = int(parts[6])
                    current_query['rows_examined'] = int(parts[8])

                # 解析SQL语句
                elif not line.startswith('#') and line.strip():
                    current_query['sql'] = current_query.get('sql', '') + line.strip() + ' '

        # 添加最后一条查询
        if current_query:
            slow_queries.append(current_query)

        # 按查询时间排序，取TOP N
        slow_queries.sort(key=lambda x: x.get('query_time', 0), reverse=True)

        print(f"共解析到 {len(slow_queries)} 条慢查询")
        return slow_queries[:limit]

    def analyze_explain(self, sql):
        """执行EXPLAIN分析SQL执行计划"""
        try:
            with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(f"EXPLAIN {sql}")
                result = cursor.fetchall()
                return result
        except Exception as e:
            print(f"EXPLAIN分析失败: {e}")
            return None

    def generate_index_suggestions(self, explain_result, sql):
        """根据EXPLAIN结果生成索引建议"""
        suggestions = []

        if not explain_result:
            return suggestions

        for row in explain_result:
            table = row.get('table')
            type_val = row.get('type')
            possible_keys = row.get('possible_keys')
            key = row.get('key')
            rows = row.get('rows', 0)
            extra = row.get('Extra', '')

            # 全表扫描
            if type_val == 'ALL':
                # 从WHERE子句提取可能的索引列
                where_match = re.search(r'WHERE\s+(.+?)(GROUP|ORDER|LIMIT|$)', sql, re.IGNORECASE)
                if where_match:
                    where_clause = where_match.group(1)
                    columns = re.findall(r'(\w+)\s*[=<>]', where_clause)
                    if columns:
                        suggestions.append({
                            'table': table,
                            'issue': '全表扫描',
                            'suggestion': f"建议在表 {table} 的列 {', '.join(set(columns))} 上创建索引",
                            'sql': f"CREATE INDEX idx_{table}_{'_'.join(set(columns))} ON {table}({', '.join(set(columns))});"
                        })

            # 未使用索引
            if 'Using filesort' in extra:
                order_match = re.search(r'ORDER\s+BY\s+(\w+)', sql, re.IGNORECASE)
                if order_match:
                    order_col = order_match.group(1)
                    suggestions.append({
                        'table': table,
                        'issue': '文件排序',
                        'suggestion': f"建议在表 {table} 的排序列 {order_col} 上创建索引",
                        'sql': f"CREATE INDEX idx_{table}_{order_col} ON {table}({order_col});"
                    })

            # 扫描行数过多
            if rows > 10000:
                suggestions.append({
                    'table': table,
                    'issue': f'扫描行数过多({rows}行)',
                    'suggestion': f"优化查询条件或添加索引以减少扫描行数"
                })

        return suggestions

    def generate_report(self, slow_queries, output_file=None):
        """生成慢查询分析报告"""
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("MySQL慢查询分析报告")
        report_lines.append(f"生成时间: {datetime.now()}")
        report_lines.append("=" * 80)
        report_lines.append("")

        for idx, query in enumerate(slow_queries, 1):
            report_lines.append(f"\n[慢查询 #{idx}]")
            report_lines.append(f"执行时间: {query.get('query_time', 0):.2f}秒")
            report_lines.append(f"锁等待时间: {query.get('lock_time', 0):.2f}秒")
            report_lines.append(f"扫描行数: {query.get('rows_examined', 0)}")
            report_lines.append(f"返回行数: {query.get('rows_sent', 0)}")
            report_lines.append(f"\nSQL语句:")
            report_lines.append(query.get('sql', '').strip())

            # EXPLAIN分析
            explain_result = self.analyze_explain(query.get('sql', ''))
            if explain_result:
                report_lines.append(f"\nEXPLAIN分析:")
                for row in explain_result:
                    report_lines.append(f"  表: {row.get('table')}, 类型: {row.get('type')}, "
                                      f"扫描行数: {row.get('rows')}, Extra: {row.get('Extra', '')}")

                # 生成优化建议
                suggestions = self.generate_index_suggestions(explain_result, query.get('sql', ''))
                if suggestions:
                    report_lines.append(f"\n优化建议:")
                    for sug in suggestions:
                        report_lines.append(f"  - {sug.get('issue')}: {sug.get('suggestion')}")
                        if 'sql' in sug:
                            report_lines.append(f"    {sug.get('sql')}")

            report_lines.append("-" * 80)

        report_content = "\n".join(report_lines)

        # 输出到文件
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            print(f"\n报告已保存至: {output_file}")

        # 打印到控制台
        print(report_content)

        return report_content

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()


def main():
    parser = argparse.ArgumentParser(description='MySQL慢查询分析工具')
    parser.add_argument('--host', default='localhost', help='MySQL主机地址')
    parser.add_argument('--port', type=int, default=3306, help='MySQL端口')
    parser.add_argument('--user', default='root', help='MySQL用户名')
    parser.add_argument('--password', default='root123', help='MySQL密码')
    parser.add_argument('--database', default='ops_monitor', help='数据库名')
    parser.add_argument('--log-file', default='/var/lib/mysql/mysql-slow.log', help='慢查询日志文件路径')
    parser.add_argument('--limit', type=int, default=10, help='分析TOP N条慢查询')
    parser.add_argument('--output', help='输出报告文件路径')

    args = parser.parse_args()

    # 创建分析器
    analyzer = SlowQueryAnalyzer(
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password,
        database=args.database
    )

    try:
        # 连接数据库
        analyzer.connect()

        # 解析慢查询日志
        slow_queries = analyzer.parse_slow_log(args.log_file, args.limit)

        # 生成报告
        if slow_queries:
            output_file = args.output or f'slow_query_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
            analyzer.generate_report(slow_queries, output_file)
        else:
            print("未发现慢查询记录")

    finally:
        analyzer.close()


if __name__ == '__main__':
    main()
