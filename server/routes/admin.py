# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 后台管理路由模块
提供用户管理、角色管理、菜单管理、登录日志、操作日志等管理员功能接口
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from werkzeug.security import generate_password_hash

from utils.db import execute_query, execute_update, execute_insert, paginate_query, get_connection
from utils.auth import admin_required, login_required, get_current_user, log_operation
from utils.common import success_response, error_response, serialize_row, serialize_list

# 创建管理蓝图
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


# ======================== 用户管理 ========================

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """
    获取用户列表（分页+搜索）
    查询参数: page, page_size, username（模糊搜索）, status
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    username = request.args.get('username', '').strip()
    status = request.args.get('status', '', type=str)

    # 动态构建查询条件
    where_clauses = []
    params = []

    if username:
        where_clauses.append("u.username LIKE %s")
        params.append(f"%{username}%")
    if status != '':
        where_clauses.append("u.status = %s")
        params.append(int(status))

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    sql = f"""
        SELECT u.id, u.username, u.nickname, u.avatar, u.email, u.phone,
               u.role_id, u.status, u.created_at, u.updated_at, r.role_name, r.role_key
        FROM users u LEFT JOIN roles r ON u.role_id = r.id
        WHERE {where_sql}
        ORDER BY u.id DESC
    """
    count_sql = f"SELECT COUNT(*) as total FROM users u WHERE {where_sql}"

    result = paginate_query(sql, count_sql, params, page, page_size)
    result['list'] = serialize_list(result['list'])

    return jsonify(success_response(result))


@admin_bp.route('/users', methods=['POST'])
@admin_required
def create_user():
    """
    新增用户
    请求参数: username, password, nickname, email, phone, role_id, status
    """
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    nickname = data.get('nickname', '').strip()
    email = data.get('email', '')
    phone = data.get('phone', '')
    role_id = data.get('role_id', 2)
    status = data.get('status', 1)

    if not username or not password:
        return jsonify(error_response('用户名和密码不能为空'))

    # 检查用户名是否已存在
    existing = execute_query("SELECT id FROM users WHERE username = %s", (username,), fetchone=True)
    if existing:
        return jsonify(error_response('用户名已存在'))

    # 加密密码并创建用户
    password_hash = generate_password_hash(password)
    user_id = execute_insert(
        "INSERT INTO users (username, password_hash, nickname, email, phone, role_id, status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (username, password_hash, nickname or username, email, phone, role_id, status)
    )

    # 记录操作日志
    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '用户管理', f'新增用户 {username}')

    return jsonify(success_response({'user_id': user_id}, '用户创建成功'))


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """
    编辑用户信息
    可更新字段: nickname, email, phone, role_id, status, password（可选）
    """
    data = request.get_json()

    # 检查用户是否存在
    user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetchone=True)
    if not user:
        return jsonify(error_response('用户不存在'))

    nickname = data.get('nickname', user['nickname'])
    email = data.get('email', user['email'])
    phone = data.get('phone', user['phone'])
    role_id = data.get('role_id', user['role_id'])
    status = data.get('status', user['status'])

    # 如果提供了新密码则更新密码
    password = data.get('password', '').strip()
    if password:
        password_hash = generate_password_hash(password)
        execute_update(
            "UPDATE users SET nickname=%s, email=%s, phone=%s, role_id=%s, status=%s, password_hash=%s WHERE id=%s",
            (nickname, email, phone, role_id, status, password_hash, user_id)
        )
    else:
        execute_update(
            "UPDATE users SET nickname=%s, email=%s, phone=%s, role_id=%s, status=%s WHERE id=%s",
            (nickname, email, phone, role_id, status, user_id)
        )

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '用户管理', f'编辑用户 {user["username"]}')

    return jsonify(success_response(None, '用户信息更新成功'))


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """
    删除用户
    管理员账号(id=1)不允许删除
    """
    if user_id == 1:
        return jsonify(error_response('不允许删除超级管理员'))

    user = execute_query("SELECT username FROM users WHERE id = %s", (user_id,), fetchone=True)
    if not user:
        return jsonify(error_response('用户不存在'))

    execute_update("DELETE FROM users WHERE id = %s", (user_id,))

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '用户管理', f'删除用户 {user["username"]}')

    return jsonify(success_response(None, '用户删除成功'))


# ======================== 角色管理 ========================

@admin_bp.route('/roles', methods=['GET'])
@admin_required
def get_roles():
    """获取角色列表（支持分页和关键词搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = request.args.get('keyword', '').strip()
    offset = (page - 1) * page_size

    where = "WHERE 1=1"
    params = []
    if keyword:
        where += " AND (role_name LIKE %s OR role_key LIKE %s)"
        params.extend([f'%{keyword}%', f'%{keyword}%'])

    total_row = execute_query(f"SELECT COUNT(*) as cnt FROM roles {where}", tuple(params), fetchone=True)
    total = total_row['cnt'] if total_row else 0

    roles = execute_query(
        f"SELECT * FROM roles {where} ORDER BY id LIMIT %s OFFSET %s",
        tuple(params + [page_size, offset])
    )
    return jsonify(success_response({'list': serialize_list(roles), 'total': total}))


