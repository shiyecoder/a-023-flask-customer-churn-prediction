# -*- coding: utf-8 -*-
"""
车企客户流失预测系统 - 通用工具模块
提供日期格式化、响应构建、风险等级计算等通用函数
"""

from datetime import datetime, date


def format_datetime(obj):
    """
    全局日期时间格式化函数
    将datetime/date对象转换为字符串格式
    参数:
        obj: datetime或date对象
    返回值: 格式化后的字符串
    """
    if isinstance(obj, datetime):
        return obj.strftime('%Y-%m-%d %H:%M:%S')
    elif isinstance(obj, date):
        return obj.strftime('%Y-%m-%d')
    return str(obj)


def success_response(data=None, message='操作成功'):
    """
    构建成功响应
    参数:
        data: 返回数据
        message: 提示信息
    返回值: 标准JSON响应字典
    """
    return {'code': 200, 'message': message, 'data': data}


def error_response(message='操作失败', code=400, data=None):
    """
    构建错误响应
    参数:
        message: 错误信息
        code: 错误码
        data: 附加数据
    返回值: 标准JSON响应字典
    """
    return {'code': code, 'message': message, 'data': data}


def calculate_churn_risk(row):
    """
    计算单个客户的流失风险等级
    评分规则：
    - 满意度低：<5 → +3分，5-7 → +1分
    - 距今最后消费天数大：>270 → +2分，>180 → +1分
    - 到店频率低：<3 → +2分，<6 → +1分
    - 有投诉：+2分
    - 未参与营销活动：+1分
    - 客服联系少：0次 → +2分，1次 → +1分
    最终: >=6分 → 高风险，3-5分 → 中风险，<3分 → 低风险
    """
    score = 0

    # 满意度评分
    satisfaction = int(row.get('satisfaction_score', 10))
    if satisfaction < 5:
        score += 3
    elif satisfaction <= 7:
        score += 1

    # 距今最后消费天数
    days = int(row.get('days_since_last_spend', 0))
    if days > 270:
        score += 2
    elif days > 180:
        score += 1

    # 到店频率
    freq = int(row.get('visit_frequency', 12))
    if freq < 3:
        score += 2
    elif freq < 6:
        score += 1

    # 投诉次数
    complaints = int(row.get('complaint_count', 0))
    if complaints > 0:
        score += 2

    # 是否参与营销活动
    marketing = row.get('joined_marketing', '是')
    if marketing == '否':
        score += 1

    # 客服月均联系次数
    contacts = int(row.get('monthly_service_contacts', 5))
    if contacts == 0:
        score += 2
    elif contacts == 1:
        score += 1

    # 根据总分判断风险等级
    if score >= 6:
        return '高风险'
    elif score >= 3:
        return '中风险'
    else:
        return '低风险'


def serialize_row(row):
    """
    序列化数据库查询结果中的日期字段
    将字典中所有datetime/date类型值转为字符串
    参数:
        row: 数据库查询返回的字典
    返回值: 序列化后的字典
    """
    if row is None:
        return None
    result = {}
    for key, value in row.items():
        if isinstance(value, (datetime, date)):
            result[key] = format_datetime(value)
        else:
            result[key] = value
    return result


def serialize_list(rows):
    """
    批量序列化数据库查询结果列表
    参数:
        rows: 字典列表
    返回值: 序列化后的字典列表
    """
    if not rows:
        return []
    return [serialize_row(row) for row in rows]
