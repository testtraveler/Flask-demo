"""老年陪伴服务系统 - 健康数据控制器"""
import logging
from datetime import datetime, timedelta
from ..models.health import HealthMetric
from ..models.device import Device
from ..models.user import User
from ..models.alert import Alert
from ..utils.response import APIResponse
from ..utils.auth import role_required

logger = logging.getLogger(__name__)

def submit_health_data(user_id, device_id, heart_rate=None, blood_pressure=None, fall_detected=False):
    """提交健康数据"""
    try:
        # 验证输入参数
        if not user_id or not device_id:
            logger.warning('提交健康数据: 缺少必要参数')
            return APIResponse.bad_request('缺少用户ID或设备ID')

        # 验证用户和设备
        user = User.query.get(user_id)
        if not user:
            logger.warning(f'提交健康数据: 用户{user_id}不存在')
            return APIResponse.not_found('用户不存在')
            
        device = Device.query.get(device_id)
        if not device:
            logger.warning(f'提交健康数据: 设备{device_id}不存在')
            return APIResponse.bad_request('无效的设备ID')
            
        if device.user_id != user_id:
            logger.warning(f'提交健康数据: 设备{device_id}不属于用户{user_id}')
            return APIResponse.bad_request('设备不属于该用户')
            
        # 创建健康记录
        health_data = HealthMetric.create(
            user_id=user_id,
            device_id=device_id,
            heart_rate=heart_rate,
            blood_pressure=blood_pressure,
            fall_detected=fall_detected
        )
        
        # 检查异常数据并生成告警
        check_health_anomalies(health_data)
        
        logger.info(f'提交健康数据成功: 用户{user_id}, 设备{device_id}')
        return APIResponse.created({
            'record_id': health_data.id,
            'recorded_at': health_data.recorded_at.isoformat()
        })
    except Exception as e:
        logger.error(f'提交健康数据失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('提交健康数据失败')

def get_health_history(user_id, days=7, page=1, per_page=10):
    """获取健康数据历史"""
    try:
        # 计算时间范围
        end_date = lambdadatetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        # 查询健康数据
        health_data = HealthMetric.query.filter(
            HealthMetric.user_id == user_id,
            HealthMetric.recorded_at.between(start_date, end_date)
        ).order_by(
            HealthMetric.recorded_at.desc()
        ).paginate(page=page, per_page=per_page)
        
        logger.info(f'获取健康数据历史: 用户{user_id}, 最近{days}天')
        return APIResponse.success({
            'health_data': [{
                'id': record.id,
                'heart_rate': record.heart_rate,
                'blood_pressure': record.blood_pressure,
                'fall_detected': record.fall_detected,
                'recorded_at': record.recorded_at.isoformat()
            } for record in health_data.items],
            'total': health_data.total,
            'pages': health_data.pages,
            'current_page': health_data.page
        })
    except Exception as e:
        logger.error(f'获取健康数据历史失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康数据历史失败')

def get_health_record(record_id, user_id):
    """获取特定健康数据记录"""
    try:
        record = HealthMetric.query.get(record_id)
        if not record or record.user_id != user_id:
            return APIResponse.not_found('健康记录不存在')
            
        logger.info(f'获取健康记录: {record_id}')
        return APIResponse.success({
            'id': record.id,
            'heart_rate': record.heart_rate,
            'blood_pressure': record.blood_pressure,
            'fall_detected': record.fall_detected,
            'recorded_at': record.recorded_at.isoformat(),
            'device': {
                'id': record.device.id,
                'type': record.device.device_type
            }
        })
    except Exception as e:
        logger.error(f'获取健康记录失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康记录失败')

def get_health_statistics(user_id, days=7):
    """获取健康数据统计"""
    try:
        if not user_id:
            logger.warning('获取健康统计: 缺少用户ID')
            return APIResponse.bad_request('缺少用户ID')
            
        if days <= 0 or days > 365:
            logger.warning(f'获取健康统计: 无效的天数{days}')
            return APIResponse.bad_request('天数范围应为1-365')
            
        # 计算时间范围
        end_date = lambdadatetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        # 查询健康数据
        records = HealthMetric.query.filter(
            HealthMetric.user_id == user_id,
            HealthMetric.recorded_at.between(start_date, end_date)
        ).all()
        
        if not records:
            logger.info(f'获取健康统计: 用户{user_id}没有健康数据记录')
            return APIResponse.success({
                'message': '没有找到健康数据记录',
                'time_range': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat()
                }
            })
            
        # 计算统计数据
        heart_rates = [r.heart_rate for r in records if r.heart_rate is not None]
        avg_heart_rate = sum(heart_rates) / len(heart_rates) if heart_rates else None
        
        fall_count = sum(1 for r in records if r.fall_detected)
        
        logger.info(f'获取健康统计数据: 用户{user_id}, 最近{days}天')
        return APIResponse.success({
            'time_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'record_count': len(records),
            'average_heart_rate': avg_heart_rate,
            'fall_detected_count': fall_count,
            'latest_record': {
                'heart_rate': records[0].heart_rate,
                'blood_pressure': records[0].blood_pressure,
                'recorded_at': records[0].recorded_at.isoformat()
            }
        })
    except Exception as e:
        logger.error(f'获取健康统计数据失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取健康统计数据失败')

def check_health_anomalies(health_record):
    """检查健康数据异常并生成告警"""
    try:
        # 检查心率异常
        if health_record.heart_rate and (health_record.heart_rate < 50 or health_record.heart_rate > 120):
            Alert.create(
                user_id=health_record.user_id,
                alert_type='health',
                message=f'异常心率检测: {health_record.heart_rate}bpm',
                severity=2 if 40 <= health_record.heart_rate <= 150 else 3
            )
            
        # 检查血压异常
        if health_record.blood_pressure:
            systolic, diastolic = map(int, health_record.blood_pressure.split('/'))
            if systolic > 140 or diastolic > 90:
                Alert.create(
                    user_id=health_record.user_id,
                    alert_type='health',
                    message=f'高血压检测: {health_record.blood_pressure}',
                    severity=2
                )
                
        # 检查跌倒检测
        if health_record.fall_detected:
            Alert.create(
                user_id=health_record.user_id,
                alert_type='health',
                message='检测到跌倒事件',
                severity=3
            )
            
        logger.info(f'健康数据异常检查完成: 记录{health_record.id}')
    except Exception as e:
        logger.error(f'健康数据异常检查失败: {str(e)}', exc_info=True)
