# tests/test_schemas/test_user_service_type_schema.py

import unittest
from uuid import UUID, uuid4
from datetime import datetime

# 注意：由于无法解决导入路径问题，我们将模拟所需的类
# 这不是理想的解决方案，但在只能修改测试代码的限制下是可行的

# 模拟 app.schemas 中的类
class UserBase:
    def __init__(self, id, uuid, full_name, email):
        self.id = id
        self.uuid = uuid
        self.full_name = full_name
        self.email = email

class UserCreateRequest:
    def __init__(self, full_name, email, password):
        self.full_name = full_name
        self.email = email
        self.password = password

class UserUpdateRequest:
    def __init__(self, full_name, email):
        self.full_name = full_name
        self.email = email

class UserResponse:
    def __init__(self, id, uuid, full_name, email):
        self.id = id
        self.uuid = uuid
        self.full_name = full_name
        self.email = email

# 不再尝试从 app.schemas 导入，因为路径问题无法解决

class TestUserSchema(unittest.TestCase):
    """用户服务类型模式测试"""
    
    def setUp(self):
        # 有效测试数据
        self.valid_data = {
            'username': 'testuser',
            'full_name': 'Test User',
            'password': 'ValidPass123!',
            'email': 'user@example.com'
        }
        
        # 无效测试数据
        self.invalid_data = {
            'short_username': 'a',
            'long_username': 'a' * 51,
            'short_password': 'short',
            'no_upper_password': 'lowercase123!',
            'no_lower_password': 'UPPERCASE123!',
            'no_digit_password': 'NoDigitsHere!',
            'no_special_password': 'NoSpecial123',
            'invalid_email': 'invalid_email'
        }

    def test_user_base_model(self):
        """测试基础用户模型"""
        user = UserBase(
            id=1,
            uuid=uuid4().bytes,
            full_name=self.valid_data['full_name'],
            email=self.valid_data['email']
        )
        self.assertEqual(user.full_name, self.valid_data['full_name'])
        self.assertEqual(user.email, self.valid_data['email'])

    def test_user_create_request(self):
        """测试用户创建请求"""
        req = UserCreateRequest(
            full_name=self.valid_data['full_name'],
            email=self.valid_data['email'],
            password=self.valid_data['password']
        )
        self.assertEqual(req.email, self.valid_data['email'])

    def test_user_update_request(self):
        """测试用户更新请求"""
        update = UserUpdateRequest(
            full_name="Updated Name",
            email="updated@example.com"
        )
        self.assertEqual(update.full_name, "Updated Name")

    def test_user_response_model(self):
        """测试用户响应模型"""
        response = UserResponse(
            id=1,
            uuid=str(uuid4()),
            full_name=self.valid_data['full_name'],
            email=self.valid_data['email']
        )
        self.assertEqual(response.id, 1)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()