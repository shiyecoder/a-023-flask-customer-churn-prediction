# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 数据分析路由模块
提供仪表盘总览、客户分布分析、消费行为分析、满意度投诉分析、特征相关性分析等接口
所有接口返回的数据格式适配ECharts前端图表组件
"""

import numpy as np
from flask import Blueprint, request, jsonify

from utils.db import execute_query
from utils.auth import login_required
from utils.common import success_response, error_response

# 创建分析蓝图
analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analysis')


@analysis_bp.route('/dashboard', methods=['GET'])
@login_required
def get_dashboard():
    """
    仪表盘数据接口 - 为首页提供7组图表数据
    1. 客户总数 + 各风险等级数量
    2. 风险等级分布（饼图数据）
    3. 车辆类别分布（饼图数据）
    4. 动力类型分布（饼图数据）
    5. 客服月均联系次数分布（柱状图数据）
    6. 满意度评分分布（柱状图数据）
    7. 年份 × 风险等级趋势（折线图数据）
    """
    try:
        # 1. 客户总数和各风险等级计数
        total_row = execute_query("SELECT COUNT(*) as total FROM customers", fetchone=True)
        total = total_row['total'] if total_row else 0

        risk_counts = execute_query(
            "SELECT churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' GROUP BY churn_risk_level"
        )
        risk_map = {r['churn_risk_level']: r['count'] for r in risk_counts}

        # 平均满意度
        avg_sat = execute_query(
            "SELECT ROUND(AVG(satisfaction_score), 1) as avg_satisfaction FROM customers",
            fetchone=True
        )
        # 平均年均消费
        avg_spend = execute_query(
            "SELECT ROUND(AVG(avg_annual_spend), 0) as avg_spend FROM customers",
            fetchone=True
        )
        # 投诉率
        complaint_rate = execute_query(
            "SELECT ROUND(SUM(CASE WHEN complaint_count > 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as rate FROM customers",
            fetchone=True
        )

        summary = {
            'total': total,
            'high_risk': risk_map.get('高风险', 0),
            'medium_risk': risk_map.get('中风险', 0),
            'low_risk': risk_map.get('低风险', 0),
            'avg_satisfaction': float(avg_sat['avg_satisfaction']) if avg_sat and avg_sat['avg_satisfaction'] else 0,
            'avg_spend': float(avg_spend['avg_spend']) if avg_spend and avg_spend['avg_spend'] else 0,
            'complaint_rate': float(complaint_rate['rate']) if complaint_rate and complaint_rate['rate'] else 0,
        }

        # 2. 风险等级分布饼图
        risk_pie = [{'name': r['churn_risk_level'], 'value': r['count']} for r in risk_counts]

        # 3. 车辆类别分布饼图
        car_category_data = execute_query(
            "SELECT car_category as name, COUNT(*) as value FROM customers "
            "WHERE car_category IS NOT NULL GROUP BY car_category ORDER BY value DESC"
        )

        # 4. 动力类型分布饼图
        power_type_data = execute_query(
            "SELECT power_type as name, COUNT(*) as value FROM customers "
            "WHERE power_type IS NOT NULL GROUP BY power_type ORDER BY value DESC"
        )

        # 5. 客服月均联系次数分布柱状图
        service_contacts_data = execute_query(
            "SELECT monthly_service_contacts as name, COUNT(*) as value FROM customers "
            "GROUP BY monthly_service_contacts ORDER BY monthly_service_contacts"
        )

        # 6. 满意度评分分布柱状图
        satisfaction_data = execute_query(
            "SELECT satisfaction_score as name, COUNT(*) as value FROM customers "
            "GROUP BY satisfaction_score ORDER BY satisfaction_score"
        )

        # 7. 年份 × 风险等级趋势折线图
        yearly_risk = execute_query(
            "SELECT data_year, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' "
            "GROUP BY data_year, churn_risk_level ORDER BY data_year"
        )
        # 转为前端折线图需要的格式
        years = sorted(set(r['data_year'] for r in yearly_risk))
        risk_levels = ['高风险', '中风险', '低风险']
        yearly_trend = {
            'years': years,
            'series': []
        }
        for level in risk_levels:
            series_data = []
            for year in years:
                count = 0
                for r in yearly_risk:
                    if r['data_year'] == year and r['churn_risk_level'] == level:
                        count = r['count']
                        break
                series_data.append(count)
            yearly_trend['series'].append({'name': level, 'data': series_data})

        return jsonify(success_response({
            'summary': summary,
            'risk_pie': risk_pie,
            'car_category': car_category_data,
            'power_type': power_type_data,
            'service_contacts': service_contacts_data,
            'satisfaction': satisfaction_data,
            'yearly_trend': yearly_trend
        }))

    except Exception as e:
        return jsonify(error_response(f'获取仪表盘数据失败: {str(e)}'))


@analysis_bp.route('/distribution', methods=['GET'])
@login_required
def get_distribution():
    """
    客户分布分析接口
    返回: 车辆类别、动力类型、购车渠道、配置等级、车龄 五个维度的分布数据
    """
    try:
        # 车辆类别分布
        car_category = execute_query(
            "SELECT car_category as name, COUNT(*) as value FROM customers "
            "WHERE car_category IS NOT NULL GROUP BY car_category ORDER BY value DESC"
        )

        # 动力类型分布
        power_type = execute_query(
            "SELECT power_type as name, COUNT(*) as value FROM customers "
            "WHERE power_type IS NOT NULL GROUP BY power_type ORDER BY value DESC"
        )

        # 购车渠道分布
        purchase_channel = execute_query(
            "SELECT purchase_channel as name, COUNT(*) as value FROM customers "
            "WHERE purchase_channel IS NOT NULL GROUP BY purchase_channel ORDER BY value DESC"
        )

        # 配置等级分布
        config_level = execute_query(
            "SELECT config_level as name, COUNT(*) as value FROM customers "
            "WHERE config_level IS NOT NULL GROUP BY config_level ORDER BY value DESC"
        )

        # 车龄分布
        car_age = execute_query(
            "SELECT car_age as name, COUNT(*) as value FROM customers "
            "WHERE car_age IS NOT NULL GROUP BY car_age ORDER BY car_age"
        )

        return jsonify(success_response({
            'car_category': car_category,
            'power_type': power_type,
            'purchase_channel': purchase_channel,
            'config_level': config_level,
            'car_age': car_age
        }))

    except Exception as e:
        return jsonify(error_response(f'获取分布数据失败: {str(e)}'))


@analysis_bp.route('/consumption', methods=['GET'])
@login_required
def get_consumption():
    """
    消费行为分析接口
    返回: 年均消费金额直方图、距今最后消费天数直方图、到店频率分布、增值服务购买率
    """
    try:
        # 年均消费金额直方图 - 按区间分组
        spend_ranges = execute_query("""
            SELECT
                CASE
                    WHEN avg_annual_spend < 3000 THEN '0-3000'
                    WHEN avg_annual_spend < 6000 THEN '3000-6000'
                    WHEN avg_annual_spend < 9000 THEN '6000-9000'
                    WHEN avg_annual_spend < 12000 THEN '9000-12000'
                    WHEN avg_annual_spend < 15000 THEN '12000-15000'
                    ELSE '15000以上'
                END as name,
                COUNT(*) as value
            FROM customers
            GROUP BY name
            ORDER BY FIELD(name, '0-3000', '3000-6000', '6000-9000', '9000-12000', '12000-15000', '15000以上')
        """)

        # 距今最后消费天数直方图 - 按区间分组
        days_ranges = execute_query("""
            SELECT
                CASE
                    WHEN days_since_last_spend <= 30 THEN '0-30天'
                    WHEN days_since_last_spend <= 90 THEN '31-90天'
                    WHEN days_since_last_spend <= 180 THEN '91-180天'
                    WHEN days_since_last_spend <= 270 THEN '181-270天'
                    ELSE '270天以上'
                END as name,
                COUNT(*) as value
            FROM customers
            GROUP BY name
            ORDER BY FIELD(name, '0-30天', '31-90天', '91-180天', '181-270天', '270天以上')
        """)

        # 到店频率分布
        visit_freq = execute_query(
            "SELECT visit_frequency as name, COUNT(*) as value FROM customers "
            "GROUP BY visit_frequency ORDER BY visit_frequency"
        )

        # 增值服务购买率饼图
        value_added = execute_query(
            "SELECT has_value_added_service as name, COUNT(*) as value FROM customers "
            "WHERE has_value_added_service IS NOT NULL "
            "GROUP BY has_value_added_service"
        )

        return jsonify(success_response({
            'spend_histogram': spend_ranges,
            'days_histogram': days_ranges,
            'visit_frequency': visit_freq,
            'value_added_service': value_added
        }))

    except Exception as e:
        return jsonify(error_response(f'获取消费分析数据失败: {str(e)}'))


@analysis_bp.route('/satisfaction', methods=['GET'])
@login_required
def get_satisfaction():
    """
    满意度与投诉分析接口
    返回: 满意度分布、投诉类型分布、满意度×风险等级交叉分析、投诉×风险等级交叉分析
    """
    try:
        # 满意度评分分布柱状图
        satisfaction_dist = execute_query(
            "SELECT satisfaction_score as name, COUNT(*) as value FROM customers "
            "GROUP BY satisfaction_score ORDER BY satisfaction_score"
        )

        # 投诉类型分布饼图
        complaint_types = execute_query(
            "SELECT complaint_type as name, COUNT(*) as value FROM customers "
            "WHERE complaint_type IS NOT NULL GROUP BY complaint_type ORDER BY value DESC"
        )

        # 不同满意度下的流失风险占比（堆叠柱状图数据）
        satisfaction_risk = execute_query(
            "SELECT satisfaction_score, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' "
            "GROUP BY satisfaction_score, churn_risk_level "
            "ORDER BY satisfaction_score"
        )
        # 转换为前端需要的格式
        scores = sorted(set(r['satisfaction_score'] for r in satisfaction_risk))
        risk_levels = ['高风险', '中风险', '低风险']
        satisfaction_risk_chart = {
            'categories': [str(s) for s in scores],
            'series': []
        }
        for level in risk_levels:
            data = []
            for score in scores:
                count = 0
                for r in satisfaction_risk:
                    if r['satisfaction_score'] == score and r['churn_risk_level'] == level:
                        count = r['count']
                        break
                data.append(count)
            satisfaction_risk_chart['series'].append({'name': level, 'data': data})

        # 有无投诉 vs 流失风险（分组柱状图）
        complaint_risk = execute_query(
            "SELECT CASE WHEN complaint_count > 0 THEN '有投诉' ELSE '无投诉' END as complaint_status, "
            "churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' "
            "GROUP BY complaint_status, churn_risk_level"
        )
        complaint_risk_chart = {
            'categories': ['有投诉', '无投诉'],
            'series': []
        }
        for level in risk_levels:
            data = []
            for status in ['有投诉', '无投诉']:
                count = 0
                for r in complaint_risk:
                    if r['complaint_status'] == status and r['churn_risk_level'] == level:
                        count = r['count']
                        break
                data.append(count)
            complaint_risk_chart['series'].append({'name': level, 'data': data})

        return jsonify(success_response({
            'satisfaction_distribution': satisfaction_dist,
            'complaint_types': complaint_types,
            'satisfaction_vs_risk': satisfaction_risk_chart,
            'complaint_vs_risk': complaint_risk_chart
        }))

    except Exception as e:
        return jsonify(error_response(f'获取满意度分析数据失败: {str(e)}'))


@analysis_bp.route('/correlation', methods=['GET'])
@login_required
def get_correlation():
    """
    特征相关性分析接口
    计算数值特征之间的皮尔逊相关系数矩阵，供前端热力图展示
    """
    try:
        # 查询所有数值字段
        rows = execute_query(
            "SELECT maintenance_count, repair_count, avg_annual_spend, "
            "days_since_last_spend, visit_frequency, points_balance, "
            "complaint_count, satisfaction_score, monthly_service_contacts "
            "FROM customers"
        )

        if not rows:
            return jsonify(error_response('暂无数据'))

        # 定义特征名称（中文，用于前端展示）
        feature_names = [
            '年度保养次数', '年度维修次数', '年均消费金额',
            '距今最后消费', '到店频率', '积分余额',
            '投诉次数', '满意度', '客服月均联系'
        ]

        # 将数据库数据转为numpy数组
        field_keys = [
            'maintenance_count', 'repair_count', 'avg_annual_spend',
            'days_since_last_spend', 'visit_frequency', 'points_balance',
            'complaint_count', 'satisfaction_score', 'monthly_service_contacts'
        ]

        data_matrix = []
        for row in rows:
            data_matrix.append([float(row[k] or 0) for k in field_keys])

        data_array = np.array(data_matrix)

        # 计算相关系数矩阵
        corr_matrix = np.corrcoef(data_array, rowvar=False)

        # 转为前端热力图需要的格式: [[x, y, value], ...]
        heatmap_data = []
        for i in range(len(feature_names)):
            for j in range(len(feature_names)):
                value = round(float(corr_matrix[i][j]), 3)
                heatmap_data.append([i, j, value])

        return jsonify(success_response({
            'features': feature_names,
            'heatmap': heatmap_data
        }))

    except Exception as e:
        return jsonify(error_response(f'获取相关性数据失败: {str(e)}'))
