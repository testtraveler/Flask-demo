"""老年陪伴服务系统 - 订单路由"""
from flask import Blueprint, request, url_for
from flask.logging import default_handler
import logging
from datetime import datetime
from flask_jwt_extended import get_jwt_identity, get_jwt
from ..models import ServiceOrder, OrderStatus, Companion, User, CompanionSkill
from ..utils.response import APIResponse
from ..utils.auth import login_required, role_required

def validate_order_times(start_time, end_time):
    """验证订单时间有效性"""
    if start_time and end_time and start_time >= end_time:
        return False
    if start_time and start_time < datetime.now():
        return False
    return True

def validate_status_transition(current_status_id, new_status_id):
    """验证状态流转是否合法"""
    valid_transitions = {
        1: [2, 4],  # 待确认 -> 已确认/已取消
        2: [3, 4],  # 已确认 -> 进行中/已取消
        3: [5],     # 进行中 -> 已完成
    }
    return new_status_id in valid_transitions.get(current_status_id, [])

order_bp = Blueprint('order', __name__, url_prefix='/orders')

# 配置日志
logger = logging.getLogger(__name__)
logger.addHandler(default_handler)
logger.setLevel(logging.INFO)

@order_bp.post('/')
@login_required
@role_required(['elderly', 'family'])
def create_order():
    """创建服务订单"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or 'service_type_id' not in data:
            return APIResponse.bad_request('缺少必要参数')
            
        # 验证时间
        start_time = datetime.fromisoformat(data['start_time']) if 'start_time' in data else None
        end_time = datetime.fromisoformat(data['end_time']) if 'end_time' in data else None
        if not validate_order_times(start_time, end_time):
            return APIResponse.bad_request('无效的时间设置')
            
        # 创建订单
        order = ServiceOrder.create(
            user_id=user_id,
            service_type_id=data['service_type_id'],
            start_time=start_time,
            end_time=end_time,
            address=data.get('address'),
            notes=data.get('notes'),
            status_id=1  # 默认状态：待确认
        )
        
        logger.info(f'创建订单: 用户{user_id}, 订单{order.id}')
        return APIResponse.created({
            'order_id': order.id,
            'status': order.status.status
        }, location=url_for('order.get_order', order_id=order.id))
    except Exception as e:
        logger.error(f'创建订单失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('创建订单失败')

@order_bp.get('/<string:order_id>')
@login_required
def get_order(order_id):
    """获取订单详情"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        order = ServiceOrder.query.get(order_id)
        if not order:
            return APIResponse.not_found('订单不存在')
            
        # 权限验证
        if role not in ['admin', 'companion'] and order.user_id != user_id:
            return APIResponse.forbidden('无权查看该订单')
            
        # 验证订单ID格式
        if len(order_id) != 36:  # UUID长度
            return APIResponse.bad_request('无效的订单ID')
            
        logger.info(f'获取订单详情: {order_id}')
        return APIResponse.success({
            'id': order.id,
            'user_id': order.user_id,
            'companion_id': order.companion_id,
            'service_type': order.service_type.name,
            'start_time': order.start_time.isoformat() if order.start_time else None,
            'end_time': order.end_time.isoformat() if order.end_time else None,
            'status': order.status.status,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat()
        })
    except Exception as e:
        logger.error(f'获取订单详情失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取订单详情失败')

@order_bp.put('/<string:order_id>/status')
@login_required
@role_required(['admin', 'companion'])
def update_order_status(order_id):
    """更新订单状态"""
    try:
        order = ServiceOrder.query.get(order_id)
        if not order:
            return APIResponse.not_found('订单不存在')
            
        data = request.get_json()
        if not data or 'status_id' not in data:
            return APIResponse.bad_request('缺少状态参数')
            
        # 验证状态流转
        if not validate_status_transition(order.status_id, data['status_id']):
            return APIResponse.bad_request('无效的状态流转')
            
        # 更新状态
        order.status_id = data['status_id']
        db.session.commit()
        
        logger.info(f'更新订单状态: {order_id}, 新状态{order.status.status}')
        return APIResponse.success({
            'order_id': order.id,
            'new_status': order.status.status
        })
    except Exception as e:
        logger.error(f'更新订单状态失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新订单状态失败')

@order_bp.put('/<string:order_id>/assign')
@login_required
@role_required(['admin'])
def assign_order(order_id):
    """分配陪伴者"""
    try:
        order = ServiceOrder.query.get(order_id)
        if not order:
            return APIResponse.not_found('订单不存在')
            
        data = request.get_json()
        if not data or 'companion_id' not in data:
            return APIResponse.bad_request('缺少陪伴者ID')
            
        companion = Companion.query.get(data['companion_id'])
        if not companion:
            return APIResponse.not_found('陪伴者不存在')
            
        # 验证陪伴者是否有相应技能
        if not CompanionSkill.query.filter_by(
            companion_id=companion.id,
            service_type_id=order.service_type_id
        ).first():
            return APIResponse.bad_request('陪伴者不具备该服务技能')
            
        # 分配陪伴者
        order.companion_id = companion.id
        db.session.commit()
        
        logger.info(f'分配订单: {order_id} -> 陪伴者{companion.id}')
        return APIResponse.success({
            'order_id': order.id,
            'assigned_companion': companion.id
        })
    except Exception as e:
        logger.error(f'分配订单失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('分配订单失败')
