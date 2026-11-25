# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 数据库工具模块
提供数据库连接获取、SQL执行、分页查询等通用方法
"""

import pymysql
from config import Config


def get_connection():
    """
    获取MySQL数据库连接
    返回值: pymysql连接对象，游标类型为DictCursor（返回字典格式结果）
    """
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset=Config.DB_CHARSET,
        cursorclass=pymysql.cursors.DictCursor
    )


def execute_query(sql, params=None, fetchone=False):
    """
    执行查询SQL（SELECT类）
    参数:
        sql: SQL语句
        params: SQL参数（元组或列表）
        fetchone: 是否只获取一条记录
    返回值: 查询结果（字典或字典列表）
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            if fetchone:
                return cursor.fetchone()
            return cursor.fetchall()
    finally:
        conn.close()


def execute_update(sql, params=None):
    """
    执行更新SQL（INSERT/UPDATE/DELETE类）
    参数:
        sql: SQL语句
        params: SQL参数
    返回值: 受影响的行数
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            rows = cursor.execute(sql, params)
            conn.commit()
            return rows
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def execute_insert(sql, params=None):
    """
    执行插入SQL并返回自增主键ID
    参数:
        sql: INSERT语句
        params: SQL参数
    返回值: 新插入记录的自增ID
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            conn.commit()
            return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def execute_many(sql, params_list):
    """
    批量执行SQL（用于批量插入）
    参数:
        sql: SQL语句
        params_list: 参数列表（列表中每个元素为一组参数）
    返回值: 受影响的总行数
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            rows = cursor.executemany(sql, params_list)
            conn.commit()
            return rows
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def paginate_query(sql, count_sql, params=None, page=1, page_size=10):
    """
    分页查询
    参数:
        sql: 查询SQL（不含LIMIT）
        count_sql: 计数SQL（SELECT COUNT(*)...）
        params: SQL参数
        page: 当前页码（从1开始）
        page_size: 每页数量
    返回值: dict，包含 list（数据列表）、total（总数）、page、page_size
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # 查询总数
            cursor.execute(count_sql, params)
            total_row = cursor.fetchone()
            total = total_row.get('total', 0) if total_row else 0

            # 计算偏移量并查询当前页数据
            offset = (page - 1) * page_size
            paged_sql = f"{sql} LIMIT {page_size} OFFSET {offset}"
            cursor.execute(paged_sql, params)
            rows = cursor.fetchall()

            return {
                'list': rows,
                'total': total,
                'page': page,
                'page_size': page_size
            }
    finally:
        conn.close()
