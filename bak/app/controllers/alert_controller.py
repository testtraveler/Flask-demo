"""老年陪伴服务系统 - 告警控制器"""
import logging
from datetime import datetime, timedelta
from ..models.alert import Alert
from ..models.user import User
from ..utils.response import APIResponse
from ..utils.auth import role_required

logger = logging.getLogger(__name__)

def get_alerts(user_id, role, resolved=None, page=1, per_page=10):
    """获取告警列表"""
    try:
        if not user_id or not role:
            logger.warning('获取告警列表: 缺少必要参数')
            return APIResponse.bad_request('缺少用户ID或角色信息')
            
        if page <= 0 or per_page <= 0:
            logger.warning(f'获取告警列表: 无效的分页参数 page={page}, per_page={per_page}')
            return APIResponse.bad_request('分页参数必须大于0')
            
        query = Alert.query
        
        # 根据用户角色过滤告警
        if role == 'elderly':
            query = query.filter_by(user_id=user_id)
        elif role != 'admin':
            logger.warning(f'获取告警列表: 用户{user_id}角色{role}无权访问')
            return APIResponse.forbidden('无权查看告警列表')
            
        # 根据解决状态过滤
        if resolved is not None:
            query = query.filter(Alert.resolved_at.is_(None) if not resolved else Alert.resolved_at.isnot(None))
            
        alerts = query.order_by(
            Alert.triggered_at.desc()
        ).paginate(page=page, per_page=per_page)
        
        logger.info(f'获取告警列表: 用户{user_id}, 第{page}页')
        return APIResponse.success({
            'alerts': [{
                'id': alert.id,
                'alert_type': alert.alert_type,
                'message': alert.message,
                'severity': alert.severity,
                'triggered_at': alert.triggered_at.isoformat(),
                'resolved_at': alert.resolved_at.isoformat() if alert.resolved_at else None,
                'order_id': alert.order_id
            } for alert in alerts.items],
            'total': alerts.total,
            'pages': alerts.pages,
            'current_page': alerts.page
        })
    except Exception as e:
        logger.error(f'获取告警列表失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取告警列表失败')

def get_alert_details(alert_id, user_id, role):
    """获取告警详情"""
    try:
        alert = Alert.query.get(alert_id)
        if not alert:
            return APIResponse.not_found('告警不存在')
            
        # 权限验证
        if role == 'elderly' and alert.user_id != user_id:
            return APIResponse.forbidden('无权查看该告警')
            
        logger.info(f'获取告警详情: {alert_id}')
        return APIResponse.success({
            'id': alert.id,
            'alert_type': alert.alert_type,
            'message': alert.message,
            'severity': alert.severity,
            'triggered_at': alert.triggered_at.isoformat(),
            'resolved_at': alert.resolved_at.isoformat() if alert.resolved_at else None,
            'order_id': alert.order_id,
            'user': {
                'id': alert.user.id,
                'name': alert.user.full_name,
                'phone': alert.user.phone_number
            } if alert.user else None,
            'order': {
                'id': alert.order.id,
                'status': alert.order.status.status,
                'scheduled_time': alert.order.scheduled_time.isoformat()
            } if alert.order else None
        })
    except Exception as e:
        logger.error(f'获取告警详情失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取告警详情失败')

def resolve_alert(alert_id, user_id, role):
    """标记告警为已解决"""
    try:
        if not alert_id or not user_id or not role:
            logger.warning('解决告警: 缺少必要参数')
            return APIResponse.bad_request('缺少告警ID或用户信息')
            
        alert = Alert.query.get(alert_id)
        if not alert:
            logger.warning(f'解决告警: 告警{alert_id}不存在')
            return APIResponse.not_found('告警不存在')
            
        # 权限验证
        if role == 'elderly' and alert.user_id != user_id:
            logger.warning(f'解决告警: 用户{user_id}无权解决告警{alert_id}')
            return APIResponse.forbidden('无权解决该告警')
            
        # 标记为已解决
        if not alert.resolved_at:
            alert.resolved_at = lambdadatetime.now(timezone.utc)
            alert.update()
            
        logger.info(f'告警已解决: {alert_id}')
        return APIResponse.success({
            'alert_id': alert.id,
            'resolved_at': alert.resolved_at.isoformat()
        })
    except Exception as e:
        logger.error(f'解决告警失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('解决告警失败')

def get_unresolved_alert_count(user_id, role):
    """获取未解决告警数量"""
    try:
        query = Alert.query.filter_by(resolved_at=None)
        
        # 根据用户角色过滤告警
        if role == 'elderly':
            query = query.filter_by(user_id=user_id)
        elif role != 'admin':
            return APIResponse.forbidden('无权查看告警统计')
            
        count = query.count()
        
        logger.info(f'获取未解决告警数量: 用户{user_id}')
        return APIResponse.success({
            'unresolved_count': count
        })
    except Exception as e:
        logger.error(f'获取未解决告警数量失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取未解决告警数量失败')

def get_alert_statistics(user_id, role, days=7):
    """获取告警统计"""
    try:
        # 计算时间范围
        end_date = lambdadatetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        query = Alert.query.filter(
            Alert.triggered_at.between(start_date, end_date)
        )
        
        # 根据用户角色过滤告警
        if role == 'elderly':
            query = query.filter_by(user_id=user_id)
        elif role != 'admin':
            return APIResponse.forbidden('无权查看告警统计')
            
        # 获取所有告警
        alerts = query.all()
        
        # 计算统计数据
        alert_types = {}
        severity_counts = {1: 0, 2: 0, 3: 0}
        resolved_count = 0
        
        for alert in alerts:
            # 按类型统计
            alert_types[alert.alert_type] = alert_types.get(alert.alert_type, 0) + 1
            
            # 按严重程度统计
            severity_counts[alert.severity] += 1
            
            # 统计已解决数量
            if alert.resolved_at:
                resolved_count += 1
                
        logger.info(f'获取告警统计: 用户{user_id}, 最近{days}天')
        return APIResponse.success({
            'time_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'total_alerts': len(alerts),
            'resolved_alerts': resolved_count,
            'alert_types': alert_types,
            'severity_counts': severity_counts,
            'resolution_rate': round(resolved_count / len(alerts) * 100, 2) if alerts else 0
        })
    except Exception as e:
        logger.error(f'获取告警统计失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取告警统计失败')
