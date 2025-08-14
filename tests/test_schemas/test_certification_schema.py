# tests/test_schemas/test_certification_schema.py

import unittest
import sys
import os
from uuid import uuid4, UUID
from datetime import datetime, timedelta

# 修复模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.insert(0, project_root)

# 导入需要测试的模型
try:
    from app.schemas.certification_schema import (
        CertificationBase,
        CertificationCreateRequest,
        CertificationUpdateRequest,
        CertificationResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入certification_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestCertificationSchema(unittest.TestCase):
    """证书模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_name = "高级护理认证"
        self.valid_description = "具备高级护理技能的认证"
        self.valid_created_at = datetime.now()
        
        # 边界值测试数据
        self.min_name_length = 2
        self.max_name_length = 100
        self.max_description_length = 255
        
        # 无效测试数据
        self.invalid_name_too_short = "a"  # 小于最小长度2
        self.invalid_name_too_long = "a" * 101  # 大于最大长度100
        self.invalid_description_too_long = "a" * 256  # 大于最大长度255

    def test_certification_base_model(self):
        """测试证书基础模型"""
        certification_obj = CertificationBase(
            id=1,
            uuid=self.valid_uuid,
            name=self.valid_name,
            description=self.valid_description,
            created_at=self.valid_created_at
        )
        
        self.assertEqual(certification_obj.id, 1)
        self.assertEqual(certification_obj.uuid, self.valid_uuid)
        self.assertEqual(certification_obj.name, self.valid_name)
        self.assertEqual(certification_obj.description, self.valid_description)
        self.assertEqual(certification_obj.created_at, self.valid_created_at)

    def test_certification_create_request(self):
        """测试创建证书请求模型"""
        # 不提供created_at，应该为None(因为字段定义中明确设置了default=None)
        create_req = CertificationCreateRequest(
            name=self.valid_name,
            description=self.valid_description
        )
        
        self.assertEqual(create_req.name, self.valid_name)
        self.assertEqual(create_req.description, self.valid_description)
        self.assertIsNone(create_req.created_at)  # 修改为期望None

        # 提供created_at
        created_at = datetime.now()
        create_req_with_time = CertificationCreateRequest(
            name=self.valid_name,
            description=self.valid_description,
            created_at=created_at
        )
        self.assertEqual(create_req_with_time.created_at, created_at)

    def test_certification_update_request(self):
        """测试更新证书请求模型"""
        update_req = CertificationUpdateRequest(
            name=self.valid_name,
            description=self.valid_description
        )
        
        self.assertEqual(update_req.name, self.valid_name)
        self.assertEqual(update_req.description, self.valid_description)

    def test_certification_response_model(self):
        """测试证书响应模型"""
        response = CertificationResponse(
            id=1,
            uuid=self.valid_uuid,
            name=self.valid_name,
            description=self.valid_description,
            created_at=self.valid_created_at
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.name, self.valid_name)
        self.assertEqual(response.description, self.valid_description)
        self.assertEqual(response.created_at, self.valid_created_at)

    def test_certification_validation_valid_data(self):
        """测试有效证书数据验证"""
        # 测试基础模型
        valid_base = CertificationBase(
            id=1,
            uuid=self.valid_uuid,
            name=self.valid_name,
            description=self.valid_description,
            created_at=self.valid_created_at
        )
        
        # 测试创建请求模型
        valid_create = CertificationCreateRequest(
            name=self.valid_name,
            description=self.valid_description
        )
        
        # 测试更新请求模型
        valid_update = CertificationUpdateRequest(
            name=self.valid_name,
            description=self.valid_description
        )
        
        # 测试响应模型
        valid_response = CertificationResponse(
            id=1,
            uuid=self.valid_uuid,
            name=self.valid_name,
            description=self.valid_description,
            created_at=self.valid_created_at
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, CertificationBase)
        self.assertIsInstance(valid_create, CertificationCreateRequest)
        self.assertIsInstance(valid_update, CertificationUpdateRequest)
        self.assertIsInstance(valid_response, CertificationResponse)

    def test_certification_validation_invalid_name(self):
        """测试无效证书名称验证"""
        # 名称长度必须在2-100之间
        with self.assertRaises(ValueError):
            CertificationBase(
                id=1,
                uuid=self.valid_uuid,
                name=self.invalid_name_too_short,
                description=self.valid_description,
                created_at=self.valid_created_at
            )
        
        with self.assertRaises(ValueError):
            CertificationBase(
                id=1,
                uuid=self.valid_uuid,
                name=self.invalid_name_too_long,
                description=self.valid_description,
                created_at=self.valid_created_at
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            CertificationCreateRequest(
                name=self.invalid_name_too_short,
                description=self.valid_description
            )
        
        with self.assertRaises(ValueError):
            CertificationCreateRequest(
                name=self.invalid_name_too_long,
                description=self.valid_description
            )

    def test_certification_validation_invalid_description(self):
        """测试无效证书描述验证"""
        # 描述长度必须小于等于255
        with self.assertRaises(ValueError):
            CertificationBase(
                id=1,
                uuid=self.valid_uuid,
                name=self.valid_name,
                description=self.invalid_description_too_long,
                created_at=self.valid_created_at
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            CertificationCreateRequest(
                name=self.valid_name,
                description=self.invalid_description_too_long
            )

    def test_certification_response_uuid_conversion(self):
        """测试证书响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = CertificationResponse(
            id=1,
            uuid=self.valid_uuid,
            name=self.valid_name,
            description=self.valid_description,
            created_at=self.valid_created_at
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = CertificationResponse(
            id=1,
            uuid=self.valid_uuid_str,
            name=self.valid_name,
            description=self.valid_description,
            created_at=self.valid_created_at
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_certification_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供名称
        update_req_name_only = CertificationUpdateRequest(
            name=self.valid_name,
            description=None
        )
        self.assertEqual(update_req_name_only.name, self.valid_name)
        self.assertIsNone(update_req_name_only.description)
        
        # 只提供描述
        update_req_desc_only = CertificationUpdateRequest(
            name=None,
            description=self.valid_description
        )
        self.assertIsNone(update_req_desc_only.name)
        self.assertEqual(update_req_desc_only.description, self.valid_description)
        
        # 都不提供(虽然这可能不是实际用例，但测试边界情况)
        update_req_none = CertificationUpdateRequest(
            name=None,
            description=None
        )
        self.assertIsNone(update_req_none.name)
        self.assertIsNone(update_req_none.description)

    def test_certification_created_at_default(self):
        """测试创建时间默认值"""
        # 不提供created_at，应该为None(因为字段定义中明确设置了default=None)
        create_req = CertificationCreateRequest(
            name=self.valid_name,
            description=self.valid_description
        )
        
        # 检查created_at是否为None
        self.assertIsNone(create_req.created_at)  # 修改为期望None
        
        # 如果需要默认值，应该在创建对象时显式设置
        created_at = datetime.now()
        create_req_with_time = CertificationCreateRequest(
            name=self.valid_name,
            description=self.valid_description,
            created_at=created_at
        )
        self.assertEqual(create_req_with_time.created_at, created_at)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()