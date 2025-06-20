"""用户模式的单元测试"""
import unittest
from datetime import datetime
from uuid import UUID
from pydantic import ValidationError

from app.schemas.user_schema import (
    UserBase,
    UserCreate,
    UserRead,
    UserUpdate,
    UserDelete,
    UserResponse,
    UserListResponse,
    UserQueryParams,
    UserPasswordReset,
    UserSafeRead,
    UserDeleteConfirm,
    UserLoginResponse,
    UserPartialUpdate,
    UserStats
)
from app.utils.validation import (
    validate_phone_number,
    validate_email,
    validate_password,
    validate_user_role
)

class TestUserSchema(unittest.TestCase):
    """用户模式验证的测试用例"""

    def setUp(self):
        """设置测试数据"""
        self.valid_phone = "13800138000"
        self.invalid_phone = "12345678901"
        self.valid_email = "user@example.com"
        self.invalid_email = "invalid_email"
        self.valid_password = "Password123!"
        self.invalid_password = "123456"
        self.valid_name = "张三"
        self.too_short_name = "a"
        self.too_long_name = "a" * 101
        self.valid_uuid = UUID("123e4567-e89b-12d3-a456-426614174000")
        self.valid_role_id = 1
        self.valid_role_name = "customer"  # Changed from "user" to valid role
        self.invalid_role_name = "invalid_role"

    def test_base_schema_valid(self):
        """测试有效的 UserBase"""
        user = UserBase(
            id=1,
            uuid=self.valid_uuid.bytes,
            user_role_id=self.valid_role_id,
            phone_number=self.valid_phone,
            email=self.valid_email,
            full_name=self.valid_name,
            role_name=self.valid_role_name
        )
        self.assertEqual(user.phone_number, self.valid_phone)
        self.assertEqual(user.email, self.valid_email)
        self.assertEqual(user.full_name, self.valid_name)
        self.assertEqual(user.role_name, self.valid_role_name)

    def test_base_schema_invalid_phone(self):
        """测试 UserBase 中无效的电话号码"""
        with self.assertRaises(ValidationError):
            UserBase(
                full_name=self.valid_name,
                phone_number=self.invalid_phone
            )

    def test_base_schema_invalid_email(self):
        """测试 UserBase 中无效的电子邮件"""
        with self.assertRaises(ValidationError):
            UserBase(
                full_name=self.valid_name,
                email=self.invalid_email
            )

    def test_base_schema_invalid_role_name(self):
        """测试 UserBase 中无效的角色名称"""
        with self.assertRaises(ValidationError):
            UserBase(
                full_name=self.valid_name,
                role_name=self.invalid_role_name
            )

    def test_base_schema_name_validation(self):
        """测试名称长度验证"""
        # 测试名称太短
        with self.assertRaises(ValidationError):
            UserBase(full_name=self.too_short_name)
        
        # 测试名称太长
        with self.assertRaises(ValidationError):
            UserBase(full_name=self.too_long_name)

    def test_create_schema_valid(self):
        """测试有效的 UserCreate"""
        user = UserCreate(
            user_role_id=self.valid_role_id,
            password=self.valid_password,
            full_name=self.valid_name,
            phone_number=self.valid_phone,
            email=self.valid_email
        )
        self.assertEqual(user.password, self.valid_password)
        self.assertEqual(user.user_role_id, self.valid_role_id)

    def test_create_schema_invalid_password(self):
        """测试 UserCreate 中无效的密码"""
        with self.assertRaises(ValidationError):
            UserCreate(
                user_role_id=self.valid_role_id,
                password=self.invalid_password,
                full_name=self.valid_name
            )

    def test_read_schema_valid(self):
        """测试有效的 UserRead"""
        user = UserRead(
            id=1,
            uuid=self.valid_uuid.bytes,
            user_role_id=self.valid_role_id,
            phone_number=self.valid_phone,
            email=self.valid_email,
            full_name=self.valid_name,
            role_name=self.valid_role_name
        )
        self.assertEqual(user.full_name, self.valid_name)

    def test_update_schema_valid(self):
        """测试有效的 UserUpdate"""
        user = UserUpdate(
            phone_number=self.valid_phone,
            email=self.valid_email,
            full_name=self.valid_name,
            is_verified=True
        )
        self.assertEqual(user.phone_number, self.valid_phone)
        self.assertTrue(user.is_verified)

    def test_partial_update_schema_valid(self):
        """测试有效的 UserPartialUpdate"""
        # 测试仅更新电话号码
        user = UserPartialUpdate(phone_number=self.valid_phone)
        self.assertEqual(user.phone_number, self.valid_phone)
        self.assertIsNone(user.email)
        
        # 测试仅更新电子邮件
        user = UserPartialUpdate(email=self.valid_email)
        self.assertEqual(user.email, self.valid_email)
        self.assertIsNone(user.phone_number)

    def test_delete_schema_valid(self):
        """测试有效的 UserDelete"""
        user = UserDelete(user_id=1)
        self.assertEqual(user.user_id, 1)

    def test_response_schema_valid(self):
        """测试有效的 UserResponse"""
        response = UserResponse(
            success=True,
            message="Success",
            data={"full_name": self.valid_name},
            uuid=str(self.valid_uuid),
            timestamp=datetime.now()
        )
        self.assertTrue(response.success)
        self.assertEqual(response.uuid, str(self.valid_uuid))

    def test_list_response_schema_valid(self):
        """测试有效的 UserListResponse"""
        user = UserRead(
            id=1,
            uuid=self.valid_uuid.bytes,
            user_role_id=self.valid_role_id,
            full_name=self.valid_name
        )
        response = UserListResponse(
            data=[user],
            count=1
        )
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.count, 1)

    def test_query_params_valid(self):
        """测试有效的 UserQueryParams"""
        params = UserQueryParams(
            role_id=1,
            phone_number=self.valid_phone,
            page=2,
            per_page=20
        )
        self.assertEqual(params.role_id, 1)
        self.assertEqual(params.page, 2)

    def test_password_reset_valid(self):
        """测试有效的 UserPasswordReset"""
        reset = UserPasswordReset(
            current_password=self.valid_password,
            new_password="NewPassword123!"
        )
        self.assertEqual(reset.new_password, "NewPassword123!")

    def test_safe_read_exclusions(self):
        """测试 UserSafeRead 排除敏感字段"""
        user = UserSafeRead(
            id=1,
            full_name=self.valid_name
        )
        # 检查排除的字段是否在序列化输出中
        user_dict = user.model_dump(exclude_unset=True)
        self.assertNotIn("email", user_dict)
        self.assertNotIn("phone_number", user_dict)
        # 也检查 JSON 输出
        user_json = user.model_dump_json(exclude_unset=True)
        self.assertNotIn("email", user_json)
        self.assertNotIn("phone_number", user_json)

    def test_delete_confirmation(self):
        """测试 UserDeleteConfirm 需要 DELETE 字符串"""
        with self.assertRaises(ValidationError):
            UserDeleteConfirm(user_id=1, confirmation="delete")
        
        confirm = UserDeleteConfirm(user_id=1, confirmation="DELETE")
        self.assertEqual(confirm.confirmation, "DELETE")

    def test_login_response(self):
        """测试 UserLoginResponse 包含令牌"""
        response = UserLoginResponse(
            success=True,
            message="Logged in",
            access_token="token123",
            refresh_token="refresh123",
            expires_in=3600
        )
        self.assertEqual(response.access_token, "token123")
        self.assertEqual(response.expires_in, 3600)

    def test_user_stats(self):
        """测试 UserStats 结构"""
        stats = UserStats(
            total_users=100,
            verified_users=80,
            active_users=60,
            by_role={"admin": 10, "customer": 90}
        )
        self.assertEqual(stats.total_users, 100)
        self.assertEqual(stats.by_role["admin"], 10)

    def test_all_validation_functions(self):
        """测试所有验证函数"""
        # 电话验证
        self.assertTrue(validate_phone_number(self.valid_phone))
        self.assertFalse(validate_phone_number(self.invalid_phone))
        
        # 电子邮件验证
        self.assertTrue(validate_email(self.valid_email))
        self.assertFalse(validate_email(self.invalid_email))
        
        # 密码验证
        self.assertTrue(validate_password(self.valid_password))
        self.assertFalse(validate_password(self.invalid_password))
        
        # 角色验证
        self.assertTrue(validate_user_role(self.valid_role_name))
        self.assertFalse(validate_user_role(self.invalid_role_name))

if __name__ == '__main__':
    unittest.main()
