# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 认证路由模块
提供用户注册、登录、登出、个人信息管理、头像上传等接口
"""

import os
import uuid
from datetime import datetime

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, verify_jwt_in_request
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from utils.db import execute_query, execute_update, execute_insert
from utils.auth import login_required, get_current_user, log_operation
from utils.common import success_response, error_response, serialize_row, serialize_list
from config import Config

# 创建认证蓝图
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    用户注册接口
    请求参数: username（用户名）, password（密码）
    处理逻辑: 校验用户名唯一性，密码加密后存储
    """
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    # 参数校验
    if not username or not password:
        return jsonify(error_response('用户名和密码不能为空'))

    if len(username) < 3 or len(username) > 50:
        return jsonify(error_response('用户名长度应在3-50个字符之间'))

    if len(password) < 6:
        return jsonify(error_response('密码长度不能少于6位'))

    # 检查用户名是否已存在
    existing = execute_query(
        "SELECT id FROM users WHERE username = %s", (username,), fetchone=True
    )
    if existing:
        return jsonify(error_response('用户名已存在'))

    # 使用werkzeug加密密码并插入用户记录
    password_hash = generate_password_hash(password)
    user_id = execute_insert(
        "INSERT INTO users (username, password_hash, nickname, role_id, status) VALUES (%s, %s, %s, 2, 1)",
        (username, password_hash, username)
    )

    return jsonify(success_response({'user_id': user_id}, '注册成功'))


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口
    请求参数: username（用户名）, password（密码）
    返回: JWT Token、用户信息、菜单权限列表
    """
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify(error_response('用户名和密码不能为空'))

    # 查询用户信息（关联角色表）
    user = execute_query(
        "SELECT u.*, r.role_name, r.role_key FROM users u "
        "LEFT JOIN roles r ON u.role_id = r.id "
        "WHERE u.username = %s",
        (username,), fetchone=True
    )

    if not user:
        return jsonify(error_response('用户名不存在'))

    if user['status'] == 0:
        return jsonify(error_response('账号已被禁用，请联系管理员'))

    # 验证密码
    if not check_password_hash(user['password_hash'], password):
        return jsonify(error_response('密码错误'))

    # 生成JWT Token（identity存用户ID，转字符串确保兼容性）
    access_token = create_access_token(identity=str(user['id']))

    # 查询该角色拥有的菜单权限
    menus = execute_query(
        "SELECT m.* FROM menus m "
        "INNER JOIN role_menus rm ON m.id = rm.menu_id "
        "WHERE rm.role_id = %s AND m.status = 1 "
        "ORDER BY m.sort_order",
        (user['role_id'],)
    )

    # 记录登录日志
    ip_address = request.remote_addr or ''
    execute_insert(
        "INSERT INTO login_logs (user_id, username, ip_address, action) VALUES (%s, %s, %s, 'login')",
        (user['id'], user['username'], ip_address)
    )

    # 构建返回的用户信息（排除密码hash）
    user_info = {
        'id': user['id'],
        'username': user['username'],
        'nickname': user['nickname'],
        'avatar': user['avatar'],
        'email': user['email'],
        'phone': user['phone'],
        'role_id': user['role_id'],
        'role_name': user['role_name'],
        'role_key': user['role_key'],
        'status': user['status']
    }

    return jsonify(success_response({
        'token': access_token,
        'user': user_info,
        'menus': serialize_list(menus)
    }, '登录成功'))


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """
    用户登出接口
    记录登出日志
    """
    user = get_current_user()
    if user:
        ip_address = request.remote_addr or ''
        execute_insert(
            "INSERT INTO login_logs (user_id, username, ip_address, action) VALUES (%s, %s, %s, 'logout')",
            (user['id'], user['username'], ip_address)
        )
    return jsonify(success_response(None, '登出成功'))


@auth_bp.route('/info', methods=['GET'])
@login_required
def get_info():
    """
    获取当前登录用户信息
    通过JWT Token解析用户ID，返回用户详细信息和菜单权限
    """
    user = get_current_user()
    if not user:
        return jsonify(error_response('用户不存在', 401))

    # 查询菜单权限
    menus = execute_query(
        "SELECT m.* FROM menus m "
        "INNER JOIN role_menus rm ON m.id = rm.menu_id "
        "WHERE rm.role_id = %s AND m.status = 1 "
        "ORDER BY m.sort_order",
        (user['role_id'],)
    )

    user_info = serialize_row(user)
    # 移除敏感字段
    user_info.pop('password_hash', None)

    return jsonify(success_response({
        'user': user_info,
        'menus': serialize_list(menus)
    }))


@auth_bp.route('/info', methods=['PUT'])
@login_required
def update_info():
    """
    更新当前用户个人信息
    可更新字段: nickname（昵称）, email（邮箱）, phone（手机号）
    """
    user = get_current_user()
    if not user:
        return jsonify(error_response('用户不存在', 401))

    data = request.get_json()
    nickname = data.get('nickname', user['nickname'])
    email = data.get('email', user['email'])
    phone = data.get('phone', user['phone'])

    execute_update(
        "UPDATE users SET nickname = %s, email = %s, phone = %s WHERE id = %s",
        (nickname, email, phone, user['id'])
    )

    log_operation(user['id'], user['username'], '修改个人信息', f'修改昵称/邮箱/手机号')

    return jsonify(success_response(None, '个人信息更新成功'))


@auth_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    """
    修改密码接口
    请求参数: old_password（原密码）, new_password（新密码）
    """
    user_identity = get_jwt_identity()
    data = request.get_json()
    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')

    if not old_password or not new_password:
        return jsonify(error_response('原密码和新密码不能为空'))

    if len(new_password) < 6:
        return jsonify(error_response('新密码长度不能少于6位'))

    # 查询当前用户密码hash
    user = execute_query(
        "SELECT id, username, password_hash FROM users WHERE id = %s",
        (user_identity,), fetchone=True
    )

    if not user:
        return jsonify(error_response('用户不存在'))

    # 验证原密码
    if not check_password_hash(user['password_hash'], old_password):
        return jsonify(error_response('原密码错误'))

    # 更新为新密码
    new_hash = generate_password_hash(new_password)
    execute_update(
        "UPDATE users SET password_hash = %s WHERE id = %s",
        (new_hash, user_identity)
    )

    log_operation(user['id'], user['username'], '修改密码', '用户修改了登录密码')

    return jsonify(success_response(None, '密码修改成功'))


@auth_bp.route('/avatar', methods=['POST'])
@login_required
def upload_avatar():
    """
    上传头像接口
    支持png/jpg/jpeg/gif格式
    文件保存到D盘uploads/avatars/目录
    """
    user = get_current_user()
    if not user:
        return jsonify(error_response('用户不存在', 401))

    if 'file' not in request.files:
        return jsonify(error_response('请选择要上传的头像文件'))

    file = request.files['file']
    if file.filename == '':
        return jsonify(error_response('请选择要上传的头像文件'))

    # 校验文件扩展名
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in Config.ALLOWED_IMAGE_EXTENSIONS:
        return jsonify(error_response('仅支持png/jpg/jpeg/gif格式的图片'))

    # 确保头像存储目录存在
    os.makedirs(Config.AVATAR_FOLDER, exist_ok=True)

    # 使用UUID生成唯一文件名，避免文件名冲突
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(Config.AVATAR_FOLDER, filename)
    file.save(filepath)

    # 数据库中存储相对路径
    avatar_url = f"/uploads/avatars/{filename}"
    execute_update(
        "UPDATE users SET avatar = %s WHERE id = %s",
        (avatar_url, user['id'])
    )

    log_operation(user['id'], user['username'], '上传头像', '用户更换了头像')

    return jsonify(success_response({'avatar': avatar_url}, '头像上传成功'))
