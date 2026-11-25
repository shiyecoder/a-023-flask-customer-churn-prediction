# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - Flask主应用入口
功能:
1. 初始化Flask应用和所有扩展（JWT、CORS）
2. 注册所有路由蓝图
3. 启动时检查数据库，自动导入初始CSV数据
4. 配置静态文件访问（头像等上传文件）
5. 确保管理员密码使用werkzeug加密
"""

import os
import sys
import pandas as pd
from datetime import datetime

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from utils.common import format_datetime, calculate_churn_risk

# ======================== 创建Flask应用 ========================
app = Flask(__name__)

# 加载配置
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['JWT_SECRET_KEY'] = Config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = Config.JWT_ACCESS_TOKEN_EXPIRES
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH

# ======================== 初始化扩展 ========================

# JWT认证
jwt = JWTManager(app)

# CORS跨域（允许前端 http://localhost:5175 访问）
CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGIN}}, supports_credentials=True)


# ======================== JWT回调 ========================

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    """Token过期回调"""
    return jsonify({'code': 401, 'message': 'Token已过期，请重新登录', 'data': None}), 401


@jwt.invalid_token_loader
def invalid_token_callback(error):
    """无效Token回调"""
    return jsonify({'code': 401, 'message': '无效的Token', 'data': None}), 401


@jwt.unauthorized_loader
def missing_token_callback(error):
    """缺少Token回调"""
    return jsonify({'code': 401, 'message': '缺少认证Token', 'data': None}), 401


# ======================== 注册蓝图 ========================

from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.data import data_bp
from routes.analysis import analysis_bp
from routes.model import model_bp, predict_bp
from routes.risk import risk_bp
from routes.marketing import marketing_bp
from routes.screen import screen_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(data_bp)
app.register_blueprint(analysis_bp)
app.register_blueprint(model_bp)
app.register_blueprint(predict_bp)
app.register_blueprint(risk_bp)
app.register_blueprint(marketing_bp)
app.register_blueprint(screen_bp)


# ======================== 静态文件访问（上传文件）========================

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """
    提供上传文件的静态访问
    访问路径: /uploads/avatars/xxx.jpg 等
    """
    return send_from_directory(Config.UPLOAD_FOLDER, filename)


# ======================== 全局JSON日期序列化 ========================

class CustomJSONEncoder(app.json_provider_class):
    """自定义JSON编码器，处理datetime类型"""

    def default(self, obj):
        if hasattr(obj, 'strftime'):
            return format_datetime(obj)
        return super().default(obj)


app.json_provider_class = CustomJSONEncoder
# 对于较老版本Flask的兼容处理
try:
    app.json = CustomJSONEncoder(app)
except Exception:
    pass


# ======================== 全局错误处理 ========================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'code': 404, 'message': '接口不存在', 'data': None}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'code': 500, 'message': '服务器内部错误', 'data': None}), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'code': 413, 'message': '上传文件过大，最大支持50MB', 'data': None}), 413


# ======================== 启动时初始化逻辑 ========================

def ensure_admin_password():
    """
    确保管理员密码使用werkzeug正确加密
    如果admin用户的密码hash不是有效的werkzeug格式，则重新生成
    """
    from utils.db import execute_query, execute_update
    try:
        admin = execute_query(
            "SELECT id, password_hash FROM users WHERE username = 'admin'",
            fetchone=True
        )
        if admin:
            # 尝试验证当前hash是否有效
            try:
                is_valid = check_password_hash(admin['password_hash'], 'admin123')
            except Exception:
                is_valid = False

            if not is_valid:
                # 重新生成密码hash
                new_hash = generate_password_hash('admin123')
                execute_update(
                    "UPDATE users SET password_hash = %s WHERE id = %s",
                    (new_hash, admin['id'])
                )
                print('[初始化] 已更新管理员密码hash（werkzeug格式）')
            else:
                print('[初始化] 管理员密码hash已是有效格式')

        # 同时检查user1测试用户
        user1 = execute_query(
            "SELECT id, password_hash FROM users WHERE username = 'user1'",
            fetchone=True
        )
        if user1:
            try:
                is_valid = check_password_hash(user1['password_hash'], 'admin123')
            except Exception:
                is_valid = False

            if not is_valid:
                new_hash = generate_password_hash('admin123')
                execute_update(
                    "UPDATE users SET password_hash = %s WHERE id = %s",
                    (new_hash, user1['id'])
                )
                print('[初始化] 已更新测试用户user1密码hash')

    except Exception as e:
        print(f'[初始化] 检查管理员密码时出错: {e}')


def import_initial_data():
    """
    启动时检查customers表是否有数据
    如果为空，则从项目根目录的BlueRay..v3.csv文件导入初始数据
    同时计算每条记录的流失风险等级
    """
    from utils.db import execute_query, execute_insert, get_connection

    try:
        # 检查customers表是否已有数据
        count_row = execute_query("SELECT COUNT(*) as cnt FROM customers", fetchone=True)
        if count_row and count_row['cnt'] > 0:
            print(f'[初始化] customers表已有 {count_row["cnt"]} 条数据，跳过CSV导入')
            return

        # 检查CSV文件是否存在
        csv_path = Config.CSV_FILE_PATH
        if not os.path.exists(csv_path):
            print(f'[初始化] CSV文件不存在: {csv_path}，跳过导入')
            return

        print(f'[初始化] 开始从 {csv_path} 导入数据...')

        # 读取CSV文件
        df = pd.read_csv(csv_path, encoding='utf-8')
        row_count = len(df)
        col_count = len(df.columns)

        # CSV列名到数据库字段的映射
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

        df = df.rename(columns=column_map)

        # 先插入数据集记录
        dataset_id = execute_insert(
            "INSERT INTO datasets (filename, file_path, row_count, column_count, is_preprocessed, upload_user_id) "
            "VALUES (%s, %s, %s, %s, 1, 1)",
            ('BlueRay..v3.csv', csv_path, row_count, col_count)
        )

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

        # 批量插入SQL
        insert_sql = """
            INSERT INTO customers (dataset_id, data_year, car_model, car_category, power_type,
            purchase_channel, config_level, car_age, maintenance_count, repair_count,
            avg_annual_spend, days_since_last_spend, visit_frequency, has_value_added_service,
            points_balance, points_usage_status, complaint_count, complaint_type,
            satisfaction_score, joined_marketing, monthly_service_contacts, churn_risk_level)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        fields = [
            'dataset_id', 'data_year', 'car_model', 'car_category', 'power_type',
            'purchase_channel', 'config_level', 'car_age', 'maintenance_count', 'repair_count',
            'avg_annual_spend', 'days_since_last_spend', 'visit_frequency', 'has_value_added_service',
            'points_balance', 'points_usage_status', 'complaint_count', 'complaint_type',
            'satisfaction_score', 'joined_marketing', 'monthly_service_contacts', 'churn_risk_level'
        ]

        # 准备参数列表
        params_list = []
        for _, row in df.iterrows():
            params = tuple(
                None if pd.isna(row.get(f)) else row.get(f) for f in fields
            )
            params_list.append(params)

        # 分批插入（每批1000条）
        batch_size = 1000
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                for i in range(0, len(params_list), batch_size):
                    batch = params_list[i:i + batch_size]
                    cursor.executemany(insert_sql, batch)
                    print(f'[初始化] 已插入 {min(i + batch_size, len(params_list))}/{len(params_list)} 条数据')
                conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

        # 统计风险等级分布
        risk_stats = df['churn_risk_level'].value_counts().to_dict()
        print(f'[初始化] 数据导入完成! 共 {row_count} 条记录')
        print(f'[初始化] 风险分布: {risk_stats}')

    except Exception as e:
        print(f'[初始化] 数据导入出错: {e}')


# ======================== 启动入口 ========================

if __name__ == '__main__':
    # 确保上传目录存在
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(Config.AVATAR_FOLDER, exist_ok=True)
    os.makedirs(Config.MODEL_FOLDER, exist_ok=True)

    # 启动时初始化
    print('=' * 50)
    print('车企客户流失预测系统 后端服务启动中...')
    print('=' * 50)

    # 确保管理员密码可用
    ensure_admin_password()

    # 检查并导入初始数据
    import_initial_data()

    print(f'[启动] 服务地址: http://localhost:{Config.PORT}')
    print(f'[启动] CORS允许来源: {Config.CORS_ORIGIN}')
    print('=' * 50)

    # 启动Flask应用
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
