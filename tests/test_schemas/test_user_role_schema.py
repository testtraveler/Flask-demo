# tests/test_schemas/test_user_role_schema.py

import unittest
from app.schemas import UserRoleBase, UserRoleCreateRequest, UserRoleUpdateRequest, UserRoleResponse
from app.utils import validate_user_role, ALLOWED_ROLES
from uuid import UUID, uuid4


class TestUserRoleSchema(unittest.TestCase):
    def test_user_role_base(self):
        # 测试有效的基础模式
        base = UserRoleBase(role_name='admin')
        self.assertEqual(base.role_name, 'admin')
        self.assertIsNone(base.id)
        self.assertIsNone(base.uuid)

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleBase(role_name='invalid_role')
        self.assertIn(f'Invalid role name: invalid_role. Allowed roles are: {ALLOWED_ROLES}', str(context.exception))

        # 测试角色名称长度边界情况
        with self.assertRaises(ValueError) as context:
            UserRoleBase(role_name='a')  # 长度小于2
        self.assertIn('Input should be at least 2 characters long', str(context.exception))

        with self.assertRaises(ValueError) as context:
            UserRoleBase(role_name='a' * 21)  # 长度大于20
        self.assertIn('Input should be at most 20 characters long', str(context.exception))

    def test_user_role_create_request(self):
        # 测试有效的创建请求模式
        create_request = UserRoleCreateRequest(role_name='admin')
        self.assertEqual(create_request.role_name, 'admin')

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleCreateRequest(role_name='invalid_role')
        self.assertIn(f'Invalid role name: invalid_role. Allowed roles are: {ALLOWED_ROLES}', str(context.exception))

        # 测试角色名称长度边界情况
        with self.assertRaises(ValueError) as context:
            UserRoleCreateRequest(role_name='a')  # 长度小于2
        self.assertIn('Input should be at least 2 characters long', str(context.exception))

        with self.assertRaises(ValueError) as context:
            UserRoleCreateRequest(role_name='a' * 21)  # 长度大于20
        self.assertIn('Input should be at most 20 characters long', str(context.exception))

    def test_user_role_update_request(self):
        # 测试有效的更新请求模式
        update_request = UserRoleUpdateRequest(role_name='super_admin')
        self.assertEqual(update_request.role_name, 'super_admin')

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleUpdateRequest(role_name='invalid_role')
        self.assertIn(f'Invalid role name: invalid_role. Allowed roles are: {ALLOWED_ROLES}', str(context.exception))

        # 测试角色名称长度边界情况
        with self.assertRaises(ValueError) as context:
            UserRoleUpdateRequest(role_name='a')  # 长度小于2
        self.assertIn('Input should be at least 2 characters long', str(context.exception))

        with self.assertRaises(ValueError) as context:
            UserRoleUpdateRequest(role_name='a' * 21)  # 长度大于20
        self.assertIn('Input should be at most 20 characters long', str(context.exception))

    def test_user_role_response(self):
        # 测试有效的响应模式 (uuid为bytes)
        response_bytes_uuid = UserRoleResponse(id=1, uuid=uuid4().bytes, role_name='admin')
        self.assertEqual(response_bytes_uuid.id, 1)
        self.assertEqual(response_bytes_uuid.role_name, 'admin')
        self.assertTrue(isinstance(response_bytes_uuid.uuid, str))
        self.assertEqual(UUID(response_bytes_uuid.uuid), UUID(bytes=response_bytes_uuid.uuid.encode('utf-8')))

        # 测试有效的响应模式 (uuid为str)
        response_str_uuid = UserRoleResponse(id=1, uuid=str(uuid4()), role_name='admin')
        self.assertEqual(response_str_uuid.id, 1)
        self.assertEqual(response_str_uuid.role_name, 'admin')
        self.assertTrue(isinstance(response_str_uuid.uuid, str))
        self.assertEqual(UUID(response_str_uuid.uuid), UUID(response_str_uuid.uuid))

        # 测试无效的ID (小于等于0)
        with self.assertRaises(ValueError) as context:
            UserRoleResponse(id=0, uuid=str(uuid4()), role_name='admin')
        self.assertIn('Input should be greater than 0', str(context.exception))

        # 测试无效的UUID格式
        with self.assertRaises(ValueError) as context:
            UserRoleResponse(id=1, uuid='invalid_uuid', role_name='admin')
        self.assertIn('Input should be a valid UUID, unable to parse: invalid_uuid', str(context.exception))

        # 测试无效的角色名称
        with self.assertRaises(ValueError) as context:
            UserRoleResponse(id=1, uuid=str(uuid4()), role_name='invalid_role')
        self.assertIn(f'Invalid role name: invalid_role. Allowed roles are: {ALLOWED_ROLES}', str(context.exception))


if __name__ == '__main__':
    unittest.main()
