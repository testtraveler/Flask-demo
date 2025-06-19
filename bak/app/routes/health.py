"""老年陪伴服务系统 - 健康数据路由"""
from flask import Blueprint, request, url_for
from flask.logging import default_handler
from flask_jwt_extended import get_jwt_identity, get_jwt
import logging
from datetime import datetime, timedelta
from ..models import HealthMetric, Device, User, Alert
from ..utils.response import APIResponse
from ..utils.auth import login_required, role_required

health_bp = Blueprint('health', __name__, url_prefix='/health')

# 配置日志
logger = logging.getLogger(__name__)
logger.addHandler(default_handler)
logger.setLevel(logging.INFO)

@health_bp.post('/metrics')
@login_required
@role_required(['elderly', 'device'])
def submit_health_metric():
    """提交健康数据"""
    try:
        data = request.get_json()
        user_id = get_jwt_identity()
        device_id = data.get('device_id')
        heart_rate = data.get('heart_rate')
        blood_pressure = data.get('blood_pressure')
        fall_detected = data.get('fall_detected', False)
        
        # 验证设备是否属于当前用户
        if device_id:
            device = Device.query.get(device_id)
            if not device or device.user_id != user_id:
                return APIResponse.forbidden('设备不属于当前用户')
        
        # 创建健康记录
        metric = HealthMetric.create(
            user_id=user_id,
            device_id=device_id,
            heart_rate=heart_rate,
            blood_pressure=blood_pressure,
            fall_detected=fall_detected
        )
        
        # 检查是否需要生成告警
        check_health_alerts(metric)
        
        logger.info(f'提交健康数据: 用户{user_id}, 设备{device_id}')
        return APIResponse.created({
            'metric_id': metric.id,
            'recorded_at': metric.recorded_at.isoformat()
        }, location=url_for('health.get_metric', metric_id=metric.id))
    except Exception as e:
        logger.error(f'提交健康数据失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('提交健康数据失败')

@health_bp.get('/metrics')
@login_required
@role_required(['elderly', 'family', 'admin'])
def get_health_metrics():
    """获取健康数据历史"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        target_user_id = request.args.get('user_id', user_id)
        
        # 权限验证
        if role == 'family':
            # 家属只能查看自己关联的老人数据
            # 这里需要实现家属-老人关联关系验证
            pass
        elif role == 'elderly' and target_user_id != user_id:
            return APIResponse.forbidden('无权查看其他用户的健康数据')
            
        # 时间范围过滤
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')
        
        query = HealthMetric.query.filter_by(user_id=target_user_id)
        
        if start_time:
            try:
                start_time = datetime.fromisoformat(start_time)
                query = query.filter(HealthMetric.recorded_at >= start_time)
            except ValueError:
                return APIResponse.bad_request('无效的开始时间格式')
        
        if end_time:
            try:
                end_time = datetime.fromisoformat(end_time)
                query = query.filter(HealthMetric.recorded_at <= end_time)
            except ValueError:
                return APIResponse.bad_request('无效的结束时间格式')
        
        # 分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        metrics = query.order_by(
            HealthMetric.recorded_at.desc()
        ).paginate(page=page, per_page=per_page)
        
        logger.info(f'获取健康数据历史: 用户{target_user_id}, 第{page}页')
        return APIResponse.success({
            'metrics': [{
                'id': metric.id,
                'user_id': metric.user_id,
                'device_id': metric.device_id,
                'heart_rate': metric.heart_rate,
                'blood_pressure': metric.blood_pressure,
                'fall_detected': metric.fall_detected,
                'recorded_at': metric.recorded_at.isoformat()
            } for metric in metrics.items],
            'total': metrics.total,
            'pages': metrics.pages,
            'current_page': metrics.page
        })
    except Exception as e:
        logger.error(f'获取健康数据历史失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康数据历史失败')

@health_bp.get('/metrics/<int:metric_id>')
@login_required
@role_required(['elderly', 'family', 'admin'])
def get_metric(metric_id):
    """获取特定健康数据记录"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        metric = HealthMetric.query.get(metric_id)
        if not metric:
            return APIResponse.not_found('健康记录不存在')
            
        # 权限验证
        if role == 'elderly' and metric.user_id != user_id:
            return APIResponse.forbidden('无权查看该健康记录')
        elif role == 'family':
            # 家属只能查看自己关联的老人数据
            # 这里需要实现家属-老人关联关系验证
            pass
            
        logger.info(f'获取健康数据记录: {metric_id}')
        return APIResponse.success({
            'id': metric.id,
            'user_id': metric.user_id,
            'device_id': metric.device_id,
            'heart_rate': metric.heart_rate,
            'blood_pressure': metric.blood_pressure,
            'fall_detected': metric.fall_detected,
            'recorded_at': metric.recorded_at.isoformat()
        })
    except Exception as e:
        logger.error(f'获取健康数据记录失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康数据记录失败')

@health_bp.get('/stats')
@login_required
@role_required(['elderly', 'family', 'admin'])
def get_health_stats():
    """获取健康数据统计"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        target_user_id = request.args.get('user_id', user_id)
        
        # 权限验证
        if role == 'family':
            # 家属只能查看自己关联的老人数据
            # 这里需要实现家属-老人关联关系验证
            pass
        elif role == 'elderly' and target_user_id != user_id:
            return APIResponse.forbidden('无权查看其他用户的健康数据')
            
        # 时间范围（默认最近7天）
        end_time = lambdadatetime.now(timezone.utc)
        start_time = end_time - timedelta(days=7)
        
        # 获取心率统计
        heart_rate_metrics = HealthMetric.query.filter(
            HealthMetric.user_id == target_user_id,
            HealthMetric.recorded_at >= start_time,
            HealthMetric.recorded_at <= end_time,
            HealthMetric.heart_rate.isnot(None)
        ).all()
        
        # 获取血压统计
        blood_pressure_metrics = HealthMetric.query.filter(
            HealthMetric.user_id == target_user_id,
            HealthMetric.recorded_at >= start_time,
            HealthMetric.recorded_at <= end_time,
            HealthMetric.blood_pressure.isnot(None)
        ).all()
        
        # 跌倒检测统计
        fall_count = HealthMetric.query.filter(
            HealthMetric.user_id == target_user_id,
            HealthMetric.recorded_at >= start_time,
            HealthMetric.recorded_at <= end_time,
            HealthMetric.fall_detected == True
        ).count()
        
        logger.info(f'获取健康数据统计: 用户{target_user_id}')
        return APIResponse.success({
            'heart_rate_stats': {
                'count': len(heart_rate_metrics),
                'avg': sum(m.heart_rate for m in heart_rate_metrics) / len(heart_rate_metrics) if heart_rate_metrics else 0,
                'min': min(m.heart_rate for m in heart_rate_metrics) if heart_rate_metrics else 0,
                'max': max(m.heart_rate for m in heart_rate_metrics) if heart_rate_metrics else 0
            },
            'blood_pressure_stats': {
                'count': len(blood_pressure_metrics),
                'avg_systolic': sum(int(m.blood_pressure.split('/')[0]) for m in blood_pressure_metrics) / len(blood_pressure_metrics) if blood_pressure_metrics else 0,
                'avg_diastolic': sum(int(m.blood_pressure.split('/')[1]) for m in blood_pressure_metrics) / len(blood_pressure_metrics) if blood_pressure_metrics else 0
            },
            'fall_detection_stats': {
                'count': fall_count
            }
        })
    except Exception as e:
        logger.error(f'获取健康数据统计失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康数据统计失败')

@health_bp.get('/alerts')
@login_required
@role_required(['elderly', 'family', 'admin'])
def get_health_alerts():
    """获取健康告警"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        target_user_id = request.args.get('user_id', user_id)
        
        # 权限验证
        if role == 'family':
            # 家属只能查看自己关联的老人数据
            # 这里需要实现家属-老人关联关系验证
            pass
        elif role == 'elderly' and target_user_id != user_id:
            return APIResponse.forbidden('无权查看其他用户的健康告警')
            
        # 分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        alerts = Alert.query.filter(
            Alert.user_id == target_user_id
        ).order_by(
            Alert.created_at.desc()
        ).paginate(page=page, per_page=per_page)
        
        logger.info(f'获取健康告警: 用户{target_user_id}, 第{page}页')
        return APIResponse.success({
            'alerts': [{
                'id': alert.id,
                'type': alert.alert_type,
                'message': alert.message,
                'severity': alert.severity,
                'resolved': alert.resolved,
                'created_at': alert.created_at.isoformat(),
                'resolved_at': alert.resolved_at.isoformat() if alert.resolved_at else None
            } for alert in alerts.items],
            'total': alerts.total,
            'pages': alerts.pages,
            'current_page': alerts.page
        })
    except Exception as e:
        logger.error(f'获取健康告警失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康告警失败')

