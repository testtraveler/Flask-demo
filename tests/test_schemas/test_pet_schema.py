# tests/test_schemas/test_pet_schemas.py

import unittest
import sys
import os
from datetime import datetime
from uuid import UUID, uuid4
from pydantic import ValidationError

# 设置项目根目录
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, PROJECT_ROOT)

try:
    from app.schemas.pet_schema import (
        PetBase,
        PetCreateRequest,
        PetUpdateRequest,
        PetResponse
    )
except ImportError as e:
    raise ImportError(
        f"导入失败: {str(e)}\n"
        f"请确认:\n"
        f"1. pet_schema.py 文件存在于: {os.path.join(PROJECT_ROOT, 'app/schemas/pet_schema.py')}\n"
        f"2. 目录结构正确且包含 __init__.py 文件\n"
        f"当前 sys.path: {sys.path}"
    )

class TestPetSchemas(unittest.TestCase):
    """测试宠物模式"""

    def setUp(self):
        # 有效测试数据
        self.valid_data = {
            "id": 1,
            "uuid": uuid4().bytes,
            "owner_id": 1,
            "name": "豆豆",
            "pet_type": "dog",
            "special_notes": "对花生过敏"
        }
        
        # 无效测试数据
        self.invalid_data = {
            "id": 0,  # 违反exclude=True
            "owner_id": 0,  # 违反gt=0
            "name": "A",  # 违反min_length=2
            "pet_type": "fish",  # 无效枚举值
            "special_notes": "A" * 501  # 超过max_length
        }

    def test_pet_base_valid(self):
        """测试基础模式有效数据"""
        pet = PetBase(**self.valid_data)
        self.assertEqual(pet.name, "豆豆")
        self.assertEqual(pet.pet_type, "dog")

    def test_pet_base_invalid(self):
        """测试基础模式无效数据"""
        with self.assertRaises(ValidationError):
            PetBase(**self.invalid_data)

    def test_create_request_valid(self):
        """测试创建请求有效数据"""
        data = {k: v for k, v in self.valid_data.items() if k not in ["id", "uuid"]}
        req = PetCreateRequest(**data)
        self.assertEqual(req.owner_id, 1)
        self.assertEqual(req.special_notes, "对花生过敏")

    def test_create_request_invalid(self):
        """测试创建请求无效数据"""
        data = {k: v for k, v in self.invalid_data.items() if k not in ["id", "uuid"]}
        with self.assertRaises(ValidationError):
            PetCreateRequest(**data)

    def test_update_request_partial(self):
        """测试更新请求部分字段"""
        update_data = {
            "name": "毛毛",
            "pet_type": "cat"
        }
        update = PetUpdateRequest(**update_data)
        self.assertEqual(update.name, "毛毛")
        self.assertIsNone(update.special_notes)

    def test_response_model_uuid_conversion(self):
        """测试响应模型的UUID转换"""
        # 测试bytes转字符串
        pet = PetResponse(**self.valid_data)
        self.assertIsInstance(pet.uuid, str)
        
        # 测试直接使用字符串UUID
        uuid_str = str(UUID(bytes=self.valid_data["uuid"]))  # 修正：使用UUID而不是uUID
        pet2 = PetResponse(**{**self.valid_data, "uuid": uuid_str})
        self.assertEqual(pet2.uuid, uuid_str)

    def test_response_model_example(self):
        """测试响应模型示例数据"""
        example_data = {
            "id": 1,
            "uuid": "123e4567-e89b-12d3-a456-426614174000",
            "owner_id": 1,
            "name": "豆豆",
            "pet_type": "dog",
            "special_notes": "对花生过敏"
        }
        pet = PetResponse.model_validate(example_data)
        self.assertEqual(pet.id, 1)
        self.assertEqual(pet.uuid, example_data["uuid"])

    def test_pet_type_validation(self):
        """测试宠物类型枚举验证"""
        with self.assertRaises(ValidationError):
            PetBase(**{**self.valid_data, "pet_type": "invalid_type"})

if __name__ == '__main__':
    unittest.main()