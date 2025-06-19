"""老年陪伴服务系统 - 告警路由"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..controllers.alert_controller import (
    get_alerts,
    get_alert_details,
    resolve_alert,
    get_unresolved_alert_count,
    get_alert_statistics
)
from ..utils.response import APIResponse

alert_bp = Blueprint('alert', __name__)

@alert_bp.route('/alerts', methods=['GET'])
@jwt_required()
def list_alerts():
    """获取告警列表"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get('role')
    
    resolved = request.args.get('resolved', type=lambda x: x.lower() == 'true')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    return get_alerts(user_id, role, resolved, page, per_page)

@alert_bp.route('/alerts/<string:alert_id>', methods=['GET'])
@jwt_required()
def alert_details(alert_id):
    """获取告警详情"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get('role')
    
    return get_alert_details(alert_id, user_id, role)

@alert_bp.route('/alerts/<string:alert_id>/resolve', methods=['PUT'])
@jwt_required()
def mark_alert_resolved(alert_id):
    """标记告警为已解决"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get('role')
    
    return resolve_alert(alert_id, user_id, role)

@alert_bp.route('/alerts/stats/unresolved', methods=['GET'])
@jwt_required()
def unresolved_alert_count():
    """获取未解决告警数量"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get('role')
    
    return get_unresolved_alert_count(user_id, role)

@alert_bp.route('/alerts/stats', methods=['GET'])
@jwt_required()
def alert_statistics():
    """获取告警统计"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get('role')
    days = request.args.get('days', 7, type=int)
    
    return get_alert_statistics(user_id, role, days)

def register_routes(ns):
    """注册路由到命名空间"""
    ns.add_resource(list_alerts, '/alerts')
    ns.add_resource(alert_details, '/alerts/<string:alert_id>')
    ns.add_resource(mark_alert_resolved, '/alerts/<string:alert_id>/resolve')
    ns.add_resource(unresolved_alert_count, '/stats/unresolved')
    ns.add_resource(alert_statistics, '/stats')
