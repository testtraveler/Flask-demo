"""用户角色模式的单元测试"""
import unittest
from datetime import datetime
from uuid import UUID
from pydantic import ValidationError

from app.schemas.user_role_schema import(
    UserRoleBase,
    UserRoleCreateRequest,
    UserRoleRead,
    UserRoleUpdateRequest,
    UserRoleDeleteRequest,
    UserRoleResponse,
    UserRoleListResponse,
    UserRolePartialUpdate,
    UserRoleQueryParams
)
from app.utils.validation import ALLOWED_ROLES
from app.models.user_role import UserRole

class TestUserRoleSchema(unittest.TestCase):
    """用户角色模式验证的测试用例"""

    def setUp(self):
        """设置测试数据"""
        self.valid_role = "admin"
        self.invalid_role = "invalid_role"
        self.too_short_role = "a"
        self.too_long_role = "a" * 21
        self.valid_uuid = UUID("123e4567-e89b-12d3-a456-426614174000").bytes
        self.valid_user_role = UserRole(role_name=self.valid_role)
        self.valid_user_role.id = 1
        self.valid_user_role.uuid = self.valid_uuid

    # --- UserRoleBase 测试 ---
    def test_base_schema_valid(self):
        """测试有效的 UserRoleBase"""
        role = UserRoleBase(
            id=1,
            uuid=self.valid_uuid,
            role_name=self.valid_role
        )
        self.assertEqual(role.role_name, self.valid_role)
        self.assertEqual(role.id, 1)
        self.assertEqual(role.uuid, self.valid_uuid)

    def test_base_schema_invalid_role(self):
        """测试 UserRoleBase 中无效的角色名称"""
        with self.assertRaises(ValidationError):
            UserRoleBase(role_name=self.invalid_role)

    def test_base_schema_length_validation(self):
        """测试角色名称长度验证"""
        # 测试名称太短
        with self.assertRaises(ValidationError):
            UserRoleBase(role_name=self.too_short_role)
        
        # 测试名称太长
        with self.assertRaises(ValidationError):
            UserRoleBase(role_name=self.too_long_role)
    # --- UserRoleCreateRequest 测试 ---
    def test_create_schema_valid(self):
        """测试有效的 UserRoleCreateRequest"""
        role = UserRoleCreateRequest(role_name=self.valid_role)
        self.assertEqual(role.role_name, self.valid_role)

    def test_create_schema_invalid(self):
        """测试无效的 UserRoleCreateRequest"""
        with self.assertRaises(ValidationError):
            UserRoleCreateRequest(role_name=self.invalid_role)

    # --- UserRoleRead 测试 ---
    def test_read_schema_valid(self):
        """测试有效的 UserRoleRead"""
        role = UserRoleRead(
            id=1,
            uuid=self.valid_uuid,
            role_name=self.valid_role
        )
        self.assertEqual(role.role_name, self.valid_role)
        self.assertEqual(role.id, 1)
        self.assertEqual(role.uuid, self.valid_uuid)

    def test_read_schema_from_model(self):
        """测试 UserRoleRead 可以从 UserRole 模型创建"""
        role = UserRoleRead.model_validate(self.valid_user_role)
        self.assertEqual(role.role_name, self.valid_role)
        self.assertEqual(role.id, 1)
        self.assertEqual(str(role.uuid), str(self.valid_uuid))

    # --- UserRoleUpdateRequest 测试 ---
    def test_update_schema_valid(self):
        """测试有效的 UserRoleUpdateRequest"""
        role = UserRoleUpdateRequest(role_name=self.valid_role)
        self.assertEqual(role.role_name, self.valid_role)

    def test_update_schema_invalid(self):
        """测试无效的 UserRoleUpdateRequest"""
        with self.assertRaises(ValidationError):
            UserRoleUpdateRequest(role_name=self.invalid_role)

    # --- UserRoleDeleteRequest 测试 ---
    def test_delete_schema_valid(self):
        """测试有效的 UserRoleDeleteRequest"""
        role = UserRoleDeleteRequest(role_id=1)
        self.assertEqual(role.role_id, 1)

    def test_delete_schema_invalid_id(self):
        """测试无效的 UserRoleDeleteRequest"""
        with self.assertRaises(ValidationError):
            UserRoleDeleteRequest(role_id=0)  # ID 必须 > 0

    # --- UserRoleResponse 测试 ---
    def test_response_schema_valid(self):
        """测试有效的 UserRoleResponse"""
        response = UserRoleResponse(
            success=True,
            message="Success",
            data={"role_name": self.valid_role},
            uuid=str(self.valid_uuid),
            timestamp=datetime.now()
        )
        self.assertTrue(response.success)
        self.assertEqual(response.message, "Success")
        self.assertEqual(response.uuid, str(self.valid_uuid))

    def test_response_schema_minimal(self):
        """测试包含最少字段的 UserRoleResponse"""
        response = UserRoleResponse(
            success=True,
            message="Minimal"
        )
        self.assertTrue(response.success)
        self.assertIsNone(response.data)
        self.assertIsNone(response.uuid)

    # --- UserRoleListResponse 测试 ---
    def test_list_response_valid(self):
        """测试有效的 UserRoleListResponse"""
        roles = [self.valid_user_role, self.valid_user_role]
        response = UserRoleListResponse(
            data=roles,
            count=2
        )
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.count, 2)
        self.assertTrue(response.success)

    def test_list_response_from_queryset(self):
        """测试 from_queryset 类方法"""
        roles = [self.valid_user_role]
        response = UserRoleListResponse.from_queryset(roles)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.count, 1)

    # --- UserRolePartialUpdate 测试 ---
    def test_partial_update_valid(self):
        """测试有效的 UserRolePartialUpdate"""
        update = UserRolePartialUpdate(role_name=self.valid_role)
        self.assertEqual(update.role_name, self.valid_role)

    def test_partial_update_null(self):
        """测试 UserRolePartialUpdate 中 role_name 为 None"""
        update = UserRolePartialUpdate(role_name=None)
        self.assertIsNone(update.role_name)

    def test_partial_update_invalid(self):
        """测试 UserRolePartialUpdate 中无效的 role_name"""
        with self.assertRaises(ValidationError):
            UserRolePartialUpdate(role_name=self.invalid_role)

    # --- UserRoleQueryParams 测试 ---
    def test_query_params_valid(self):
        """测试有效的 UserRoleQueryParams"""
        params = UserRoleQueryParams(
            role_name=self.valid_role,
            page=2,
            per_page=20
        )
        self.assertEqual(params.role_name, self.valid_role)
        self.assertEqual(params.page, 2)
        self.assertEqual(params.per_page, 20)

    def test_query_params_defaults(self):
        """测试 UserRoleQueryParams 默认值"""
        params = UserRoleQueryParams()
        self.assertIsNone(params.role_name)
        self.assertEqual(params.page, 1)
        self.assertEqual(params.per_page, 10)

    def test_query_params_invalid_page(self):
        """测试无效的页码"""
        with self.assertRaises(ValidationError):
            UserRoleQueryParams(page=0)

    def test_query_params_invalid_per_page(self):
        """测试无效的每页数量"""
        with self.assertRaises(ValidationError):
            UserRoleQueryParams(per_page=0)
        with self.assertRaises(ValidationError):
            UserRoleQueryParams(per_page=101)

    # --- 允许的角色测试 ---
    def test_all_valid_roles(self):
        """测试所有预定义的有效角色"""
        for role in ALLOWED_ROLES:
            with self.subTest(role=role):
                test_role = UserRoleBase(role_name=role)
                self.assertEqual(test_role.role_name, role)

if __name__ == '__main__':
    unittest.main()
