# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 数据管理路由模块
提供CSV数据上传、数据预处理（计算流失风险等级）、客户数据列表查询、数据集列表等接口
"""

import os
import pandas as pd
from datetime import datetime

from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity

from utils.db import execute_query, execute_update, execute_insert, execute_many, paginate_query, get_connection
from utils.auth import login_required, get_current_user, log_operation
from utils.common import success_response, error_response, serialize_list, calculate_churn_risk
from config import Config

# 创建数据管理蓝图
data_bp = Blueprint('data', __name__, url_prefix='/api/data')


@data_bp.route('/upload', methods=['POST'])
@login_required
def upload_csv():
    """
    上传CSV文件接口
    解析CSV数据并批量导入到customers表
    同时在datasets表中记录数据集信息
    """
    user = get_current_user()

    if 'file' not in request.files:
        return jsonify(error_response('请选择要上传的文件'))

    file = request.files['file']
    if file.filename == '':
        return jsonify(error_response('请选择要上传的文件'))

    # 校验文件类型
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in Config.ALLOWED_EXTENSIONS:
        return jsonify(error_response('仅支持csv/xlsx/xls格式的数据文件'))

    try:
        # 保存上传文件到本地
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        saved_filename = f"{timestamp}_{file.filename}"
        filepath = os.path.join(Config.UPLOAD_FOLDER, saved_filename)
        file.save(filepath)

        # 使用pandas读取CSV文件
        if ext == 'csv':
            df = pd.read_csv(filepath, encoding='utf-8')
        else:
            df = pd.read_excel(filepath)

        row_count = len(df)
        col_count = len(df.columns)

        # 在datasets表中插入数据集记录
        dataset_id = execute_insert(
            "INSERT INTO datasets (filename, file_path, row_count, column_count, upload_user_id) "
            "VALUES (%s, %s, %s, %s, %s)",
            (file.filename, filepath, row_count, col_count, user['id'] if user else None)
        )

        # CSV列名到数据库字段的映射关系
        column_map = {
            '数据年份': 'data_year',
            '车型名称': 'car_model',
            '车辆类别': 'car_category',
            '动力类型': 'power_type',
            '购车渠道': 'purchase_channel',
            '配置等级': 'config_level',
            '车龄': 'car_age',
            '年度保养次数': 'maintenance_count',
            '年度维修次数': 'repair_count',
            '年均消费金额(元)': 'avg_annual_spend',
            '距今最后消费(天)': 'days_since_last_spend',
            '到店频率(次/年)': 'visit_frequency',
            '购买增值服务': 'has_value_added_service',
            '积分余额': 'points_balance',
            '积分使用状态': 'points_usage_status',
            '投诉次数': 'complaint_count',
            '主要投诉类型': 'complaint_type',
            '满意度(1-10)': 'satisfaction_score',
            '参与营销活动': 'joined_marketing',
            '客服月均联系次数': 'monthly_service_contacts'
        }

        # 重命名列名
        df = df.rename(columns=column_map)

        # 为每条数据计算流失风险等级
        df['churn_risk_level'] = df.apply(
            lambda row: calculate_churn_risk({
                'satisfaction_score': row.get('satisfaction_score', 10),
                'days_since_last_spend': row.get('days_since_last_spend', 0),
                'visit_frequency': row.get('visit_frequency', 12),
                'complaint_count': row.get('complaint_count', 0),
                'joined_marketing': row.get('joined_marketing', '是'),
                'monthly_service_contacts': row.get('monthly_service_contacts', 5),
            }),
            axis=1
        )
        df['dataset_id'] = dataset_id

        # 批量插入客户数据
        insert_sql = """
            INSERT INTO customers (dataset_id, data_year, car_model, car_category, power_type,
            purchase_channel, config_level, car_age, maintenance_count, repair_count,
            avg_annual_spend, days_since_last_spend, visit_frequency, has_value_added_service,
            points_balance, points_usage_status, complaint_count, complaint_type,
            satisfaction_score, joined_marketing, monthly_service_contacts, churn_risk_level)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        # 准备批量插入的参数列表
        fields = [
            'dataset_id', 'data_year', 'car_model', 'car_category', 'power_type',
            'purchase_channel', 'config_level', 'car_age', 'maintenance_count', 'repair_count',
            'avg_annual_spend', 'days_since_last_spend', 'visit_frequency', 'has_value_added_service',
            'points_balance', 'points_usage_status', 'complaint_count', 'complaint_type',
            'satisfaction_score', 'joined_marketing', 'monthly_service_contacts', 'churn_risk_level'
        ]

        params_list = []
        for _, row in df.iterrows():
            params = tuple(
                None if pd.isna(row.get(f)) else row.get(f) for f in fields
            )
            params_list.append(params)

        # 分批插入（每批1000条，避免内存溢出）
        batch_size = 1000
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                for i in range(0, len(params_list), batch_size):
                    batch = params_list[i:i + batch_size]
                    cursor.executemany(insert_sql, batch)
                conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

        # 记录操作日志
        if user:
            log_operation(user['id'], user['username'], '上传数据',
                          f'上传数据集 {file.filename}，共{row_count}条记录')

        return jsonify(success_response({
            'dataset_id': dataset_id,
            'filename': file.filename,
            'row_count': row_count,
            'column_count': col_count
        }, '数据上传成功'))

    except Exception as e:
        return jsonify(error_response(f'数据上传失败: {str(e)}'))


