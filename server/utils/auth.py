# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 认证工具模块
提供JWT认证相关的装饰器和辅助函数
"""

from functools import wraps
from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from utils.db import execute_query


def login_required(fn):
    """
    登录验证装饰器
    验证请求头中的JWT Token是否有效
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return fn(*args, **kwargs)
        except Exception as e:
            return jsonify({'code': 401, 'message': '未登录或Token已过期', 'data': None}), 401
    return wrapper


def admin_required(fn):
    """
    管理员权限验证装饰器
    先验证登录状态，再验证当前用户是否为管理员角色
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = int(get_jwt_identity())
            user = execute_query(
                "SELECT u.*, r.role_key FROM users u LEFT JOIN roles r ON u.role_id = r.id WHERE u.id = %s",
                (user_id,),
                fetchone=True
            )
            if not user or user.get('role_key') != 'admin':
                return jsonify({'code': 403, 'message': '权限不足，仅管理员可操作', 'data': None}), 403
            return fn(*args, **kwargs)
        except Exception as e:
            return jsonify({'code': 401, 'message': '未登录或Token已过期', 'data': None}), 401
    return wrapper


def get_current_user():
    """
    获取当前登录用户信息
    返回值: 用户信息字典，若未登录则返回None
    """
    try:
        user_id = int(get_jwt_identity())
        user = execute_query(
            "SELECT u.id, u.username, u.nickname, u.avatar, u.email, u.phone, "
            "u.role_id, u.status, u.created_at, u.updated_at, r.role_name, r.role_key "
            "FROM users u LEFT JOIN roles r ON u.role_id = r.id WHERE u.id = %s",
            (user_id,),
            fetchone=True
        )
        return user
    except Exception:
        return None


def log_operation(user_id, username, action, detail=''):
    """
    记录操作日志
    参数:
        user_id: 操作用户ID
        username: 操作用户名
        action: 操作类型
        detail: 操作详情
    """
    from utils.db import execute_update
    try:
        execute_update(
            "INSERT INTO operation_logs (user_id, username, action, detail) VALUES (%s, %s, %s, %s)",
            (user_id, username, action, detail)
        )
    except Exception:
        pass  # 日志记录失败不影响主流程
