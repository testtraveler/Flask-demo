"""老年陪伴服务系统 - 数据验证工具"""
import re
from datetime import datetime
from .response import APIResponse

ALLOWED_ROLES = ['admin', 'customer', 'companion', 'family']
ALLOWED_ORDER_STATUS = ['pending','matched', 'in_progress', 'completed', 'cancelled', 'failed']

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

def validate_order_time(start_time: str, end_time: str) -> bool:
    """验证订单时间有效性"""
    try:
        start = datetime.strptime(start_time, '%Y-%m-%d %H:%M')
        end = datetime.strptime(end_time, '%Y-%m-%d %H:%M')
        return start < end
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

def validate_order_status(status: str) -> bool:
    """验证订单状态"""
    status_list = ALLOWED_ORDER_STATUS
    return status in status_list

def validate_user_role(role_name: str) -> bool:
    """验证用户角色"""
    valid_roles = ALLOWED_ROLES
    return role_name in valid_roles

def validate_service_type(service_type: str) -> bool:
    """验证服务类型"""
    valid_types = ['accompany', 'health_care', 'housekeeping', 'shopping']
    return service_type in valid_types

def validate_proficiency_level(level: int) -> bool:
    """验证技能熟练度(1-5)"""
    return 1 <= level <= 5

def validate_heart_rate(rate: int) -> bool:
    """验证心率范围(30-200)"""
    return 30 <= rate <= 200

def validate_blood_pressure(pressure: str) -> bool:
    """验证血压格式(120/80)"""
    pattern = r'^\d{1,3}/\d{1,3}$'
    return re.match(pattern, pressure) is not None