# tests/test_schemas/test_user_role_schema.py

import unittest
from app.schemas import UserRoleCreateRequest, UserRoleUpdateRequest, UserRoleResponse
from app.utils import ALLOWED_ROLES
from uuid import UUID


class TestUserRoleSchema(unittest.TestCase):
    def test_user_role_create_request(self):
        # 测试有效的角色名称
        valid_role = UserRoleCreateRequest(role_name='admin')
        self.assertEqual(valid_role.role_name, 'admin')

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleCreateRequest(role_name='invalid_role')
        self.assertIn(f'无效的角色名称: invalid_role。有效角色为: {ALLOWED_ROLES}', str(context.exception))

        # 测试角色名称长度边界情况
        with self.assertRaises(ValueError) as context:
            UserRoleCreateRequest(role_name='a')  # 长度小于2
        self.assertIn('String should have at least 2 characters', str(context.exception))

        with self.assertRaises(ValueError) as context:
            UserRoleCreateRequest(role_name='a' * 21)  # 长度大于20
        self.assertIn('String should have at most 20 characters', str(context.exception))

    def test_user_role_update_request(self):
        # 测试有效的角色名称
        valid_role = UserRoleUpdateRequest(role_name='admin')
        self.assertEqual(valid_role.role_name, 'admin')

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleUpdateRequest(role_name='invalid_role')
        self.assertIn(f'无效的角色名称: invalid_role。有效角色为: {ALLOWED_ROLES}', str(context.exception))

        # 测试角色名称长度边界情况
        with self.assertRaises(ValueError) as context:
            UserRoleUpdateRequest(role_name='a')  # 长度小于2
        self.assertIn('String should have at least 2 characters', str(context.exception))

        with self.assertRaises(ValueError) as context:
            UserRoleUpdateRequest(role_name='a' * 21)  # 长度大于20
        self.assertIn('String should have at most 20 characters', str(context.exception))

    def test_user_role_response(self):
        # 测试有效的响应模式
        response = UserRoleResponse(id=1, uuid=b'\x12\x3e\x45\x67\xe8\x9b\x12\xd3\xa4\x56\x42\x66\x14\x17\x40\x00', role_name='admin')
        self.assertEqual(response.id, 1)
        self.assertEqual(response.role_name, 'admin')
        self.assertTrue(isinstance(response.uuid, str))
        self.assertEqual(response.uuid, '123e4567-e89b-12d3-a456-426614174000')

        # 测试无效的ID (小于等于0)
        with self.assertRaises(ValueError) as context:
            UserRoleResponse(id=0, uuid='123e4567-e89b-12d3-a456-426614174000', role_name='admin')
        self.assertIn('Input should be greater than 0', str(context.exception))

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleResponse(id=1, uuid='123e4567-e89b-12d3-a456-426614174000', role_name='invalid_role')
        self.assertIn(f'无效的角色名称: invalid_role。有效角色为: {ALLOWED_ROLES}', str(context.exception))


if __name__ == '__main__':
    unittest.main() 