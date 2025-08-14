# tests/test_schemas/test_companion_schema.py

import unittest
import sys
import os
from uuid import uuid4, UUID
from datetime import datetime, timedelta
from decimal import Decimal

# 修复模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.insert(0, project_root)

# 导入需要测试的模型
try:
    from app.schemas.companion_schema import (
        CompanionBase,
        CompanionCreateRequest,
        CompanionUpdateRequest,
        CompanionResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入companion_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestCompanionSchema(unittest.TestCase):
    """陪伴者模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_user_id = 1
        self.valid_certification_id = 1
        self.valid_service_count = 10
        self.valid_avg_rating = Decimal('4.5')
        self.valid_registered_at = datetime.now()
        
        # 边界值测试数据
        self.min_certification_id = 1
        self.min_service_count = 0
        self.min_avg_rating = Decimal('0.00')
        self.max_avg_rating = Decimal('5.00')
        
        # 无效测试数据
        self.invalid_user_id = 0
        self.invalid_certification_id = 0
        self.invalid_service_count_negative = -1
        self.invalid_avg_rating_negative = Decimal('-0.1')
        self.invalid_avg_rating_too_high = Decimal('5.1')

    def test_companion_base_model(self):
        """测试陪伴者基础模型"""
        companion_obj = CompanionBase(
            id=1,
            uuid=self.valid_uuid,
            certification_id=self.valid_certification_id,
            service_count=self.valid_service_count,
            avg_rating=self.valid_avg_rating,
            registered_at=self.valid_registered_at
        )
        
        self.assertEqual(companion_obj.id, 1)
        self.assertEqual(companion_obj.uuid, self.valid_uuid)
        self.assertEqual(companion_obj.certification_id, self.valid_certification_id)
        self.assertEqual(companion_obj.service_count, self.valid_service_count)
        self.assertEqual(companion_obj.avg_rating, self.valid_avg_rating)
        self.assertEqual(companion_obj.registered_at, self.valid_registered_at)

    def test_companion_create_request(self):
        """测试创建陪伴者请求模型"""
        # 不提供registered_at，应该为None(因为字段定义中明确设置了default=None)
        create_req = CompanionCreateRequest(
            user_id=self.valid_user_id,
            certification_id=self.valid_certification_id
        )
        
        self.assertEqual(create_req.user_id, self.valid_user_id)
        self.assertEqual(create_req.certification_id, self.valid_certification_id)
        self.assertIsNone(create_req.registered_at)  # 修改为期望None

        # 提供registered_at
        registered_at = datetime.now()
        create_req_with_time = CompanionCreateRequest(
            user_id=self.valid_user_id,
            certification_id=self.valid_certification_id,
            registered_at=registered_at
        )
        self.assertEqual(create_req_with_time.registered_at, registered_at)

    def test_companion_update_request(self):
        """测试更新陪伴者请求模型"""
        update_req = CompanionUpdateRequest(
            certification_id=self.valid_certification_id
        )
        
        self.assertEqual(update_req.certification_id, self.valid_certification_id)

    def test_companion_response_model(self):
        """测试陪伴者响应模型"""
        response = CompanionResponse(
            id=1,
            uuid=self.valid_uuid,
            certification_id=self.valid_certification_id,
            service_count=self.valid_service_count,
            avg_rating=self.valid_avg_rating,
            registered_at=self.valid_registered_at
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.certification_id, self.valid_certification_id)
        self.assertEqual(response.service_count, self.valid_service_count)
        self.assertEqual(response.avg_rating, self.valid_avg_rating)
        self.assertEqual(response.registered_at, self.valid_registered_at)

    def test_companion_validation_valid_data(self):
        """测试有效陪伴者数据验证"""
        # 测试基础模型
        valid_base = CompanionBase(
            id=1,
            uuid=self.valid_uuid,
            certification_id=self.valid_certification_id,
            service_count=self.valid_service_count,
            avg_rating=self.valid_avg_rating,
            registered_at=self.valid_registered_at
        )
        
        # 测试创建请求模型
        valid_create = CompanionCreateRequest(
            user_id=self.valid_user_id,
            certification_id=self.valid_certification_id
        )
        
        # 测试更新请求模型
        valid_update = CompanionUpdateRequest(
            certification_id=self.valid_certification_id
        )
        
        # 测试响应模型
        valid_response = CompanionResponse(
            id=1,
            uuid=self.valid_uuid,
            certification_id=self.valid_certification_id,
            service_count=self.valid_service_count,
            avg_rating=self.valid_avg_rating,
            registered_at=self.valid_registered_at
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, CompanionBase)
        self.assertIsInstance(valid_create, CompanionCreateRequest)
        self.assertIsInstance(valid_update, CompanionUpdateRequest)
        self.assertIsInstance(valid_response, CompanionResponse)

    def test_companion_validation_invalid_user_id(self):
        """测试无效用户ID验证"""
        # 用户ID必须大于0 (只在CompanionCreateRequest中验证)
        with self.assertRaises(ValueError):
            CompanionCreateRequest(
                user_id=self.invalid_user_id,
                certification_id=self.valid_certification_id
            )

    def test_companion_validation_invalid_certification_id(self):
        """测试无效认证ID验证"""
        # 认证ID必须大于0 (在CompanionBase和CompanionCreateRequest中验证)
        with self.assertRaises(ValueError):
            CompanionBase(
                id=1,
                uuid=self.valid_uuid,
                certification_id=self.invalid_certification_id,
                service_count=self.valid_service_count,
                avg_rating=self.valid_avg_rating,
                registered_at=self.valid_registered_at
            )
        
        with self.assertRaises(ValueError):
            CompanionCreateRequest(
                user_id=self.valid_user_id,
                certification_id=self.invalid_certification_id
            )

    def test_companion_validation_invalid_service_count(self):
        """测试无效服务次数验证"""
        # 服务次数必须大于等于0 (只在CompanionBase中验证)
        with self.assertRaises(ValueError):
            CompanionBase(
                id=1,
                uuid=self.valid_uuid,
                certification_id=self.valid_certification_id,
                service_count=self.invalid_service_count_negative,
                avg_rating=self.valid_avg_rating,
                registered_at=self.valid_registered_at
            )

    def test_companion_validation_invalid_avg_rating(self):
        """测试无效平均评分验证"""
        # 平均评分必须在0-5之间 (只在CompanionBase中验证)
        with self.assertRaises(ValueError):
            CompanionBase(
                id=1,
                uuid=self.valid_uuid,
                certification_id=self.valid_certification_id,
                service_count=self.valid_service_count,
                avg_rating=self.invalid_avg_rating_negative,
                registered_at=self.valid_registered_at
            )
        
        with self.assertRaises(ValueError):
            CompanionBase(
                id=1,
                uuid=self.valid_uuid,
                certification_id=self.valid_certification_id,
                service_count=self.valid_service_count,
                avg_rating=self.invalid_avg_rating_too_high,
                registered_at=self.valid_registered_at
            )

    def test_companion_response_uuid_conversion(self):
        """测试陪伴者响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = CompanionResponse(
            id=1,
            uuid=self.valid_uuid,
            certification_id=self.valid_certification_id,
            service_count=self.valid_service_count,
            avg_rating=self.valid_avg_rating,
            registered_at=self.valid_registered_at
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = CompanionResponse(
            id=1,
            uuid=self.valid_uuid_str,
            certification_id=self.valid_certification_id,
            service_count=self.valid_service_count,
            avg_rating=self.valid_avg_rating,
            registered_at=self.valid_registered_at
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_companion_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供认证ID
        update_req_certification_only = CompanionUpdateRequest(
            certification_id=self.valid_certification_id
        )
        self.assertEqual(update_req_certification_only.certification_id, self.valid_certification_id)
        
        # 不提供认证ID(设置为None)
        update_req_none = CompanionUpdateRequest(
            certification_id=None
        )
        self.assertIsNone(update_req_none.certification_id)

    def test_companion_registered_at_default(self):
        """测试注册时间默认值"""
        # 不提供registered_at，应该为None(因为字段定义中明确设置了default=None)
        create_req = CompanionCreateRequest(
            user_id=self.valid_user_id,
            certification_id=self.valid_certification_id
        )
        
        # 检查registered_at是否为None
        self.assertIsNone(create_req.registered_at)  # 修改为期望None
        
        # 如果需要默认值，应该在创建对象时显式设置
        registered_at = datetime.now()
        create_req_with_time = CompanionCreateRequest(
            user_id=self.valid_user_id,
            certification_id=self.valid_certification_id,
            registered_at=registered_at
        )
        self.assertEqual(create_req_with_time.registered_at, registered_at)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()