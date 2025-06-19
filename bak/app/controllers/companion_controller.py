"""老年陪伴服务系统 - 陪伴者控制器"""
import logging
from ..models.companion import Companion
from ..models.companion_skill import CompanionSkill
from ..models.service_type import ServiceType
from ..models.feedback import Feedback
from ..models.order import ServiceOrder
from ..utils.response import APIResponse
from ..utils.auth import role_required

logger = logging.getLogger(__name__)

def get_companions(page=1, per_page=10, service_type_id=None):
    """获取陪伴者列表"""
    try:
        if page <= 0 or per_page <= 0:
            logger.warning(f'获取陪伴者列表: 无效的分页参数 page={page}, per_page={per_page}')
            return APIResponse.bad_request('分页参数必须大于0')
            
        query = Companion.query
        
        # 根据服务类型过滤
        if service_type_id:
            if not ServiceType.query.get(service_type_id):
                logger.warning(f'获取陪伴者列表: 服务类型{service_type_id}不存在')
                return APIResponse.bad_request('服务类型不存在')
                
            query = query.join(Companion.skills).filter(
                CompanionSkill.service_type_id == service_type_id
            )
            
        companions = query.paginate(page=page, per_page=per_page)
        
        logger.info(f'获取陪伴者列表: 第{page}页')
        return APIResponse.success({
            'companions': [{
                'user_id': companion.user_id,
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

def get_companion_details(companion_id):
    """获取陪伴者详情"""
    try:
        companion = Companion.query.get(companion_id)
        if not companion:
            return APIResponse.not_found('陪伴者不存在')
            
        logger.info(f'获取陪伴者详情: {companion_id}')
        return APIResponse.success({
            'user_id': companion.user_id,
            'certification_id': companion.certification_id,
            'service_count': companion.service_count,
            'avg_rating': companion.avg_rating,
            'skills': [{
                'service_type_id': skill.service_type_id,
                'proficiency_level': skill.proficiency_level,
                'service_name': skill.service_type.name
            } for skill in companion.skills],
            'feedbacks': [{
                'order_id': feedback.order_id,
                'rating': feedback.rating,
                'comment': feedback.comment,
                'created_at': feedback.created_at.isoformat()
            } for feedback in Feedback.query.join(
                ServiceOrder, Feedback.order_id == ServiceOrder.id
            ).filter(
                ServiceOrder.companion_id == companion_id
            ).all()]
        })
    except Exception as e:
        logger.error(f'获取陪伴者详情失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取陪伴者详情失败')

def update_companion_info(companion_id, certification_id=None):
    """更新陪伴者信息"""
    try:
        if not companion_id:
            logger.warning('更新陪伴者信息: 缺少陪伴者ID')
            return APIResponse.bad_request('缺少陪伴者ID')
            
        companion = Companion.query.get(companion_id)
        if not companion:
            logger.warning(f'更新陪伴者信息: 陪伴者{companion_id}不存在')
            return APIResponse.not_found('陪伴者不存在')
            
        if certification_id and len(certification_id) > 50:
            logger.warning(f'更新陪伴者信息: 证书ID过长')
            return APIResponse.bad_request('证书ID长度不能超过50')
            
        # 更新证书ID
        if certification_id is not None:
            companion.certification_id = certification_id
            
        companion.update()
        
        logger.info(f'更新陪伴者信息: {companion_id}')
        return APIResponse.success({
            'user_id': companion.user_id,
            'certification_id': companion.certification_id
        })
    except Exception as e:
        logger.error(f'更新陪伴者信息失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新陪伴者信息失败')

def add_companion_skill(companion_id, service_type_id, proficiency_level=1):
    """添加陪伴者技能"""
    try:
        # 验证陪伴者
        companion = Companion.query.get(companion_id)
        if not companion:
            return APIResponse.not_found('陪伴者不存在')
            
        # 验证服务类型
        service_type = ServiceType.query.get(service_type_id)
        if not service_type:
            return APIResponse.bad_request('服务类型不存在')
            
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
            'companion_id': skill.companion_id,
            'service_type_id': skill.service_type_id,
            'proficiency_level': skill.proficiency_level
        })
    except Exception as e:
        logger.error(f'添加陪伴者技能失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('添加陪伴者技能失败')

def update_companion_skill(companion_id, service_type_id, proficiency_level):
    """更新陪伴者技能"""
    try:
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
            'companion_id': skill.companion_id,
            'service_type_id': skill.service_type_id,
            'new_proficiency_level': skill.proficiency_level
        })
    except Exception as e:
        logger.error(f'更新陪伴者技能失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新陪伴者技能失败')

def remove_companion_skill(companion_id, service_type_id):
    """删除陪伴者技能"""
    try:
        # 获取技能
        skill = CompanionSkill.query.filter_by(
            companion_id=companion_id,
            service_type_id=service_type_id
        ).first()
        
        if not skill:
            logger.warning(f'技能不存在: companion_id={companion_id}, service_type_id={service_type_id}')
            return APIResponse.not_found('技能不存在')
            
        skill.delete()
        
        logger.info(f'成功删除陪伴者技能: companion_id={companion_id}, service_type_id={service_type_id}')
        return APIResponse.success()
    except Exception as e:
        logger.error(f'删除陪伴者技能失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('删除陪伴者技能失败')

def update_companion_rating(companion_id, rating):
    """更新陪伴者评分"""
    logger.info(f'开始更新陪伴者评分: companion_id={companion_id}, rating={rating}')
    try:
        companion = Companion.query.get(companion_id)
        if not companion:
            logger.warning(f'陪伴者不存在: companion_id={companion_id}')
            return APIResponse.not_found('陪伴者不存在')
            
        # 计算新平均评分
        new_rating = (companion.avg_rating * companion.service_count + rating) / (companion.service_count + 1)
        
        # 更新评分和服务次数
        companion.avg_rating = round(new_rating, 2)
        companion.service_count += 1
        companion.update()
        
        logger.info(f'成功更新陪伴者评分: companion_id={companion_id}, 新评分={companion.avg_rating}, 服务次数={companion.service_count}')
        return APIResponse.success({
            'avg_rating': companion.avg_rating,
            'service_count': companion.service_count
        })
    except Exception as e:
        logger.error(f'更新陪伴者评分失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新评分失败')
