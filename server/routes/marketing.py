# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 精准营销路由模块
根据客户的流失风险等级生成个性化营销推荐方案
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity

from utils.db import execute_query, execute_insert, paginate_query
from utils.auth import login_required, get_current_user, log_operation
from utils.common import success_response, error_response, serialize_list

# 创建营销蓝图
marketing_bp = Blueprint('marketing', __name__, url_prefix='/api/marketing')

# 不同风险等级对应的营销推荐方案
MARKETING_STRATEGIES = {
    '高风险': {
        'level': '高风险',
        'urgency': '紧急',
        'strategies': [
            {
                'name': '专属优惠券',
                'description': '发放大额专属优惠券（保养8折、维修7折），有效期30天',
                'target': '刺激消费回流，降低流失概率'
            },
            {
                'name': '1v1客服回访',
                'description': '安排专属客服进行一对一电话回访，了解客户不满原因并及时处理',
                'target': '修复客户关系，提升满意度'
            },
            {
                'name': '免费保养券',
                'description': '赠送一次免费基础保养服务（含机油、机滤更换）',
                'target': '以高价值服务吸引到店，重建信任'
            },
            {
                'name': '积分翻倍活动',
                'description': '未来3个月内消费积分双倍累计',
                'target': '提高客户粘性和消费频次'
            }
        ]
    },
    '中风险': {
        'level': '中风险',
        'urgency': '关注',
        'strategies': [
            {
                'name': '节日关怀短信',
                'description': '在重大节假日发送温馨祝福短信，附带专属小优惠',
                'target': '维护客户情感连接'
            },
            {
                'name': '到店礼品',
                'description': '到店即送精美礼品（车载香薰/手机支架等），不限消费',
                'target': '提高到店频率'
            },
            {
                'name': '增值服务体验',
                'description': '免费体验一次增值服务（车内消毒/空调清洗等）',
                'target': '让客户感受增值服务价值，促进后续购买'
            },
            {
                'name': '会员等级升级',
                'description': '临时提升至VIP会员，享受3个月VIP专属权益',
                'target': '提升客户身份认同感和忠诚度'
            }
        ]
    },
    '低风险': {
        'level': '低风险',
        'urgency': '常规',
        'strategies': [
            {
                'name': '常规会员活动推送',
                'description': '定期推送会员日活动、积分兑换等信息',
                'target': '保持客户活跃度'
            },
            {
                'name': '新车试驾邀约',
                'description': '邀请参加新车型发布会或试驾活动',
                'target': '增强品牌粘性，挖掘增购/换购潜力'
            },
            {
                'name': '老带新奖励',
                'description': '推荐新客户成功购车可获得高额积分奖励',
                'target': '发挥优质客户的口碑传播价值'
            }
        ]
    }
}


