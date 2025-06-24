"""健康指标管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import health_metric_ns
from app.services.health_metric_service import HealthMetricService
from app.schemas.health_metric_schema import (
    HealthMetricCreateRequest,
    HealthMetricUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
health_metric_model = health_metric_ns.model('HealthMetric', {
    'id': fields.Integer(description='健康指标ID'),
    'user_id': fields.Integer(required=True, description='用户ID'),
    'device_id': fields.Integer(required=True, description='设备ID'),
    'heart_rate': fields.Integer(description='心率'),
    'systolic_pressure': fields.Integer(description='收缩压'),
    'diastolic_pressure': fields.Integer(description='舒张压'),
    'fall_detected': fields.Boolean(description='是否发生跌倒'),
    'recorded_at': fields.DateTime(description='记录时间')
})

@health_metric_ns.route('')
class HealthMetricList(Resource):
    @health_metric_ns.doc(security='Bearer Auth')
    @health_metric_ns.response(200, '成功获取健康指标列表')
    @health_metric_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有健康指标列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = HealthMetricService(db)
        return service.get_all_health_metrics()

    @health_metric_ns.doc(security='Bearer Auth')
    @health_metric_ns.expect(health_metric_model, validate=True)
    @health_metric_ns.response(201, '健康指标创建成功')
    @health_metric_ns.response(400, '验证错误')
    @health_metric_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新健康指标记录"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = HealthMetricService(db)
        data = HealthMetricCreateRequest(**api.payload)
        return service.create_health_metric(data)

@health_metric_ns.route('/&lt;string:health_metric_uuid&gt;')
@health_metric_ns.param('health_metric_uuid', '健康指标UUID')
class HealthMetricDetail(Resource):
    @health_metric_ns.doc(security='Bearer Auth')
    @health_metric_ns.response(200, '成功获取健康指标详情')
    @health_metric_ns.response(404, '健康指标不存在')
    @health_metric_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, health_metric_uuid):
        """根据UUID获取健康指标详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = HealthMetricService(db)
        return service.get_health_metric_by_uuid(health_metric_uuid)

    @health_metric_ns.doc(security='Bearer Auth')
    @health_metric_ns.expect(health_metric_model, validate=True)
    @health_metric_ns.response(200, '健康指标更新成功')
    @health_metric_ns.response(400, '验证错误')
    @health_metric_ns.response(404, '健康指标不存在')
    @health_metric_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, health_metric_uuid):
        """更新健康指标信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = HealthMetricService(db)
        data = HealthMetricUpdateRequest(**api.payload)
        return service.update_health_metric(health_metric_uuid, data)

    @health_metric_ns.doc(security='Bearer Auth')
    @health_metric_ns.response(204, '健康指标删除成功')
    @health_metric_ns.response(404, '健康指标不存在')
    @health_metric_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, health_metric_uuid):
        """删除健康指标"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = HealthMetricService(db)
        return service.delete_health_metric(health_metric_uuid)
