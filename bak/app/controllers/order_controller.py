"""老年陪伴服务系统 - 订单控制器"""
import logging
from datetime import datetime
from ..models.order import ServiceOrder
from ..models.order_status import OrderStatus
from ..models.service_type import ServiceType
from ..models.user import User
from ..models.companion import Companion
from ..utils.response import APIResponse
from ..utils.auth import role_required

logger = logging.getLogger(__name__)

def create_order(customer_id, service_type_id, scheduled_time, duration_minutes, address):
    """创建服务订单"""
    try:
        # 验证输入参数
        if not all([customer_id, service_type_id, scheduled_time, duration_minutes, address]):
            logger.warning('创建订单: 缺少必要参数')
            return APIResponse.bad_request('缺少必要参数')

        # 验证服务类型
        service_type = ServiceType.query.get(service_type_id)
        if not service_type:
            logger.warning(f'创建订单: 服务类型{service_type_id}不存在')
            return APIResponse.bad_request('服务类型不存在')

        # 验证用户
        customer = User.query.get(customer_id)
        if not customer:
            logger.warning(f'创建订单: 用户{customer_id}不存在')
            return APIResponse.not_found('用户不存在')

        # 验证时间
        try:
            scheduled_time = datetime.fromisoformat(scheduled_time)
            if scheduled_time < datetime.now():
                logger.warning(f'创建订单: 预约时间{scheduled_time}已过期')
                return APIResponse.bad_request('预约时间不能早于当前时间')
        except ValueError:
            logger.warning(f'创建订单: 无效的时间格式{scheduled_time}')
            return APIResponse.bad_request('无效的时间格式')

        # 创建订单
        order = ServiceOrder.create(
            customer_id=customer_id,
            service_type_id=service_type_id,
            scheduled_time=datetime.fromisoformat(scheduled_time),
            duration_minutes=duration_minutes,
            address=address,
            order_status_id=OrderStatus.get_pending_status().id
        )

        logger.info(f'创建订单成功: {order.id}')
        return APIResponse.created({
            'order_id': order.id,
            'status': order.status.status,
            'scheduled_time': order.scheduled_time.isoformat()
        })
    except Exception as e:
        logger.error(f'创建订单失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('创建订单失败')

def get_orders(user_id, role, page=1, per_page=10):
    """获取订单列表"""
    try:
        query = ServiceOrder.query

        # 根据用户角色过滤订单
        if role == 'elderly':
            query = query.filter_by(customer_id=user_id)
        elif role == 'companion':
            query = query.filter_by(companion_id=user_id)
        elif role != 'admin':
            return APIResponse.forbidden('无权查看订单列表')

        # 分页查询
        orders = query.order_by(
            ServiceOrder.created_at.desc()
        ).paginate(page=page, per_page=per_page)

        logger.info(f'获取订单列表: 用户{user_id}, 第{page}页')
        return APIResponse.success({
            'orders': [{
                'id': order.id,
                'customer_id': order.customer_id,
                'companion_id': order.companion_id,
                'service_type': order.service_type.name,
                'scheduled_time': order.scheduled_time.isoformat(),
                'duration_minutes': order.duration_minutes,
                'address': order.address,
                'status': order.status.status,
                'created_at': order.created_at.isoformat()
            } for order in orders.items],
            'total': orders.total,
            'pages': orders.pages,
            'current_page': orders.page
        })
    except Exception as e:
        logger.error(f'获取订单列表失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取订单列表失败')

def get_order_details(order_id, user_id, role):
    """获取订单详情"""
    try:
        order = ServiceOrder.query.get(order_id)
        if not order:
            return APIResponse.not_found('订单不存在')

        # 权限验证
        if role == 'elderly' and order.customer_id != user_id:
            return APIResponse.forbidden('无权查看该订单')
        if role == 'companion' and order.companion_id != user_id:
            return APIResponse.forbidden('无权查看该订单')

        logger.info(f'获取订单详情: {order_id}')
        return APIResponse.success({
            'id': order.id,
            'customer': {
                'id': order.customer.id,
                'name': order.customer.full_name,
                'phone': order.customer.phone_number
            },
            'companion': {
                'id': order.companion.id if order.companion else None,
                'name': order.companion.user.full_name if order.companion else None
            },
            'service_type': order.service_type.name,
            'scheduled_time': order.scheduled_time.isoformat(),
            'duration_minutes': order.duration_minutes,
            'address': order.address,
            'status': order.status.status,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat()
        })
    except Exception as e:
        logger.error(f'获取订单详情失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取订单详情失败')

def update_order_status(order_id, status_id, user_id, role):
    """更新订单状态"""
    try:
        order = ServiceOrder.query.get(order_id)
        if not order:
            return APIResponse.not_found('订单不存在')

        # 权限验证
        if role == 'elderly' and order.customer_id != user_id:
            return APIResponse.forbidden('无权更新该订单状态')
        if role == 'companion' and order.companion_id != user_id:
            return APIResponse.forbidden('无权更新该订单状态')

        # 验证状态
        status = OrderStatus.query.get(status_id)
        if not status:
            return APIResponse.bad_request('无效的订单状态')

        # 更新状态
        order.order_status_id = status_id
        order.update()

        logger.info(f'更新订单状态: {order_id} -> {status.status}')
        return APIResponse.success({
            'order_id': order.id,
            'new_status': order.status.status
        })
    except Exception as e:
        logger.error(f'更新订单状态失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新订单状态失败')

def assign_order(order_id, companion_id, admin_id):
    """分配订单给陪伴者"""
    try:
        # 验证输入参数
        if not all([order_id, companion_id, admin_id]):
            logger.warning('分配订单: 缺少必要参数')
            return APIResponse.bad_request('缺少必要参数')

        # 验证订单
        order = ServiceOrder.query.get(order_id)
        if not order:
            logger.warning(f'分配订单: 订单{order_id}不存在')
            return APIResponse.not_found('订单不存在')

        # 验证陪伴者
        companion = Companion.query.filter_by(user_id=companion_id).first()
        if not companion:
            logger.warning(f'分配订单: 陪伴者{companion_id}不存在')
            return APIResponse.not_found('陪伴者不存在')

        # 检查陪伴者是否有该服务类型的技能
        if not companion.has_skill(order.service_type_id):
            logger.warning(f'分配订单: 陪伴者{companion_id}不具备服务类型{order.service_type_id}的技能')
            return APIResponse.bad_request('陪伴者不具备该服务类型的技能')

        # 检查订单状态
        if order.status.status != 'pending':
            logger.warning(f'分配订单: 订单{order_id}状态{order.status.status}无法分配')
            return APIResponse.bad_request('当前订单状态无法分配')

        # 分配订单
        order.companion_id = companion_id
        order.order_status_id = OrderStatus.get_matched_status().id
        order.update()

        logger.info(f'分配订单: {order_id} -> 陪伴者{companion_id}')
        return APIResponse.success({
            'order_id': order.id,
            'companion_id': order.companion_id,
            'status': order.status.status
        })
    except Exception as e:
        logger.error(f'分配订单失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('分配订单失败')

def cancel_order(order_id, user_id, role):
    """取消订单"""
    try:
        order = ServiceOrder.query.get(order_id)
        if not order:
            return APIResponse.not_found('订单不存在')

        # 权限验证
        if role == 'elderly' and order.customer_id != user_id:
            return APIResponse.forbidden('无权取消该订单')
        if role == 'companion' and order.companion_id != user_id:
            return APIResponse.forbidden('无权取消该订单')

        # 检查订单状态是否可以取消
        if order.status.status not in ['pending', 'matched']:
            return APIResponse.bad_request('当前状态无法取消订单')

        # 更新状态为已取消
        order.order_status_id = OrderStatus.get_cancelled_status().id
        order.update()

        logger.info(f'取消订单: {order_id}')
        return APIResponse.success({
            'order_id': order.id,
            'status': order.status.status
        })
    except Exception as e:
        logger.error(f'取消订单失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('取消订单失败')
