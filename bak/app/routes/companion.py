"""老年陪伴服务系统 - 陪伴者路由"""
from flask import Blueprint, request, url_for
from flask.logging import default_handler
import logging
from flask_jwt_extended import get_jwt_identity, get_jwt
from ..models import Companion, CompanionSkill, ServiceType, Feedback, ServiceOrder
from ..utils.response import APIResponse
from ..utils.auth import login_required, role_required

companion_bp = Blueprint('companion', __name__, url_prefix='/companions')

# 配置日志
logger = logging.getLogger(__name__)
logger.addHandler(default_handler)
logger.setLevel(logging.INFO)

@companion_bp.get('/')
@login_required
def get_companions():
    """获取陪伴者列表"""
    try:
        # 分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # 服务类型过滤
        service_type_id = request.args.get('service_type_id')
        
        # 验证服务类型ID
        if service_type_id and not ServiceType.query.get(service_type_id):
            return APIResponse.bad_request('无效的服务类型ID')
            
        query = Companion.query
        
        # 根据服务类型过滤
        if service_type_id:
            query = query.join(Companion.skills).filter(
                CompanionSkill.service_type_id == service_type_id
            )
        
        companions = query.paginate(page=page, per_page=per_page)
        
        logger.info(f'获取陪伴者列表: 第{page}页')
        return APIResponse.success({
            'companions': [{
                'id': companion.id,
                'certification_id': companion.certification_id,
                'service_count': companion.service_count,
                'avg_rating': companion.avg_rating,
                'skills': [{
                    'service_type_id': skill.service_type_id,
                    'proficiency_level': skill.proficiency_level
                } for skill in companion.skills]
            } for companion in companions.items],
            'total': companions.total,
            'pages': companions.pages,
            'current_page': companions.page
        })
    except Exception as e:
        logger.error(f'获取陪伴者列表失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取陪伴者列表失败')

@companion_bp.get('/<string:companion_id>')
@login_required
def get_companion(companion_id):
    """获取陪伴者详情"""
    try:
        companion = Companion.query.get(companion_id)
        if not companion:
            return APIResponse.not_found('陪伴者不存在')
            
        logger.info(f'获取陪伴者详情: {companion_id}')
        return APIResponse.success({
            'id': companion.id,
            'certification_id': companion.certification_id,
            'service_count': companion.service_count,
            'avg_rating': companion.avg_rating,
            'skills': [{
                'service_type_id': skill.service_type_id,
                'proficiency_level': skill.proficiency_level,
                'service_type_name': skill.service_type.name
            } for skill in companion.skills],
            'recent_feedbacks': [{
                'id': feedback.id,
                'rating': feedback.rating,
                'comment': feedback.comment,
                'created_at': feedback.created_at.isoformat()
            } for feedback in companion.feedbacks.order_by(
                Feedback.created_at.desc()
            ).limit(5).all()]
        })
    except Exception as e:
        logger.error(f'获取陪伴者详情失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取陪伴者详情失败')