@data_bp.route('/preprocess', methods=['POST'])
@login_required
def preprocess_data():
    """
    数据预处理接口
    重新计算所有客户的流失风险等级
    并更新datasets表的预处理状态
    """
    user = get_current_user()

    try:
        # 查询所有客户数据
        customers = execute_query(
            "SELECT id, satisfaction_score, days_since_last_spend, visit_frequency, "
            "complaint_count, joined_marketing, monthly_service_contacts FROM customers"
        )

        if not customers:
            return jsonify(error_response('暂无客户数据，请先上传数据'))

        # 逐条计算并更新风险等级
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                update_count = 0
                for c in customers:
                    risk_level = calculate_churn_risk(c)
                    cursor.execute(
                        "UPDATE customers SET churn_risk_level = %s WHERE id = %s",
                        (risk_level, c['id'])
                    )
                    update_count += 1
                # 更新所有数据集的预处理状态
                cursor.execute("UPDATE datasets SET is_preprocessed = 1")
                conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

        # 统计各风险等级数量
        stats = execute_query(
            "SELECT churn_risk_level, COUNT(*) as count FROM customers GROUP BY churn_risk_level"
        )

        if user:
            log_operation(user['id'], user['username'], '数据预处理',
                          f'对客户数据进行预处理，共处理{update_count}条记录')

        return jsonify(success_response({
            'total': update_count,
            'risk_stats': {s['churn_risk_level']: s['count'] for s in stats}
        }, '数据预处理完成'))

    except Exception as e:
        return jsonify(error_response(f'预处理失败: {str(e)}'))


@data_bp.route('/list', methods=['GET'])
@login_required
def get_customer_list():
    """
    客户数据列表（分页+多条件搜索）
    查询参数: page, page_size, car_category, power_type, churn_risk_level,
              purchase_channel, config_level, data_year, car_model
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    car_category = request.args.get('car_category', '').strip()
    power_type = request.args.get('power_type', '').strip()
    churn_risk_level = request.args.get('churn_risk_level', '').strip()
    purchase_channel = request.args.get('purchase_channel', '').strip()
    config_level = request.args.get('config_level', '').strip()
    data_year = request.args.get('data_year', '').strip()
    car_model = request.args.get('car_model', '').strip()

    # 动态构建查询条件
    where_clauses = []
    params = []

    if car_category:
        where_clauses.append("car_category = %s")
        params.append(car_category)
    if power_type:
        where_clauses.append("power_type = %s")
        params.append(power_type)
    if churn_risk_level:
        where_clauses.append("churn_risk_level = %s")
        params.append(churn_risk_level)
    if purchase_channel:
        where_clauses.append("purchase_channel = %s")
        params.append(purchase_channel)
    if config_level:
        where_clauses.append("config_level = %s")
        params.append(config_level)
    if data_year:
        where_clauses.append("data_year = %s")
        params.append(data_year)
    if car_model:
        where_clauses.append("car_model LIKE %s")
        params.append(f"%{car_model}%")

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    sql = f"SELECT * FROM customers WHERE {where_sql} ORDER BY id DESC"
    count_sql = f"SELECT COUNT(*) as total FROM customers WHERE {where_sql}"

    result = paginate_query(sql, count_sql, params, page, page_size)
    result['list'] = serialize_list(result['list'])

    # 返回各搜索下拉框的可选值（用于前端筛选下拉框）
    filters = {
        'car_categories': [r['car_category'] for r in execute_query(
            "SELECT DISTINCT car_category FROM customers WHERE car_category IS NOT NULL ORDER BY car_category"
        )],
        'power_types': [r['power_type'] for r in execute_query(
            "SELECT DISTINCT power_type FROM customers WHERE power_type IS NOT NULL ORDER BY power_type"
        )],
        'risk_levels': [r['churn_risk_level'] for r in execute_query(
            "SELECT DISTINCT churn_risk_level FROM customers WHERE churn_risk_level != '' ORDER BY churn_risk_level"
        )],
        'purchase_channels': [r['purchase_channel'] for r in execute_query(
            "SELECT DISTINCT purchase_channel FROM customers WHERE purchase_channel IS NOT NULL ORDER BY purchase_channel"
        )],
        'config_levels': [r['config_level'] for r in execute_query(
            "SELECT DISTINCT config_level FROM customers WHERE config_level IS NOT NULL ORDER BY config_level"
        )],
        'data_years': [r['data_year'] for r in execute_query(
            "SELECT DISTINCT data_year FROM customers WHERE data_year IS NOT NULL ORDER BY data_year"
        )],
    }

    result['filters'] = filters

    return jsonify(success_response(result))


@data_bp.route('/datasets', methods=['GET'])
@login_required
def get_datasets():
    """
    获取数据集列表
    返回所有已上传的数据集记录
    """
    datasets = execute_query(
        "SELECT d.*, u.username as upload_user FROM datasets d "
        "LEFT JOIN users u ON d.upload_user_id = u.id "
        "ORDER BY d.id DESC"
    )
    return jsonify(success_response(serialize_list(datasets)))
