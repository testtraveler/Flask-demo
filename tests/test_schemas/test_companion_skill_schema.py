# tests/test_schemas/test_companion_skill_schema.py

import unittest
import sys
import os
from uuid import uuid4, UUID

# 修复模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.insert(0, project_root)

# 导入需要测试的模型
try:
    from app.schemas.companion_skill_schema import (
        CompanionSkillBase,
        CompanionSkillCreateRequest,
        CompanionSkillUpdateRequest,
        CompanionSkillResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入companion_skill_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestCompanionSkillSchema(unittest.TestCase):
    """陪伴者技能模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_companion_id = 1
        self.valid_service_type_id = 1
        self.valid_proficiency_level = 'Skilled'
        
        # 无效测试数据
        self.invalid_companion_id = 0
        self.invalid_service_type_id = 0
        self.invalid_proficiency_level = 'InvalidLevel'

    def test_companion_skill_base_model(self):
        """测试陪伴者技能基础模型"""
        skill_obj = CompanionSkillBase(
            uuid=self.valid_uuid,
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        
        self.assertEqual(skill_obj.uuid, self.valid_uuid)
        self.assertEqual(skill_obj.companion_id, self.valid_companion_id)
        self.assertEqual(skill_obj.service_type_id, self.valid_service_type_id)
        self.assertEqual(skill_obj.proficiency_level, self.valid_proficiency_level)

    def test_companion_skill_create_request(self):
        """测试创建陪伴者技能请求模型"""
        create_req = CompanionSkillCreateRequest(
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        
        self.assertEqual(create_req.companion_id, self.valid_companion_id)
        self.assertEqual(create_req.service_type_id, self.valid_service_type_id)
        self.assertEqual(create_req.proficiency_level, self.valid_proficiency_level)

    def test_companion_skill_update_request(self):
        """测试更新陪伴者技能请求模型"""
        update_req = CompanionSkillUpdateRequest(
            proficiency_level=self.valid_proficiency_level
        )
        
        self.assertEqual(update_req.proficiency_level, self.valid_proficiency_level)

    def test_companion_skill_response_model(self):
        """测试陪伴者技能响应模型"""
        response = CompanionSkillResponse(
            uuid=self.valid_uuid,
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.companion_id, self.valid_companion_id)
        self.assertEqual(response.service_type_id, self.valid_service_type_id)
        self.assertEqual(response.proficiency_level, self.valid_proficiency_level)

    def test_companion_skill_validation_valid_data(self):
        """测试有效陪伴者技能数据验证"""
        # 测试基础模型
        valid_base = CompanionSkillBase(
            uuid=self.valid_uuid,
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        
        # 测试创建请求模型
        valid_create = CompanionSkillCreateRequest(
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        
        # 测试更新请求模型
        valid_update = CompanionSkillUpdateRequest(
            proficiency_level=self.valid_proficiency_level
        )
        
        # 测试响应模型
        valid_response = CompanionSkillResponse(
            uuid=self.valid_uuid,
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, CompanionSkillBase)
        self.assertIsInstance(valid_create, CompanionSkillCreateRequest)
        self.assertIsInstance(valid_update, CompanionSkillUpdateRequest)
        self.assertIsInstance(valid_response, CompanionSkillResponse)

    def test_companion_skill_validation_invalid_companion_id(self):
        """测试无效陪伴者ID验证"""
        # 陪伴者ID必须大于0
        with self.assertRaises(ValueError):
            CompanionSkillBase(
                uuid=self.valid_uuid,
                companion_id=self.invalid_companion_id,
                service_type_id=self.valid_service_type_id,
                proficiency_level=self.valid_proficiency_level
            )
        
        with self.assertRaises(ValueError):
            CompanionSkillCreateRequest(
                companion_id=self.invalid_companion_id,
                service_type_id=self.valid_service_type_id,
                proficiency_level=self.valid_proficiency_level
            )

    def test_companion_skill_validation_invalid_service_type_id(self):
        """测试无效服务类型ID验证"""
        # 服务类型ID必须大于0
        with self.assertRaises(ValueError):
            CompanionSkillBase(
                uuid=self.valid_uuid,
                companion_id=self.valid_companion_id,
                service_type_id=self.invalid_service_type_id,
                proficiency_level=self.valid_proficiency_level
            )
        
        with self.assertRaises(ValueError):
            CompanionSkillCreateRequest(
                companion_id=self.valid_companion_id,
                service_type_id=self.invalid_service_type_id,
                proficiency_level=self.valid_proficiency_level
            )

    def test_companion_skill_validation_invalid_proficiency_level(self):
        """测试无效熟练度等级验证"""
        # 熟练度等级必须是预定义的枚举值
        with self.assertRaises(ValueError):
            CompanionSkillBase(
                uuid=self.valid_uuid,
                companion_id=self.valid_companion_id,
                service_type_id=self.valid_service_type_id,
                proficiency_level=self.invalid_proficiency_level
            )
        
        with self.assertRaises(ValueError):
            CompanionSkillCreateRequest(
                companion_id=self.valid_companion_id,
                service_type_id=self.valid_service_type_id,
                proficiency_level=self.invalid_proficiency_level
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            CompanionSkillUpdateRequest(
                proficiency_level=self.invalid_proficiency_level
            )

    def test_companion_skill_response_uuid_conversion(self):
        """测试陪伴者技能响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = CompanionSkillResponse(
            uuid=self.valid_uuid,
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = CompanionSkillResponse(
            uuid=self.valid_uuid_str,
            companion_id=self.valid_companion_id,
            service_type_id=self.valid_service_type_id,
            proficiency_level=self.valid_proficiency_level
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_companion_skill_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供熟练度等级
        update_req_level_only = CompanionSkillUpdateRequest(
            proficiency_level=self.valid_proficiency_level
        )
        self.assertEqual(update_req_level_only.proficiency_level, self.valid_proficiency_level)
        
        # 不提供熟练度等级(设置为None)
        update_req_none = CompanionSkillUpdateRequest(
            proficiency_level=None
        )
        self.assertIsNone(update_req_none.proficiency_level)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()