@companion_bp.put('/<string:companion_id>')
@login_required
@role_required(['companion', 'admin'])
def update_companion(companion_id):
    """更新陪伴者信息"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        # 陪伴者只能更新自己的信息，管理员可以更新任何陪伴者
        if role == 'companion' and companion_id != user_id:
            return APIResponse.forbidden('无权更新该陪伴者信息')
        
        companion = Companion.query.get(companion_id)
        if not companion:
            return APIResponse.not_found('陪伴者不存在')
            
        data = request.get_json()
        if not data:
            return APIResponse.bad_request('无有效更新数据')
            
        # 更新基本信息
        if 'certification_id' in data:
            companion.certification_id = data['certification_id']
            
        companion.update()
        
        logger.info(f'更新陪伴者信息: {companion_id}')
        return APIResponse.success({
            'id': companion.id,
            'updated_fields': list(data.keys())
        })
    except Exception as e:
        logger.error(f'更新陪伴者信息失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新陪伴者信息失败')

@companion_bp.post('/<string:companion_id>/skills')
@login_required
@role_required(['companion', 'admin'])
def add_companion_skill(companion_id):
    """添加陪伴者技能"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        # 陪伴者只能添加自己的技能，管理员可以添加任何陪伴者技能
        if role == 'companion' and companion_id != user_id:
            return APIResponse.forbidden('无权添加该陪伴者技能')
            
        data = request.get_json()
        service_type_id = data.get('service_type_id')
        proficiency_level = data.get('proficiency_level', 1)
        
        if not service_type_id:
            return APIResponse.bad_request('缺少服务类型ID')
            
        # 验证服务类型是否存在
        if not ServiceType.query.get(service_type_id):
            return APIResponse.not_found('服务类型不存在')
            
        # 检查是否已存在该技能
        existing_skill = CompanionSkill.query.filter_by(
            companion_id=companion_id,
            service_type_id=service_type_id
        ).first()
        
        if existing_skill:
            return APIResponse.conflict('该技能已存在')
            
        # 添加技能
        skill = CompanionSkill.create(
            companion_id=companion_id,
            service_type_id=service_type_id,
            proficiency_level=proficiency_level
        )
        
        logger.info(f'添加陪伴者技能: {companion_id} -> {service_type_id}')
        return APIResponse.created({
            'skill_id': skill.id,
            'companion_id': skill.companion_id,
            'service_type_id': skill.service_type_id,
            'proficiency_level': skill.proficiency_level
        }, location=url_for('companion.get_companion', companion_id=companion_id))
    except Exception as e:
        logger.error(f'添加陪伴者技能失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('添加陪伴者技能失败')

@companion_bp.put('/<string:companion_id>/skills/<int:service_type_id>')
@login_required
@role_required(['companion', 'admin'])
def update_companion_skill(companion_id, service_type_id):
    """更新陪伴者技能"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        # 陪伴者只能更新自己的技能，管理员可以更新任何陪伴者技能
        if role == 'companion' and companion_id != user_id:
            return APIResponse.forbidden('无权更新该陪伴者技能')
            
        data = request.get_json()
        proficiency_level = data.get('proficiency_level')
        
        if proficiency_level is None:
            return APIResponse.bad_request('缺少熟练程度参数')
            
        # 获取技能
        skill = CompanionSkill.query.filter_by(
            companion_id=companion_id,
            service_type_id=service_type_id
        ).first()
        
        if not skill:
            return APIResponse.not_found('技能不存在')
            
        # 更新技能
        skill.proficiency_level = proficiency_level
        skill.update()
        
        logger.info(f'更新陪伴者技能: {companion_id} -> {service_type_id}')
        return APIResponse.success({
            'skill_id': skill.id,
            'proficiency_level': skill.proficiency_level
        })
    except Exception as e:
        logger.error(f'更新陪伴者技能失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新陪伴者技能失败')

@companion_bp.delete('/<string:companion_id>/skills/<int:service_type_id>')
@login_required
@role_required(['companion', 'admin'])
def delete_companion_skill(companion_id, service_type_id):
    """删除陪伴者技能"""
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        # 陪伴者只能删除自己的技能，管理员可以删除任何陪伴者技能
        if role == 'companion' and companion_id != user_id:
            return APIResponse.forbidden('无权删除该陪伴者技能')
            
        # 获取技能
        skill = CompanionSkill.query.filter_by(
            companion_id=companion_id,
            service_type_id=service_type_id
        ).first()
        
        if not skill:
            return APIResponse.not_found('技能不存在')
            
        skill.delete()
        
        logger.info(f'删除陪伴者技能: {companion_id} -> {service_type_id}')
        return APIResponse.success()
    except Exception as e:
        logger.error(f'删除陪伴者技能失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('删除陪伴者技能失败')

@companion_bp.put('/<string:companion_id>/rating')
@login_required
@role_required(['elderly', 'family'])
def update_companion_rating(companion_id):
    """更新陪伴者评分"""
    try:
        data = request.get_json()
        if not data or 'rating' not in data:
            return APIResponse.bad_request('缺少评分参数')
            
        try:
            rating = float(data['rating'])
            if rating < 1 or rating > 5:
                return APIResponse.bad_request('评分必须在1-5之间')
        except ValueError:
            return APIResponse.bad_request('无效的评分格式')
            
        # 检查陪伴者是否存在
        companion = Companion.query.get(companion_id)
        if not companion:
            return APIResponse.not_found('陪伴者不存在')
            
        # 直接更新评分
        success = companion.update_rating(rating)
        if not success:
            return APIResponse.server_error('更新评分失败')
            
        return APIResponse.success({
            'companion_id': companion.id,
            'new_rating': rating,
            'avg_rating': companion.avg_rating
        })
    except Exception as e:
        logger.error(f'更新陪伴者评分失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新陪伴者评分失败')
