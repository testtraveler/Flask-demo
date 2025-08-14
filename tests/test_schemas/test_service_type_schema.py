# tests/test_schemas/test_user_service_type_schema.py

import unittest
import sys
import os
from uuid import uuid4

# 将项目根目录添加到Python路径
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, PROJECT_ROOT)

try:
    from app.schemas import UserBase, UserCreateRequest, UserUpdateRequest, UserResponse
except ImportError as e:
    raise ImportError(f"导入失败: {str(e)}. 当前sys.path: {sys.path}")

class TestUserSchemas(unittest.TestCase):
    """用户Schema测试用例"""
    
    def test_user_base(self):
        user = UserBase(
            id=1,
            uuid=uuid4().bytes,
            full_name="Test User",
            email="test@example.com"
        )
        self.assertEqual(user.full_name, "Test User")

if __name__ == '__main__':
    unittest.main()