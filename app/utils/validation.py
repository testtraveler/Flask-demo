"""老年陪伴服务系统 - 数据验证工具"""
import re
from typing import Optional, Union
from datetime import datetime
from .response import APIResponse

ALLOWED_ROLES = ['admin', 'customer', 'companion', 'family']
ALLOWED_SERVICE_ORDER_STATUS = ['pending','matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed']
ALLOWED_SEVERITIES = ['Low', 'Medium', 'High', 'Critical']
ALLOWED_ALERT_TYPES = ['System', 'Service', 'Billing', 'Security']
ALLOWED_SERVICE_TYPES = ['日常陪伴', '医疗陪护', '家政服务', '代购服务', '其他']
ALLOWED_COMPANION_SKILL_PROFICIENCY_LEVELS = ['Inexperienced','Competent', 'Skilled', 'Advanced', 'Expert']


def validate_phone_number(phone: str) -> bool:
    """验证手机号格式"""
    pattern = r'^1[3-9]\d{9}$'
    return re.match(pattern, phone) is not None

def validate_password(password: str) -> bool:
    """验证密码强度, 包含大小写字母和数字, 长度至少8位"""
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True

def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_date(date_str: str, format: str='%Y-%m-%d') -> bool:
    """验证日期格式"""
    try:
        datetime.strptime(date_str, format)
        return True
    except ValueError:
        return False

def validate_coordinates(latitude: str, longitude: str) -> bool:
    """验证经纬度坐标"""
    try:
        lat = float(latitude)
        lng = float(longitude)
        return -90 <= lat <= 90 and -180 <= lng <= 180
    except ValueError:
        return False

def validate_health_data(data: dict) -> bool:
    """验证健康数据"""
    required_fields = ['heart_rate', 'blood_pressure', 'device_id']
    if not all(field in data for field in required_fields):
        return False
    try:
        int(data['heart_rate'])
        return True
    except ValueError:
        return False

def validate_user_input(data: dict, required_fields: list) -> bool:
    """通用用户输入验证"""
    if not isinstance(data, dict):
        return False
    if not all(field in data for field in required_fields):
        return False
    return True

def validate_mac_address(mac_address: str) -> bool:
    """验证MAC地址格式"""
    pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
    return re.match(pattern, mac_address) is not None

def validate_service_order_status(status: str) -> bool:
    """验证订单状态"""
    return status in ALLOWED_SERVICE_ORDER_STATUS

def validate_user_role(role_name: str) -> bool:
    """验证用户角色"""
    return role_name in ALLOWED_ROLES

def validate_user_uniqueness(db_session, phone_number: Optional[str], email: Optional[str], exclude_user_id: Optional[int] = None) -> bool:
    """验证用户手机号或邮箱是否唯一
    
    Args:
        db_session: 数据库会话
        phone_number: 要验证的手机号(可为None)
        email: 要验证的邮箱(可为None)
        exclude_user_id: 要排除的用户ID(用于更新操作)
    
    Returns:
        bool: True表示唯一(无冲突), False表示有冲突
    """
    from app.models.user import User
    
    # 如果两者都为None，则视为唯一
    if phone_number is None and email is None:
        return True
        
    query = db_session.query(User)
    
    if exclude_user_id is not None:
        query = query.filter(User.id != exclude_user_id)
    
    # 检查手机号是否已存在
    if phone_number is not None:
        existing = query.filter(User.phone_number == phone_number).first()
        if existing:
            return False
    
    # 检查邮箱是否已存在
    if email is not None:
        existing = query.filter(User.email == email).first()
        if existing:
            return False
            
    return True

def validate_service_type(service_type: str) -> bool:
    """验证服务类型"""
    return service_type in ALLOWED_SERVICE_TYPES

def validate_proficiency_level(level: str) -> bool:
    """验证技能熟练度('Inexperienced','Competent', 'Skilled', 'Advanced', 'Expert')"""
    return level in ALLOWED_COMPANION_SKILL_PROFICIENCY_LEVELS

def validate_heart_rate(rate: int) -> bool:
    """验证心率范围(30-200)"""
    return 30 <= rate <= 200

def validate_systolic_pressure(pressure: int) -> bool:
    """验证收缩压范围(70-250)"""
    return 70 <= pressure <= 250

def validate_diastolic_pressure(pressure: int) -> bool:
    """验证舒张压范围(40-150)"""
    return 40 <= pressure <= 150

def validate_severity(severity: str) -> bool:
    """验证严重程度"""
    return severity in ALLOWED_SEVERITIES

def validate_alert_type(alert_type: str) -> bool:
    """验证告警类型"""
    return alert_type in ALLOWED_ALERT_TYPES

def validate_feedback_rating(rating: int) -> bool:
    """验证反馈评分(1-5)"""
    return 1 <= rating <= 5