@admin_bp.route('/roles', methods=['POST'])
@admin_required
def create_role():
    """
    新增角色
    请求参数: role_name, role_key, description
    """
    data = request.get_json()
    role_name = data.get('role_name', '').strip()
    role_key = data.get('role_key', '').strip()
    description = data.get('description', '')

    if not role_name or not role_key:
        return jsonify(error_response('角色名称和标识不能为空'))

    # 检查角色标识是否已存在
    existing = execute_query("SELECT id FROM roles WHERE role_key = %s", (role_key,), fetchone=True)
    if existing:
        return jsonify(error_response('角色标识已存在'))

    role_id = execute_insert(
        "INSERT INTO roles (role_name, role_key, description) VALUES (%s, %s, %s)",
        (role_name, role_key, description)
    )

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '角色管理', f'新增角色 {role_name}')

    return jsonify(success_response({'role_id': role_id}, '角色创建成功'))


@admin_bp.route('/roles/<int:role_id>', methods=['PUT'])
@admin_required
def update_role(role_id):
    """编辑角色信息"""
    data = request.get_json()
    role_name = data.get('role_name', '')
    role_key = data.get('role_key', '')
    description = data.get('description', '')
    status = data.get('status', 1)

    execute_update(
        "UPDATE roles SET role_name=%s, role_key=%s, description=%s, status=%s WHERE id=%s",
        (role_name, role_key, description, status, role_id)
    )

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '角色管理', f'编辑角色 {role_name}')

    return jsonify(success_response(None, '角色更新成功'))


@admin_bp.route('/roles/<int:role_id>', methods=['DELETE'])
@admin_required
def delete_role(role_id):
    """
    删除角色
    内置角色(id=1管理员, id=2普通用户)不允许删除
    """
    if role_id in (1, 2):
        return jsonify(error_response('不允许删除内置角色'))

    execute_update("DELETE FROM role_menus WHERE role_id = %s", (role_id,))
    execute_update("DELETE FROM roles WHERE id = %s", (role_id,))

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '角色管理', f'删除角色ID={role_id}')

    return jsonify(success_response(None, '角色删除成功'))


# ======================== 角色菜单管理 ========================

@admin_bp.route('/roles/<int:role_id>/menus', methods=['GET'])
@admin_required
def get_role_menus(role_id):
    """获取指定角色的菜单权限ID列表"""
    menus = execute_query(
        "SELECT menu_id FROM role_menus WHERE role_id = %s", (role_id,)
    )
    menu_ids = [m['menu_id'] for m in menus]
    return jsonify(success_response(menu_ids))


@admin_bp.route('/roles/<int:role_id>/menus', methods=['POST'])
@admin_required
def assign_role_menus(role_id):
    """
    为角色分配菜单权限
    请求参数: menu_ids（菜单ID列表）
    """
    data = request.get_json()
    menu_ids = data.get('menu_ids', [])

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # 先删除该角色原有的菜单关联
            cursor.execute("DELETE FROM role_menus WHERE role_id = %s", (role_id,))
            # 批量插入新的菜单关联
            for menu_id in menu_ids:
                cursor.execute(
                    "INSERT INTO role_menus (role_id, menu_id) VALUES (%s, %s)",
                    (role_id, menu_id)
                )
            conn.commit()
    except Exception as e:
        conn.rollback()
        return jsonify(error_response(f'菜单分配失败: {str(e)}'))
    finally:
        conn.close()

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '角色管理', f'为角色ID={role_id}分配菜单')

    return jsonify(success_response(None, '菜单分配成功'))


# ======================== 菜单管理 ========================

@admin_bp.route('/menus', methods=['GET'])
@admin_required
def get_menus():
    """
    获取菜单树形结构
    返回所有菜单并组织为树形嵌套格式
    """
    menus = execute_query("SELECT * FROM menus ORDER BY sort_order")
    menus = serialize_list(menus)

    # 构建树形结构（parent_id=0为顶级）
    menu_map = {m['id']: {**m, 'children': []} for m in menus}
    tree = []
    for m in menus:
        if m['parent_id'] == 0:
            tree.append(menu_map[m['id']])
        else:
            parent = menu_map.get(m['parent_id'])
            if parent:
                parent['children'].append(menu_map[m['id']])

    return jsonify(success_response(tree))


