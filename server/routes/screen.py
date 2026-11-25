# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 数据大屏路由模块
为三个可视化大屏页面提供数据接口:
1. 客户概览大屏 - 客户总体画像
2. 风险分析大屏 - 流失风险深度分析
3. 经营分析大屏 - 经营指标分析
"""

from flask import Blueprint, jsonify

from utils.db import execute_query
from utils.auth import login_required
from utils.common import success_response, error_response

# 创建大屏蓝图
screen_bp = Blueprint('screen', __name__, url_prefix='/api/screen')


@screen_bp.route('/customer', methods=['GET'])
@login_required
def customer_screen():
    """
    客户概览大屏数据接口
    返回数据:
    - 客户总数
    - 按车辆类别分布
    - 按动力类型分布
    - 按购车渠道分布
    - TOP10热门车型
    - 车龄分布
    """
    try:
        # 客户总数
        total = execute_query("SELECT COUNT(*) as total FROM customers", fetchone=True)

        # 各年份客户数
        yearly_count = execute_query(
            "SELECT data_year as name, COUNT(*) as value FROM customers "
            "GROUP BY data_year ORDER BY data_year"
        )

        # 按车辆类别分布
        car_category = execute_query(
            "SELECT car_category as name, COUNT(*) as value FROM customers "
            "WHERE car_category IS NOT NULL GROUP BY car_category ORDER BY value DESC"
        )

        # 按动力类型分布
        power_type = execute_query(
            "SELECT power_type as name, COUNT(*) as value FROM customers "
            "WHERE power_type IS NOT NULL GROUP BY power_type ORDER BY value DESC"
        )

        # 按购车渠道分布
        purchase_channel = execute_query(
            "SELECT purchase_channel as name, COUNT(*) as value FROM customers "
            "WHERE purchase_channel IS NOT NULL GROUP BY purchase_channel ORDER BY value DESC"
        )

        # TOP10热门车型
        top_models = execute_query(
            "SELECT car_model as name, COUNT(*) as value FROM customers "
            "WHERE car_model IS NOT NULL GROUP BY car_model ORDER BY value DESC LIMIT 10"
        )

        # 车龄分布
        car_age = execute_query(
            "SELECT car_age as name, COUNT(*) as value FROM customers "
            "WHERE car_age IS NOT NULL GROUP BY car_age ORDER BY car_age"
        )

        # 配置等级分布
        config_level = execute_query(
            "SELECT config_level as name, COUNT(*) as value FROM customers "
            "WHERE config_level IS NOT NULL GROUP BY config_level ORDER BY value DESC"
        )

        # 风险等级分布
        risk_dist = execute_query(
            "SELECT churn_risk_level as name, COUNT(*) as value FROM customers "
            "WHERE churn_risk_level != '' AND churn_risk_level IS NOT NULL "
            "GROUP BY churn_risk_level"
        )
        high_risk = next((r['value'] for r in (risk_dist or []) if r['name'] == '高风险'), 0)
        medium_risk = next((r['value'] for r in (risk_dist or []) if r['name'] == '中风险'), 0)
        low_risk = next((r['value'] for r in (risk_dist or []) if r['name'] == '低风险'), 0)

        # 满意度分布
        satisfaction = execute_query(
            "SELECT satisfaction_score as name, COUNT(*) as value FROM customers "
            "WHERE satisfaction_score IS NOT NULL "
            "GROUP BY satisfaction_score ORDER BY satisfaction_score"
        )

        # 消费金额分段
        spend = execute_query("""
            SELECT t.name, t.value FROM (
                SELECT
                    CASE
                        WHEN avg_annual_spend < 4000 THEN '0-4千'
                        WHEN avg_annual_spend < 6000 THEN '4-6千'
                        WHEN avg_annual_spend < 8000 THEN '6-8千'
                        WHEN avg_annual_spend < 10000 THEN '8千-1万'
                        WHEN avg_annual_spend < 15000 THEN '1-1.5万'
                        ELSE '1.5万以上'
                    END as name,
                    COUNT(*) as value,
                    MIN(avg_annual_spend) as sort_key
                FROM customers
                GROUP BY name
            ) t ORDER BY t.sort_key
        """)

        return jsonify(success_response({
            'total': total['total'] if total else 0,
            'high_risk': high_risk,
            'medium_risk': medium_risk,
            'low_risk': low_risk,
            'yearly_count': yearly_count,
            'car_category': car_category,
            'power_type': power_type,
            'purchase_channel': purchase_channel,
            'top_models': top_models,
            'car_age': car_age,
            'config_level': config_level,
            'risk_distribution': risk_dist,
            'satisfaction': satisfaction,
            'spend': spend
        }))

    except Exception as e:
        return jsonify(error_response(f'获取客户大屏数据失败: {str(e)}'))


@screen_bp.route('/risk', methods=['GET'])
@login_required
def risk_screen():
    """
    风险分析大屏数据接口
    返回数据:
    - 风险等级分布
    - 风险等级按年度趋势
    - 风险等级 × 车辆类别
    - 风险等级 × 动力类型
    - 满意度 × 风险等级关系
    - 高风险客户关键特征
    """
    try:
        # 风险等级分布
        risk_dist = execute_query(
            "SELECT churn_risk_level as name, COUNT(*) as value FROM customers "
            "WHERE churn_risk_level != '' GROUP BY churn_risk_level"
        )

        # 风险等级按年度趋势
        yearly_risk = execute_query(
            "SELECT data_year, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' GROUP BY data_year, churn_risk_level ORDER BY data_year"
        )
        years = sorted(set(r['data_year'] for r in yearly_risk))
        risk_levels = ['高风险', '中风险', '低风险']
        yearly_trend = {'years': years, 'series': []}
        for level in risk_levels:
            data = [next((r['count'] for r in yearly_risk if r['data_year'] == y and r['churn_risk_level'] == level), 0) for y in years]
            yearly_trend['series'].append({'name': level, 'data': data})

        # 风险等级 × 车辆类别
        cat_risk = execute_query(
            "SELECT car_category, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' AND car_category IS NOT NULL "
            "GROUP BY car_category, churn_risk_level"
        )
        categories = sorted(set(r['car_category'] for r in cat_risk))
        cat_risk_chart = {'categories': categories, 'series': []}
        for level in risk_levels:
            data = [next((r['count'] for r in cat_risk if r['car_category'] == c and r['churn_risk_level'] == level), 0) for c in categories]
            cat_risk_chart['series'].append({'name': level, 'data': data})

        # 风险等级 × 动力类型
        power_risk = execute_query(
            "SELECT power_type, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' AND power_type IS NOT NULL "
            "GROUP BY power_type, churn_risk_level"
        )
        power_types = sorted(set(r['power_type'] for r in power_risk))
        power_risk_chart = {'categories': power_types, 'series': []}
        for level in risk_levels:
            data = [next((r['count'] for r in power_risk if r['power_type'] == p and r['churn_risk_level'] == level), 0) for p in power_types]
            power_risk_chart['series'].append({'name': level, 'data': data})

        # 满意度 × 风险等级
        sat_risk = execute_query(
            "SELECT satisfaction_score, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' "
            "GROUP BY satisfaction_score, churn_risk_level ORDER BY satisfaction_score"
        )
        scores = sorted(set(r['satisfaction_score'] for r in sat_risk))
        sat_risk_chart = {'categories': [str(s) for s in scores], 'series': []}
        for level in risk_levels:
            data = [next((r['count'] for r in sat_risk if r['satisfaction_score'] == s and r['churn_risk_level'] == level), 0) for s in scores]
            sat_risk_chart['series'].append({'name': level, 'data': data})

        # 高风险客户的平均特征值（关键指标）
        high_risk_features = execute_query("""
            SELECT
                ROUND(AVG(satisfaction_score), 1) as avg_satisfaction,
                ROUND(AVG(days_since_last_spend), 0) as avg_days_since_last,
                ROUND(AVG(visit_frequency), 1) as avg_visit_freq,
                ROUND(AVG(complaint_count), 2) as avg_complaint,
                ROUND(AVG(monthly_service_contacts), 1) as avg_service_contacts,
                ROUND(AVG(avg_annual_spend), 0) as avg_spend,
                COUNT(*) as total
            FROM customers WHERE churn_risk_level = '高风险'
        """, fetchone=True)

        # 从 risk_distribution 算出各等级数量
        total_count = execute_query("SELECT COUNT(*) as cnt FROM customers", fetchone=True)
        high_count = next((r['value'] for r in (risk_dist or []) if r['name'] == '高风险'), 0)
        medium_count = next((r['value'] for r in (risk_dist or []) if r['name'] == '中风险'), 0)
        low_count = next((r['value'] for r in (risk_dist or []) if r['name'] == '低风险'), 0)

        # 风险因素 TOP5（基于高风险客户特征与整体的偏差）
        overall = execute_query("""
            SELECT
                ROUND(AVG(satisfaction_score), 1) as avg_satisfaction,
                ROUND(AVG(days_since_last_spend), 0) as avg_days_since_last,
                ROUND(AVG(visit_frequency), 1) as avg_visit_freq,
                ROUND(AVG(complaint_count), 2) as avg_complaint,
                ROUND(AVG(monthly_service_contacts), 1) as avg_service_contacts
            FROM customers
        """, fetchone=True)
        factors = []
        if high_risk_features and overall:
            hr = high_risk_features
            factors = [
                {'name': '满意度低', 'value': max(0, round(float(overall['avg_satisfaction'] or 0) - float(hr['avg_satisfaction'] or 0), 1) * 20)},
                {'name': '消费间隔长', 'value': max(0, round(float(hr['avg_days_since_last'] or 0) - float(overall['avg_days_since_last'] or 0), 0))},
                {'name': '到店频率低', 'value': max(0, round(float(overall['avg_visit_freq'] or 0) - float(hr['avg_visit_freq'] or 0), 1) * 15)},
                {'name': '投诉次数多', 'value': max(0, round(float(hr['avg_complaint'] or 0) * 100, 0))},
                {'name': '客服联系少', 'value': max(0, round(float(overall['avg_service_contacts'] or 0) - float(hr['avg_service_contacts'] or 0), 1) * 20)},
            ]
            factors.sort(key=lambda x: x['value'], reverse=True)
            factors = factors[:5]

        # 投诉类型分布
        complaint_types = execute_query(
            "SELECT complaint_type as name, COUNT(*) as value FROM customers "
            "WHERE complaint_type IS NOT NULL GROUP BY complaint_type ORDER BY value DESC"
        )

        # 积分使用状态分布（归类：低频 / 活跃）
        points_usage = execute_query("""
            SELECT
                CASE
                    WHEN points_usage_status = '低频' THEN '低频'
                    WHEN points_usage_status LIKE '活跃%%' THEN '活跃'
                    ELSE IFNULL(points_usage_status, '未知')
                END as name,
                COUNT(*) as value
            FROM customers
            WHERE points_usage_status IS NOT NULL
            GROUP BY name
            ORDER BY value DESC
        """)

        return jsonify(success_response({
            'total': total_count['cnt'] if total_count else 0,
            'high_risk': high_count,
            'medium_risk': medium_count,
            'low_risk': low_count,
            'risk_distribution': risk_dist,
            'yearly_trend': yearly_trend,
            'category_risk': cat_risk_chart,
            'power_risk': power_risk_chart,
            'satisfaction_risk': sat_risk_chart,
            'high_risk_features': high_risk_features,
            'factors': factors,
            'complaint_types': complaint_types,
            'points_usage': points_usage
        }))

    except Exception as e:
        return jsonify(error_response(f'获取风险大屏数据失败: {str(e)}'))


@screen_bp.route('/business', methods=['GET'])
@login_required
def business_screen():
    """
    经营分析大屏数据接口
    返回数据:
    - 各车辆类别平均消费
    - 各渠道消费金额
    - 各车龄段到店频率
    - 投诉类型分布
    - 营销活动参与率
    - 客服联系次数分布
    """
    try:
        # 各车辆类别的平均消费金额
        spend_by_category = execute_query(
            "SELECT car_category as name, ROUND(AVG(avg_annual_spend), 0) as value "
            "FROM customers WHERE car_category IS NOT NULL "
            "GROUP BY car_category ORDER BY value DESC"
        )

        # 各购车渠道的平均消费金额
        spend_by_channel = execute_query(
            "SELECT purchase_channel as name, ROUND(AVG(avg_annual_spend), 0) as value "
            "FROM customers WHERE purchase_channel IS NOT NULL "
            "GROUP BY purchase_channel ORDER BY value DESC"
        )

        # 各车龄段的平均到店频率
        freq_by_age = execute_query(
            "SELECT car_age as name, ROUND(AVG(visit_frequency), 1) as value "
            "FROM customers WHERE car_age IS NOT NULL "
            "GROUP BY car_age ORDER BY car_age"
        )

        # 投诉类型分布
        complaint_types = execute_query(
            "SELECT complaint_type as name, COUNT(*) as value FROM customers "
            "WHERE complaint_type IS NOT NULL GROUP BY complaint_type ORDER BY value DESC"
        )

        # 营销活动参与率
        marketing_rate = execute_query(
            "SELECT joined_marketing as name, COUNT(*) as value FROM customers "
            "WHERE joined_marketing IS NOT NULL GROUP BY joined_marketing"
        )

        # 客服月均联系次数分布
        service_dist = execute_query(
            "SELECT monthly_service_contacts as name, COUNT(*) as value FROM customers "
            "GROUP BY monthly_service_contacts ORDER BY monthly_service_contacts"
        )

        # 增值服务购买率
        value_added = execute_query(
            "SELECT has_value_added_service as name, COUNT(*) as value FROM customers "
            "WHERE has_value_added_service IS NOT NULL GROUP BY has_value_added_service"
        )

        # 各配置等级的平均消费
        spend_by_config = execute_query(
            "SELECT config_level as name, ROUND(AVG(avg_annual_spend), 0) as value "
            "FROM customers WHERE config_level IS NOT NULL "
            "GROUP BY config_level ORDER BY value DESC"
        )

        # 经营统计指标
        stats = execute_query("""
            SELECT
                ROUND(AVG(avg_annual_spend), 0) as avg_spend,
                ROUND(AVG(satisfaction_score), 1) as avg_satisfaction,
                ROUND(AVG(visit_frequency), 1) as avg_visit
            FROM customers
        """, fetchone=True)
        va_total = execute_query("SELECT COUNT(*) as cnt FROM customers", fetchone=True)
        va_yes = execute_query(
            "SELECT COUNT(*) as cnt FROM customers WHERE has_value_added_service = '是'",
            fetchone=True
        )
        service_rate = '0%'
        if va_total and va_total['cnt'] > 0 and va_yes:
            service_rate = str(round(va_yes['cnt'] / va_total['cnt'] * 100, 1)) + '%'

        # 月度消费趋势（按数据年份汇总月均消费）
        spend_trend = execute_query(
            "SELECT CONCAT(data_year, '年') as name, ROUND(AVG(avg_annual_spend), 0) as value "
            "FROM customers GROUP BY data_year ORDER BY data_year"
        )

        # 满意度趋势（按年度）
        satisfaction_trend = execute_query(
            "SELECT data_year as name, ROUND(AVG(satisfaction_score), 1) as value "
            "FROM customers GROUP BY data_year ORDER BY data_year"
        )

        # 积分使用状态分布（归类：低频 / 活跃）
        points_usage = execute_query("""
            SELECT
                CASE
                    WHEN points_usage_status = '低频' THEN '低频'
                    WHEN points_usage_status LIKE '活跃%%' THEN '活跃'
                    ELSE IFNULL(points_usage_status, '未知')
                END as name,
                COUNT(*) as value
            FROM customers
            WHERE points_usage_status IS NOT NULL
            GROUP BY name
            ORDER BY value DESC
        """)

        # 保养维修次数分段
        maintenance = execute_query("""
            SELECT t.name, t.value FROM (
                SELECT
                    CASE
                        WHEN maintenance_count = 0 THEN '0次'
                        WHEN maintenance_count <= 3 THEN '1-3次'
                        WHEN maintenance_count <= 6 THEN '4-6次'
                        ELSE '7+次'
                    END as name,
                    COUNT(*) as value,
                    MIN(maintenance_count) as sort_key
                FROM customers
                GROUP BY name
            ) t ORDER BY t.sort_key
        """)

        return jsonify(success_response({
            'avg_spend': str(stats['avg_spend']) if stats else '--',
            'avg_satisfaction': str(stats['avg_satisfaction']) if stats else '--',
            'avg_visit': str(stats['avg_visit']) if stats else '--',
            'service_rate': service_rate,
            'spend_trend': spend_trend,
            'spend_by_category': spend_by_category,
            'spend_by_channel': spend_by_channel,
            'spend_by_config': spend_by_config,
            'freq_by_age': freq_by_age,
            'complaint_types': complaint_types,
            'marketing_rate': marketing_rate,
            'service_distribution': service_dist,
            'value_added_service': value_added,
            'satisfaction_trend': satisfaction_trend,
            'points_usage': points_usage,
            'maintenance': maintenance
        }))

    except Exception as e:
        return jsonify(error_response(f'获取经营大屏数据失败: {str(e)}'))