def check_health_alerts(metric):
    """检查健康数据并生成告警"""
    try:
        # 心率异常检测
        if metric.heart_rate and (metric.heart_rate < 50 or metric.heart_rate > 120):
            Alert.create(
                user_id=metric.user_id,
                alert_type='heart_rate_abnormal',
                message=f'心率异常: {metric.heart_rate}bpm',
                severity='high' if metric.heart_rate < 40 or metric.heart_rate > 140 else 'medium'
            )
        
        # 血压异常检测
        if metric.blood_pressure:
            systolic, diastolic = map(int, metric.blood_pressure.split('/'))
            if systolic > 140 or diastolic > 90:
                Alert.create(
                    user_id=metric.user_id,
                    alert_type='blood_pressure_high',
                    message=f'血压偏高: {metric.blood_pressure}mmHg',
                    severity='high' if systolic > 180 or diastolic > 120 else 'medium'
                )
            elif systolic < 90 or diastolic < 60:
                Alert.create(
                    user_id=metric.user_id,
                    alert_type='blood_pressure_low',
                    message=f'血压偏低: {metric.blood_pressure}mmHg',
                    severity='high' if systolic < 70 or diastolic < 50 else 'medium'
                )
        
        # 跌倒检测
        if metric.fall_detected:
            Alert.create(
                user_id=metric.user_id,
                alert_type='fall_detected',
                message='检测到跌倒事件',
                severity='critical'
            )
    except Exception as e:
        logger.error(f'生成健康告警失败: {str(e)}', exc_info=True)
