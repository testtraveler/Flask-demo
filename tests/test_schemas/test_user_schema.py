import unittest
from app.schemas import UserBase, UserCreateRequest, UserUpdateRequest, UserResponse
from uuid import UUID, uuid4
from datetime import datetime
from pydantic import ValidationError

class TestUserSchema(unittest.TestCase):
    def setUp(self):
        # 有效测试数据
        self.valid_username = "testuser"
        self.valid_full_name = "Test User"
        self.valid_password = "ValidPass123!"
        self.valid_email = "user@example.com"
        
        # 无效测试数据
        self.invalid_short_username = "a"
        self.invalid_long_username = "a" * 51
        self.invalid_password_short = "short"
        self.invalid_password_no_upper = "lowercase123!"
        self.invalid_password_no_lower = "UPPERCASE123!"
        self.invalid_password_no_digit = "NoDigitsHere!"
        self.invalid_password_no_special = "NoSpecial123"
        self.invalid_email = "invalid_email"

    def test_user_base_valid(self):
        """测试有效的UserBase模型"""
        test_uuid = uuid4()
        base = UserBase(
            id=1,
            uuid=test_uuid.bytes,  # UserBase使用bytes形式的UUID
            full_name=self.valid_full_name,
            email=self.valid_email
        )
        self.assertEqual(base.id, 1)
        self.assertIsInstance(base.uuid, bytes)  # UserBase的uuid是bytes类型
        self.assertEqual(base.full_name, self.valid_full_name)
        self.assertEqual(base.email, self.valid_email)
        self.assertFalse(hasattr(base, 'username'))

    def test_user_base_invalid_email(self):
        """测试UserBase无效邮箱"""
        with self.assertRaises(ValidationError) as context:
            UserBase(
                id=1,
                uuid=uuid4().bytes,
                full_name=self.valid_full_name,
                email=self.invalid_email
            )
        self.assertIn("无效的邮箱格式", str(context.exception))

    def test_user_create_request_valid(self):
        """测试有效的UserCreateRequest"""
        create_request = UserCreateRequest(
            full_name=self.valid_full_name,
            email=self.valid_email,
            password=self.valid_password
        )
        self.assertEqual(create_request.full_name, self.valid_full_name)
        self.assertEqual(create_request.email, self.valid_email)
        self.assertEqual(create_request.password, self.valid_password)
        self.assertFalse(hasattr(create_request, 'username'))

    def test_user_create_request_invalid_password(self):
        """测试UserCreateRequest无效密码"""
        with self.assertRaises(ValidationError):
            UserCreateRequest(
                full_name=self.valid_full_name,
                email=self.valid_email,
                password=self.invalid_password_short
            )

    def test_user_update_request_valid(self):
        """测试有效的UserUpdateRequest"""
        update_request = UserUpdateRequest(
            full_name="New Full Name",
            email="new@example.com"
        )
        self.assertEqual(update_request.full_name, "New Full Name")
        self.assertEqual(update_request.email, "new@example.com")
        self.assertTrue(hasattr(update_request, 'full_name'))

    def test_user_response_valid(self):
        """测试有效的UserResponse"""
        test_uuid = str(uuid4())  # UserResponse使用字符串形式的UUID
        
        response = UserResponse(
            id=1,
            uuid=test_uuid,  # 使用字符串形式的UUID
            full_name=self.valid_full_name,
            email=self.valid_email
        )
        
        self.assertEqual(response.id, 1)
        self.assertIsInstance(response.uuid, str)  # UserResponse的uuid是字符串类型
        self.assertEqual(response.full_name, self.valid_full_name)
        self.assertEqual(response.email, self.valid_email)
        self.assertFalse(hasattr(response, 'username'))

    def test_user_response_invalid_id(self):
        """测试UserResponse无效ID"""
        with self.assertRaises(ValidationError):
            UserResponse(
                id=0,
                uuid=str(uuid4()),
                full_name=self.valid_full_name,
                email=self.valid_email
            )

if __name__ == '__main__':
    unittest.main()