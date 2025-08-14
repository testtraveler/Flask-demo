# tests/test_schemas/test_auth_schema.py

import unittest
import sys
import os
from datetime import datetime, timedelta

# 修复模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.insert(0, project_root)

# 导入需要测试的模型
try:
    from app.schemas.auth_schema import (
        LoginRequest,
        RegisterRequest,
        TokenResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入auth_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestAuthSchema(unittest.TestCase):
    """认证模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_full_name = "张三"
        self.valid_password = "ValidPass123!"
        self.valid_email = "user@example.com"
        self.valid_phone_number = "13800138000"
        # 修改为小写，匹配可能的枚举值
        self.valid_gender = "male"
        
        # 边界值测试数据
        self.min_full_name_length = 2
        self.max_full_name_length = 100
        self.min_password_length = 8
        self.max_password_length = 64
        self.max_phone_number_length = 15
        self.min_phone_number_length = 10
        
        # 无效测试数据
        self.invalid_full_name_too_short = "a"  # 小于最小长度2
        self.invalid_full_name_too_long = "a" * 101  # 大于最大长度100
        self.invalid_password_too_short = "short"  # 小于最小长度8
        self.invalid_password_too_long = "a" * 65  # 大于最大长度64
        self.invalid_email = "invalid_email"
        self.invalid_phone_number_too_short = "123456789"  # 小于最小长度10
        self.invalid_phone_number_too_long = "1" * 16  # 大于最大长度15
        self.invalid_gender = "Unknown"  # 不在允许的性别列表中

    def test_login_request_model(self):
        """测试登录请求模型"""
        # 有效数据
        login_req = LoginRequest(
            full_name=self.valid_full_name,
            password=self.valid_password,
            user_uuid=None
        )
        
        self.assertEqual(login_req.full_name, self.valid_full_name)
        self.assertEqual(login_req.password, self.valid_password)
        self.assertIsNone(login_req.user_uuid)
        
        # 带UUID的数据
        login_req_with_uuid = LoginRequest(
            full_name=self.valid_full_name,
            password=self.valid_password,
            user_uuid="123e4567-e89b-12d3-a456-426614174000"
        )
        self.assertEqual(login_req_with_uuid.user_uuid, "123e4567-e89b-12d3-a456-426614174000")

    def test_register_request_model(self):
        """测试注册请求模型"""
        # 有效数据
        register_req = RegisterRequest(
            full_name=self.valid_full_name,
            password=self.valid_password,
            email=self.valid_email,
            phone_number=self.valid_phone_number,
            gender=self.valid_gender
        )
        
        self.assertEqual(register_req.full_name, self.valid_full_name)
        self.assertEqual(register_req.password, self.valid_password)
        self.assertEqual(register_req.email, self.valid_email)
        self.assertEqual(register_req.phone_number, self.valid_phone_number)
        self.assertEqual(register_req.gender, self.valid_gender)
        
        # 部分可选字段
        register_req_partial = RegisterRequest(
            full_name=self.valid_full_name,
            password=self.valid_password,
            email=self.valid_email
        )
        self.assertIsNone(register_req_partial.phone_number)
        self.assertIsNone(register_req_partial.gender)

    def test_token_response_model(self):
        """测试令牌响应模型"""
        token_resp = TokenResponse(
            access_token="access_token_example",
            token_type="bearer"
        )
        
        self.assertEqual(token_resp.access_token, "access_token_example")
        self.assertEqual(token_resp.token_type, "bearer")
        
        # 默认token_type
        token_resp_default = TokenResponse(
            access_token="access_token_example"
        )
        self.assertEqual(token_resp_default.token_type, "bearer")

    def test_auth_validation_valid_data(self):
        """测试有效认证数据验证"""
        # 测试登录请求
        valid_login = LoginRequest(
            full_name=self.valid_full_name,
            password=self.valid_password
        )
        self.assertIsInstance(valid_login, LoginRequest)
        
        # 测试注册请求
        valid_register = RegisterRequest(
            full_name=self.valid_full_name,
            password=self.valid_password,
            email=self.valid_email
        )
        self.assertIsInstance(valid_register, RegisterRequest)
        
        # 测试令牌响应
        valid_token = TokenResponse(
            access_token="access_token_example"
        )
        self.assertIsInstance(valid_token, TokenResponse)

    def test_login_request_validation_invalid_data(self):
        """测试登录请求无效数据验证"""
        # 全名太短
        with self.assertRaises(ValueError):
            LoginRequest(
                full_name=self.invalid_full_name_too_short,
                password=self.valid_password
            )
        
        # 全名太长
        with self.assertRaises(ValueError):
            LoginRequest(
                full_name=self.invalid_full_name_too_long,
                password=self.valid_password
            )
        
        # 密码太短
        with self.assertRaises(ValueError):
            LoginRequest(
                full_name=self.valid_full_name,
                password=self.invalid_password_too_short
            )
        
        # 密码太长
        with self.assertRaises(ValueError):
            LoginRequest(
                full_name=self.valid_full_name,
                password=self.invalid_password_too_long
            )

    def test_register_request_validation_invalid_data(self):
        """测试注册请求无效数据验证"""
        # 全名太短
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.invalid_full_name_too_short,
                password=self.valid_password,
                email=self.valid_email
            )
        
        # 全名太长
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.invalid_full_name_too_long,
                password=self.valid_password,
                email=self.valid_email
            )
        
        # 密码太短
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.valid_full_name,
                password=self.invalid_password_too_short,
                email=self.valid_email
            )
        
        # 密码太长
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.valid_full_name,
                password=self.invalid_password_too_long,
                email=self.valid_email
            )
        
        # 无效邮箱
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.valid_full_name,
                password=self.valid_password,
                email=self.invalid_email
            )
        
        # 手机号太短
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.valid_full_name,
                password=self.valid_password,
                email=self.valid_email,
                phone_number=self.invalid_phone_number_too_short
            )
        
        # 手机号太长
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.valid_full_name,
                password=self.valid_password,
                email=self.valid_email,
                phone_number=self.invalid_phone_number_too_long
            )
        
        # 无效性别
        with self.assertRaises(ValueError):
            RegisterRequest(
                full_name=self.valid_full_name,
                password=self.valid_password,
                email=self.valid_email,
                gender=self.invalid_gender
            )

    def test_token_response_validation(self):
        """测试令牌响应验证"""
        # 有效数据已在前面的测试中覆盖
        pass

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()