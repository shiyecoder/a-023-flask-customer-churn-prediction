# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 风险管理路由模块
提供风险等级总览（分布饼图、年度趋势、类别交叉分析）和高风险客户清单接口
"""

from flask import Blueprint, request, jsonify

from utils.db import execute_query, paginate_query
from utils.auth import login_required
from utils.common import success_response, error_response, serialize_list

# 创建风险管理蓝图
risk_bp = Blueprint('risk', __name__, url_prefix='/api/risk')


@risk_bp.route('/overview', methods=['GET'])
@login_required
def risk_overview():
    """
    风险等级总览接口
    返回三组图表数据:
    1. 风险等级分布饼图
    2. 风险等级按年度变化趋势折线图
    3. 风险等级 × 车辆类别 堆叠柱状图
    """
    try:
        # 1. 风险等级分布饼图
        risk_pie = execute_query(
            "SELECT churn_risk_level as name, COUNT(*) as value FROM customers "
            "WHERE churn_risk_level != '' GROUP BY churn_risk_level"
        )

        # 2. 风险等级按年度变化趋势
        yearly_risk = execute_query(
            "SELECT data_year, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' "
            "GROUP BY data_year, churn_risk_level ORDER BY data_year"
        )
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

        # 3. 风险等级 × 车辆类别 堆叠柱状图
        category_risk = execute_query(
            "SELECT car_category, churn_risk_level, COUNT(*) as count FROM customers "
            "WHERE churn_risk_level != '' AND car_category IS NOT NULL "
            "GROUP BY car_category, churn_risk_level ORDER BY car_category"
        )
        categories = sorted(set(r['car_category'] for r in category_risk))
        category_risk_chart = {
            'categories': categories,
            'series': []
        }
        for level in risk_levels:
            data = []
            for cat in categories:
                count = 0
                for r in category_risk:
                    if r['car_category'] == cat and r['churn_risk_level'] == level:
                        count = r['count']
                        break
                data.append(count)
            category_risk_chart['series'].append({'name': level, 'data': data})

        return jsonify(success_response({
            'risk_pie': risk_pie,
            'yearly_trend': yearly_trend,
            'category_risk': category_risk_chart
        }))

    except Exception as e:
        return jsonify(error_response(f'获取风险总览数据失败: {str(e)}'))


@risk_bp.route('/high-risk', methods=['GET'])
@login_required
def high_risk_customers():
    """
    高风险客户清单（分页+搜索）
    查询参数: page, page_size, car_category, power_type, data_year
    自动筛选churn_risk_level='高风险'的客户
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    car_category = request.args.get('car_category', '').strip()
    power_type = request.args.get('power_type', '').strip()
    data_year = request.args.get('data_year', '').strip()

    # 基础条件：高风险客户
    where_clauses = ["churn_risk_level = '高风险'"]
    params = []

    if car_category:
        where_clauses.append("car_category = %s")
        params.append(car_category)
    if power_type:
        where_clauses.append("power_type = %s")
        params.append(power_type)
    if data_year:
        where_clauses.append("data_year = %s")
        params.append(data_year)

    where_sql = " AND ".join(where_clauses)

    sql = f"SELECT * FROM customers WHERE {where_sql} ORDER BY satisfaction_score ASC, days_since_last_spend DESC"
    count_sql = f"SELECT COUNT(*) as total FROM customers WHERE {where_sql}"

    result = paginate_query(sql, count_sql, params, page, page_size)
    result['list'] = serialize_list(result['list'])

    # 返回高风险客户的筛选下拉数据
    filters = {
        'car_categories': [r['car_category'] for r in execute_query(
            "SELECT DISTINCT car_category FROM customers WHERE churn_risk_level='高风险' AND car_category IS NOT NULL"
        )],
        'power_types': [r['power_type'] for r in execute_query(
            "SELECT DISTINCT power_type FROM customers WHERE churn_risk_level='高风险' AND power_type IS NOT NULL"
        )],
        'data_years': [r['data_year'] for r in execute_query(
            "SELECT DISTINCT data_year FROM customers WHERE churn_risk_level='高风险' ORDER BY data_year"
        )],
    }
    result['filters'] = filters

    return jsonify(success_response(result))