@admin_bp.route('/menus', methods=['POST'])
@admin_required
def create_menu():
    """
    新增菜单
    请求参数: parent_id, menu_name, path, component, icon, sort_order, visible
    """
    data = request.get_json()
    menu_id = execute_insert(
        "INSERT INTO menus (parent_id, menu_name, path, component, icon, sort_order, visible) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (
            data.get('parent_id', 0),
            data.get('menu_name', ''),
            data.get('path', ''),
            data.get('component', ''),
            data.get('icon', ''),
            data.get('sort_order', 0),
            data.get('visible', 1)
        )
    )

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '菜单管理', f'新增菜单 {data.get("menu_name")}')

    return jsonify(success_response({'menu_id': menu_id}, '菜单创建成功'))


@admin_bp.route('/menus/<int:menu_id>', methods=['PUT'])
@admin_required
def update_menu(menu_id):
    """编辑菜单"""
    data = request.get_json()
    execute_update(
        "UPDATE menus SET parent_id=%s, menu_name=%s, path=%s, component=%s, "
        "icon=%s, sort_order=%s, visible=%s, status=%s WHERE id=%s",
        (
            data.get('parent_id', 0),
            data.get('menu_name', ''),
            data.get('path', ''),
            data.get('component', ''),
            data.get('icon', ''),
            data.get('sort_order', 0),
            data.get('visible', 1),
            data.get('status', 1),
            menu_id
        )
    )

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '菜单管理', f'编辑菜单ID={menu_id}')

    return jsonify(success_response(None, '菜单更新成功'))


@admin_bp.route('/menus/<int:menu_id>', methods=['DELETE'])
@admin_required
def delete_menu(menu_id):
    """
    删除菜单
    同时删除该菜单的子菜单和角色菜单关联
    """
    # 删除子菜单的角色关联
    children = execute_query("SELECT id FROM menus WHERE parent_id = %s", (menu_id,))
    child_ids = [c['id'] for c in children]

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # 删除子菜单的角色关联
            for cid in child_ids:
                cursor.execute("DELETE FROM role_menus WHERE menu_id = %s", (cid,))
            # 删除子菜单
            cursor.execute("DELETE FROM menus WHERE parent_id = %s", (menu_id,))
            # 删除本菜单的角色关联
            cursor.execute("DELETE FROM role_menus WHERE menu_id = %s", (menu_id,))
            # 删除本菜单
            cursor.execute("DELETE FROM menus WHERE id = %s", (menu_id,))
            conn.commit()
    except Exception as e:
        conn.rollback()
        return jsonify(error_response(f'删除失败: {str(e)}'))
    finally:
        conn.close()

    current_user = get_current_user()
    if current_user:
        log_operation(current_user['id'], current_user['username'], '菜单管理', f'删除菜单ID={menu_id}')

    return jsonify(success_response(None, '菜单删除成功'))


# ======================== 登录日志 ========================

@admin_bp.route('/login-logs', methods=['GET'])
@admin_required
def get_login_logs():
    """
    获取登录日志列表（分页+搜索）
    查询参数: page, page_size, username（模糊搜索）, action（login/logout）
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    username = request.args.get('username', '').strip()
    action = request.args.get('action', '').strip()

    where_clauses = []
    params = []

    if username:
        where_clauses.append("username LIKE %s")
        params.append(f"%{username}%")
    if action:
        where_clauses.append("action = %s")
        params.append(action)

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    sql = f"SELECT * FROM login_logs WHERE {where_sql} ORDER BY id DESC"
    count_sql = f"SELECT COUNT(*) as total FROM login_logs WHERE {where_sql}"

    result = paginate_query(sql, count_sql, params, page, page_size)
    result['list'] = serialize_list(result['list'])

    return jsonify(success_response(result))


# ======================== 操作日志 ========================

@admin_bp.route('/operation-logs', methods=['GET'])
@admin_required
def get_operation_logs():
    """
    获取操作日志列表（分页+搜索）
    查询参数: page, page_size, username, action（操作类型）
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    username = request.args.get('username', '').strip()
    action = request.args.get('action', '').strip()

    where_clauses = []
    params = []

    if username:
        where_clauses.append("username LIKE %s")
        params.append(f"%{username}%")
    if action:
        where_clauses.append("action LIKE %s")
        params.append(f"%{action}%")

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    sql = f"SELECT * FROM operation_logs WHERE {where_sql} ORDER BY id DESC"
    count_sql = f"SELECT COUNT(*) as total FROM operation_logs WHERE {where_sql}"

    result = paginate_query(sql, count_sql, params, page, page_size)
    result['list'] = serialize_list(result['list'])

    return jsonify(success_response(result))
