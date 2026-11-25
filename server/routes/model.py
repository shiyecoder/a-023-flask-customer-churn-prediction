# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 模型管理路由模块
提供模型训练（随机森林/XGBoost/LightGBM/GradientBoosting/DNN）、
模型评估、模型对比、单客户预测等接口
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime

from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, roc_curve, confusion_matrix, classification_report
)
from sklearn.preprocessing import label_binarize

from utils.db import execute_query, execute_insert, execute_update
from utils.auth import login_required, get_current_user, log_operation
from utils.common import success_response, error_response, serialize_list
from config import Config

# 创建模型管理蓝图
model_bp = Blueprint('model', __name__, url_prefix='/api/model')

# 创建预测蓝图（单独的url前缀）
predict_bp = Blueprint('predict', __name__, url_prefix='/api/predict')

# 风险等级标签映射（用于模型训练中的数值编码）
RISK_LABEL_MAP = {'低风险': 0, '中风险': 1, '高风险': 2}
RISK_LABEL_REVERSE = {0: '低风险', 1: '中风险', 2: '高风险'}

# 需要进行LabelEncoder编码的分类特征列
CATEGORICAL_FEATURES = [
    'car_category', 'power_type', 'purchase_channel',
    'config_level', 'car_age', 'has_value_added_service',
    'points_usage_status', 'complaint_type', 'joined_marketing'
]

# 数值特征列
NUMERIC_FEATURES = [
    'data_year', 'maintenance_count', 'repair_count',
    'avg_annual_spend', 'days_since_last_spend', 'visit_frequency',
    'points_balance', 'complaint_count', 'satisfaction_score',
    'monthly_service_contacts'
]

# 所有用于训练的特征列（分类 + 数值）
ALL_FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES


def prepare_training_data():
    """
    准备训练数据
    从数据库加载客户数据，进行特征编码和标准化
    返回: (X, y, label_encoders, scaler, feature_names)
    """
    # 查询所有已标注风险等级的客户数据
    rows = execute_query(
        "SELECT car_category, power_type, purchase_channel, config_level, car_age, "
        "has_value_added_service, points_usage_status, complaint_type, joined_marketing, "
        "data_year, maintenance_count, repair_count, avg_annual_spend, "
        "days_since_last_spend, visit_frequency, points_balance, complaint_count, "
        "satisfaction_score, monthly_service_contacts, churn_risk_level "
        "FROM customers WHERE churn_risk_level != '' AND churn_risk_level IS NOT NULL"
    )

    if not rows:
        raise ValueError('无可用的训练数据，请先上传数据并进行预处理')

    df = pd.DataFrame(rows)

    # 目标变量编码
    df['label'] = df['churn_risk_level'].map(RISK_LABEL_MAP)

    # 分类特征进行LabelEncoder编码
    label_encoders = {}
    for col in CATEGORICAL_FEATURES:
        le = LabelEncoder()
        df[col] = df[col].fillna('未知').astype(str)
        df[col] = le.fit_transform(df[col])
        label_encoders[col] = le

    # 数值特征填充缺失值
    for col in NUMERIC_FEATURES:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    X = df[ALL_FEATURES].values
    y = df['label'].values

    # 标准化
    scaler = StandardScaler()
    X = scaler.fit_transform(X)

    return X, y, label_encoders, scaler, ALL_FEATURES