@marketing_bp.route('/recommend/<int:customer_id>', methods=['GET'])
@login_required
def get_recommendation(customer_id):
    """
    获取指定客户的营销推荐方案
    根据客户的风险等级匹配对应的营销策略
    同时保存推荐记录到数据库
    """
    user = get_current_user()

    # 查询客户信息
    customer = execute_query(
        "SELECT * FROM customers WHERE id = %s", (customer_id,), fetchone=True
    )
    if not customer:
        return jsonify(error_response('客户不存在'))

    risk_level = customer.get('churn_risk_level', '低风险')
    strategy = MARKETING_STRATEGIES.get(risk_level, MARKETING_STRATEGIES['低风险'])

    # 根据客户具体情况生成个性化推荐理由
    reasons = []
    if customer.get('satisfaction_score') and int(customer['satisfaction_score']) < 5:
        reasons.append(f"满意度较低（{customer['satisfaction_score']}分），需重点关注")
    if customer.get('days_since_last_spend') and int(customer['days_since_last_spend']) > 180:
        reasons.append(f"已{customer['days_since_last_spend']}天未消费，存在流失风险")
    if customer.get('complaint_count') and int(customer['complaint_count']) > 0:
        reasons.append(f"有{customer['complaint_count']}次投诉（{customer.get('complaint_type', '')}）")
    if customer.get('visit_frequency') and int(customer['visit_frequency']) < 3:
        reasons.append(f"到店频率偏低（{customer['visit_frequency']}次/年）")
    if customer.get('joined_marketing') == '否':
        reasons.append("未参与营销活动，互动意愿低")
    if customer.get('monthly_service_contacts') is not None and int(customer['monthly_service_contacts']) == 0:
        reasons.append("客服月均联系为0，可能已沉默")

    if not reasons:
        reasons.append("综合评估该客户状态良好")

    # 生成推荐方案文本
    strategy_names = '、'.join([s['name'] for s in strategy['strategies']])
    recommend_content = f"风险等级: {risk_level} | 推荐方案: {strategy_names}"

    # 保存推荐记录
    execute_insert(
        "INSERT INTO marketing_recommendations (customer_id, risk_level, recommend_content) VALUES (%s, %s, %s)",
        (customer_id, risk_level, recommend_content)
    )

    if user:
        log_operation(user['id'], user['username'], '营销推荐',
                      f'为客户ID={customer_id}生成营销推荐方案')

    return jsonify(success_response({
        'customer_id': customer_id,
        'customer_info': {
            'car_model': customer.get('car_model'),
            'car_category': customer.get('car_category'),
            'power_type': customer.get('power_type'),
            'satisfaction_score': customer.get('satisfaction_score'),
            'days_since_last_spend': customer.get('days_since_last_spend'),
            'visit_frequency': customer.get('visit_frequency'),
        },
        'risk_level': risk_level,
        'urgency': strategy['urgency'],
        'reasons': reasons,
        'strategies': strategy['strategies'],
        'recommend_content': recommend_content
    }))


@marketing_bp.route('/list', methods=['GET'])
@login_required
def get_marketing_list():
    """
    营销推荐客户列表（分页）
    展示所有客户及其风险等级，支持按风险等级筛选
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    churn_risk_level = request.args.get('churn_risk_level', '').strip()
    car_category = request.args.get('car_category', '').strip()

    where_clauses = ["churn_risk_level != ''"]
    params = []

    if churn_risk_level:
        where_clauses.append("churn_risk_level = %s")
        params.append(churn_risk_level)
    if car_category:
        where_clauses.append("car_category = %s")
        params.append(car_category)

    where_sql = " AND ".join(where_clauses)

    sql = f"""
        SELECT id, car_model, car_category, power_type, purchase_channel,
               satisfaction_score, days_since_last_spend, visit_frequency,
               complaint_count, complaint_type, joined_marketing,
               monthly_service_contacts, churn_risk_level
        FROM customers WHERE {where_sql}
        ORDER BY FIELD(churn_risk_level, '高风险', '中风险', '低风险'), id DESC
    """
    count_sql = f"SELECT COUNT(*) as total FROM customers WHERE {where_sql}"

    result = paginate_query(sql, count_sql, params, page, page_size)
    result['list'] = serialize_list(result['list'])

    # 为每个客户附带推荐方案摘要
    for item in result['list']:
        level = item.get('churn_risk_level', '低风险')
        strategy = MARKETING_STRATEGIES.get(level, MARKETING_STRATEGIES['低风险'])
        item['urgency'] = strategy['urgency']
        item['recommend_summary'] = '、'.join([s['name'] for s in strategy['strategies']])

    # 筛选下拉数据
    result['filters'] = {
        'risk_levels': ['高风险', '中风险', '低风险'],
        'car_categories': [r['car_category'] for r in execute_query(
            "SELECT DISTINCT car_category FROM customers WHERE car_category IS NOT NULL ORDER BY car_category"
        )],
    }

    return jsonify(success_response(result))
