# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 配置文件
包含Flask应用的所有配置项：数据库、JWT、上传路径、CORS等
"""

import os
from datetime import timedelta


class Config:
    """Flask应用配置类"""

    # ======================== 基础配置 ========================
    SECRET_KEY = os.environ.get('SECRET_KEY', 'car-churn-prediction-secret-key-2026')
    DEBUG = True

    # ======================== 数据库配置 ========================
    DB_HOST = 'localhost'
    DB_PORT = 3306
    DB_USER = 'root'
    DB_PASSWORD = '123456'
    DB_NAME = 'car_churn'
    DB_CHARSET = 'utf8mb4'

    # ======================== JWT配置 ========================
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-car-churn-secret-2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)  # Token有效期24小时
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'

    # ======================== 文件上传配置 ========================
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
    AVATAR_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads', 'avatars')
    MODEL_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads', 'models')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 最大上传50MB
    ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    # ======================== CORS配置 ========================
    CORS_ORIGIN = 'http://localhost:5175'

    # ======================== 服务配置 ========================
    HOST = '0.0.0.0'
    PORT = 8081

    # ======================== CSV数据文件路径 ========================
    CSV_FILE_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'BlueRay..v3.csv'
    )