@model_bp.route('/train', methods=['POST'])
@login_required
def train_model():
    """
    模型训练接口
    请求参数:
        model_type: 模型类型（RandomForest/XGBoost/LightGBM/GradientBoosting/DNN）
        test_size: 测试集比例（默认0.2）
        use_smote: 是否使用SMOTE过采样（默认False）
    返回: 训练指标（准确率、精确率、召回率、F1、AUC）
    """
    user = get_current_user()
    data = request.get_json()
    model_type = data.get('model_type', 'RandomForest')
    test_size = data.get('test_size', 0.2)
    use_smote = data.get('use_smote', False)

    try:
        # 准备数据
        X, y, label_encoders, scaler, feature_names = prepare_training_data()

        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        # SMOTE过采样处理不均衡数据
        if use_smote:
            try:
                from imblearn.over_sampling import SMOTE
                smote = SMOTE(random_state=42)
                X_train, y_train = smote.fit_resample(X_train, y_train)
            except ImportError:
                pass  # 未安装imblearn则跳过

        # 根据模型类型创建对应的分类器
        if model_type == 'RandomForest':
            clf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        elif model_type == 'XGBoost':
            from xgboost import XGBClassifier
            clf = XGBClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                random_state=42, use_label_encoder=False, eval_metric='mlogloss'
            )
        elif model_type == 'LightGBM':
            from lightgbm import LGBMClassifier
            clf = LGBMClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                random_state=42, verbose=-1
            )
        elif model_type == 'GradientBoosting':
            clf = GradientBoostingClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42
            )
        elif model_type == 'DNN':
            clf = MLPClassifier(
                hidden_layer_sizes=(128, 64, 32),
                activation='relu',
                max_iter=300,
                random_state=42,
                early_stopping=True,
                validation_fraction=0.1
            )
        else:
            return jsonify(error_response(f'不支持的模型类型: {model_type}'))

        # 训练模型
        clf.fit(X_train, y_train)

        # 在测试集上预测
        y_pred = clf.predict(X_test)
        y_proba = clf.predict_proba(X_test) if hasattr(clf, 'predict_proba') else None

        # 计算评估指标
        accuracy = round(float(accuracy_score(y_test, y_pred)), 4)
        precision = round(float(precision_score(y_test, y_pred, average='weighted')), 4)
        recall_val = round(float(recall_score(y_test, y_pred, average='weighted')), 4)
        f1 = round(float(f1_score(y_test, y_pred, average='weighted')), 4)

        # 计算AUC（多分类使用OVR方式）
        auc = 0.0
        if y_proba is not None:
            try:
                auc = round(float(roc_auc_score(y_test, y_proba, multi_class='ovr', average='weighted')), 4)
            except Exception:
                auc = 0.0

        # 混淆矩阵
        cm = confusion_matrix(y_test, y_pred).tolist()

        # 分类报告
        report = classification_report(y_test, y_pred, target_names=['低风险', '中风险', '高风险'], output_dict=True)

        # 特征重要性（DNN/MLP没有feature_importances_属性）
        feature_importance = []
        if hasattr(clf, 'feature_importances_'):
            importances = clf.feature_importances_
            for i, name in enumerate(feature_names):
                feature_importance.append({
                    'name': name,
                    'value': round(float(importances[i]), 4)
                })
            feature_importance.sort(key=lambda x: x['value'], reverse=True)

        # 计算每个类别的 ROC 曲线 (OVR)
        roc_curves = {}
        if y_proba is not None:
            try:
                classes = sorted(RISK_LABEL_MAP.values())
                y_test_bin = label_binarize(y_test, classes=classes)
                for i, cls_idx in enumerate(classes):
                    level_name = RISK_LABEL_REVERSE[cls_idx]
                    fpr, tpr, _ = roc_curve(y_test_bin[:, i], y_proba[:, i])
                    step = max(1, len(fpr) // 50)
                    roc_curves[level_name] = {
                        'fpr': [round(float(v), 4) for v in fpr[::step]],
                        'tpr': [round(float(v), 4) for v in tpr[::step]]
                    }
            except Exception:
                pass

        # 保存模型文件
        os.makedirs(Config.MODEL_FOLDER, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        model_filename = f"{model_type}_{timestamp}.pkl"
        model_path = os.path.join(Config.MODEL_FOLDER, model_filename)

        # 将模型、编码器、标准化器打包保存
        model_data = {
            'model': clf,
            'label_encoders': label_encoders,
            'scaler': scaler,
            'feature_names': feature_names,
            'confusion_matrix': cm,
            'classification_report': report,
            'feature_importance': feature_importance,
            'roc_curves': roc_curves,
        }
        joblib.dump(model_data, model_path)

        # 获取数据集ID
        dataset = execute_query("SELECT id FROM datasets ORDER BY id DESC LIMIT 1", fetchone=True)
        dataset_id = dataset['id'] if dataset else None

        # 保存训练记录到数据库
        train_params = json.dumps({
            'model_type': model_type,
            'test_size': test_size,
            'use_smote': use_smote
        }, ensure_ascii=False)

        model_id = execute_insert(
            "INSERT INTO models (model_name, model_file_path, accuracy, precision_score, "
            "recall_score, f1_score, auc_score, is_active, dataset_id, train_params) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (model_type, model_path, accuracy, precision, recall_val, f1, auc, 0, dataset_id, train_params)
        )

        # 如果是第一个模型，自动设为激活状态
        model_count = execute_query("SELECT COUNT(*) as cnt FROM models", fetchone=True)
        if model_count and model_count['cnt'] == 1:
            execute_update("UPDATE models SET is_active = 1 WHERE id = %s", (model_id,))

        if user:
            log_operation(user['id'], user['username'], '模型训练',
                          f'训练{model_type}模型，准确率:{accuracy}，F1:{f1}')

        return jsonify(success_response({
            'model_id': model_id,
            'model_name': model_type,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall_val,
            'f1_score': f1,
            'auc_score': auc,
            'confusion_matrix': cm,
            'classification_report': report,
            'feature_importance': feature_importance[:15]  # 返回前15个重要特征
        }, '模型训练完成'))

    except Exception as e:
        return jsonify(error_response(f'模型训练失败: {str(e)}'))


@model_bp.route('/list', methods=['GET'])
@login_required
def get_model_list():
    """获取已训练模型列表（支持分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    offset = (page - 1) * page_size

    total_row = execute_query("SELECT COUNT(*) as cnt FROM models", fetchone=True)
    total = total_row['cnt'] if total_row else 0

    models = execute_query(
        "SELECT id, model_name, accuracy, precision_score, recall_score, f1_score, "
        "auc_score, is_active, dataset_id, train_params, created_at "
        "FROM models ORDER BY id DESC LIMIT %s OFFSET %s",
        (page_size, offset)
    )
    return jsonify(success_response({
        'list': serialize_list(models),
        'total': total
    }))


@model_bp.route('/evaluate/<int:model_id>', methods=['GET'])
@login_required
def evaluate_model(model_id):
    """
    获取模型评估数据
    返回: 混淆矩阵、分类报告、特征重要性、基本指标
    """
    # 查询模型记录
    model_info = execute_query(
        "SELECT * FROM models WHERE id = %s", (model_id,), fetchone=True
    )
    if not model_info:
        return jsonify(error_response('模型不存在'))

    try:
        # 加载模型文件
        model_data = joblib.load(model_info['model_file_path'])
        cm = model_data.get('confusion_matrix', [])
        report = model_data.get('classification_report', {})
        feature_importance = model_data.get('feature_importance', [])
        roc_curves = model_data.get('roc_curves', {})

        return jsonify(success_response({
            'model_id': model_id,
            'model_name': model_info['model_name'],
            'accuracy': float(model_info['accuracy']),
            'precision': float(model_info['precision_score']),
            'recall': float(model_info['recall_score']),
            'f1_score': float(model_info['f1_score']),
            'auc_score': float(model_info['auc_score']),
            'confusion_matrix': cm,
            'classification_report': report,
            'feature_importance': feature_importance,
            'roc_curves': roc_curves,
            'train_params': json.loads(model_info['train_params']) if model_info['train_params'] else {},
            'created_at': model_info['created_at'].strftime('%Y-%m-%d %H:%M:%S') if model_info['created_at'] else ''
        }))

    except Exception as e:
        return jsonify(error_response(f'模型评估数据获取失败: {str(e)}'))


@model_bp.route('/compare', methods=['GET'])
@login_required
def compare_models():
    """
    模型对比接口
    返回所有已训练模型的指标数据，供前端对比图表使用
    """
    models = execute_query(
        "SELECT id, model_name, accuracy, precision_score, recall_score, "
        "f1_score, auc_score, is_active, train_params, created_at "
        "FROM models ORDER BY accuracy DESC"
    )

    if not models:
        return jsonify(success_response({'models': [], 'best_model': None}))

    model_list = []
    for m in models:
        model_list.append({
            'id': m['id'],
            'model_name': m['model_name'],
            'accuracy': float(m['accuracy']),
            'precision': float(m['precision_score']),
            'recall': float(m['recall_score']),
            'f1_score': float(m['f1_score']),
            'auc_score': float(m['auc_score']),
            'is_active': m['is_active'],
            'train_params': json.loads(m['train_params']) if m['train_params'] else {},
            'created_at': m['created_at'].strftime('%Y-%m-%d %H:%M:%S') if m['created_at'] else ''
        })

    # 最优模型（按F1得分排序取第一个）
    best_model = max(model_list, key=lambda x: x['f1_score']) if model_list else None

    return jsonify(success_response({
        'models': model_list,
        'best_model': best_model
    }))


@model_bp.route('/activate/<int:model_id>', methods=['PUT'])
@login_required
def activate_model(model_id):
    """
    激活指定模型（用于预测时使用的默认模型）
    先将所有模型设为非激活，再激活指定模型
    """
    model_info = execute_query("SELECT id, model_name FROM models WHERE id = %s", (model_id,), fetchone=True)
    if not model_info:
        return jsonify(error_response('模型不存在'))

    execute_update("UPDATE models SET is_active = 0")
    execute_update("UPDATE models SET is_active = 1 WHERE id = %s", (model_id,))

    user = get_current_user()
    if user:
        log_operation(user['id'], user['username'], '模型管理',
                      f'激活模型 {model_info["model_name"]}(ID={model_id})')

    return jsonify(success_response(None, '模型已激活'))


@predict_bp.route('/single', methods=['POST'])
@login_required
def predict_single():
    """
    单客户流失风险预测接口
    请求参数: 客户各特征字段值
    使用当前激活的模型进行预测
    返回: 预测的风险等级和各等级概率
    """
    user = get_current_user()
    data = request.get_json()

    try:
        # 获取当前激活的模型
        active_model = execute_query(
            "SELECT * FROM models WHERE is_active = 1", fetchone=True
        )
        if not active_model:
            return jsonify(error_response('暂无可用的预测模型，请先训练并激活模型'))

        # 加载模型
        model_data = joblib.load(active_model['model_file_path'])
        clf = model_data['model']
        label_encoders = model_data['label_encoders']
        scaler = model_data['scaler']
        feature_names = model_data['feature_names']

        # 构建输入特征向量
        input_features = []
        for feat in feature_names:
            value = data.get(feat, '')
            if feat in CATEGORICAL_FEATURES:
                le = label_encoders.get(feat)
                if le is not None:
                    str_val = str(value) if value else '未知'
                    if str_val in le.classes_:
                        value = le.transform([str_val])[0]
                    else:
                        value = 0  # 未知类别编码为0
            else:
                try:
                    value = float(value) if value != '' else 0
                except (ValueError, TypeError):
                    value = 0
            input_features.append(value)

        # 标准化并预测
        X_input = scaler.transform([input_features])
        prediction = clf.predict(X_input)[0]
        risk_level = RISK_LABEL_REVERSE.get(int(prediction), '未知')

        # 预测概率
        probabilities = {}
        if hasattr(clf, 'predict_proba'):
            proba = clf.predict_proba(X_input)[0]
            for i, level_name in RISK_LABEL_REVERSE.items():
                if i < len(proba):
                    probabilities[level_name] = round(float(proba[i]), 4)

        # 保存预测记录
        risk_probability = max(probabilities.values()) if probabilities else 0
        if user:
            execute_insert(
                "INSERT INTO predictions (user_id, model_id, input_data, risk_level, risk_probability) "
                "VALUES (%s, %s, %s, %s, %s)",
                (user['id'], active_model['id'], json.dumps(data, ensure_ascii=False), risk_level, risk_probability)
            )
            log_operation(user['id'], user['username'], '流失预测',
                          f'预测结果: {risk_level}，概率: {risk_probability}')

        return jsonify(success_response({
            'risk_level': risk_level,
            'probabilities': probabilities,
            'model_name': active_model['model_name']
        }, '预测完成'))

    except Exception as e:
        return jsonify(error_response(f'预测失败: {str(e)}'))
