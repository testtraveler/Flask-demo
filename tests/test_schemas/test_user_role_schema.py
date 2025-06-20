"""Unit tests for UserRoleSchema"""
import unittest
from datetime import datetime
from uuid import UUID
from pydantic import ValidationError

from app.schemas.user_role_schema import (
    UserRoleBase,
    UserRoleCreate,
    UserRoleRead,
    UserRoleUpdate,
    UserRoleDelete,
    UserRoleResponse
)

from app.utils.validation import ALLOWED_ROLES

class TestUserRoleSchema(unittest.TestCase):
    """Test cases for UserRole Schema validation"""

    def setUp(self):
        """Setup test data"""
        self.valid_role = "admin"
        self.invalid_role = "invalid_role"
        self.too_short_role = "a"
        self.too_long_role = "a" * 21
        self.valid_uuid = UUID("123e4567-e89b-12d3-a456-426614174000")

    def test_base_schema_valid(self):
        """Test valid UserRoleBase"""
        role = UserRoleBase(
            id=1,
            uuid=self.valid_uuid,
            role_name=self.valid_role
        )
        self.assertEqual(role.role_name, self.valid_role)
        self.assertEqual(role.id, 1)
        self.assertEqual(role.uuid, self.valid_uuid)

    def test_base_schema_invalid_role(self):
        """Test invalid role name in UserRoleBase"""
        with self.assertRaises(ValidationError):
            UserRoleBase(role_name=self.invalid_role)

    def test_base_schema_length_validation(self):
        """Test role name length validation"""
        # Test too short
        with self.assertRaises(ValidationError):
            UserRoleBase(role_name=self.too_short_role)
        
        # Test too long
        with self.assertRaises(ValidationError):
            UserRoleBase(role_name=self.too_long_role)

    def test_create_schema_valid(self):
        """Test valid UserRoleCreate"""
        role = UserRoleCreate(role_name=self.valid_role)
        self.assertEqual(role.role_name, self.valid_role)

    def test_create_schema_invalid(self):
        """Test invalid UserRoleCreate"""
        with self.assertRaises(ValidationError):
            UserRoleCreate(role_name=self.invalid_role)

    def test_read_schema_valid(self):
        """Test valid UserRoleRead"""
        role = UserRoleRead(
            id=1,
            uuid=self.valid_uuid,
            role_name=self.valid_role
        )
        self.assertEqual(role.role_name, self.valid_role)

    def test_update_schema_valid(self):
        """Test valid UserRoleUpdate"""
        role = UserRoleUpdate(role_name=self.valid_role)
        self.assertEqual(role.role_name, self.valid_role)

    def test_delete_schema_valid(self):
        """Test valid UserRoleDelete"""
        role = UserRoleDelete(role_id=1)
        self.assertEqual(role.role_id, 1)

    def test_response_schema_valid(self):
        """Test valid UserRoleResponse"""
        response = UserRoleResponse(
            success=True,
            message="Success",
            data={"role_name": self.valid_role},
            uuid=self.valid_uuid,
            timestamp=datetime.now()
        )
        self.assertTrue(response.success)
        self.assertEqual(response.message, "Success")

    def test_all_valid_roles(self):
        """Test all predefined valid roles"""
        valid_roles = ALLOWED_ROLES
        for role in valid_roles:
            with self.subTest(role=role):
                test_role = UserRoleBase(role_name=role)
                self.assertEqual(test_role.role_name, role)

if __name__ == '__main__':
    unittest.main()
