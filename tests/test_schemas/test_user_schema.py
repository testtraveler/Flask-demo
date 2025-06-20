"""Unit tests for UserSchema"""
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
    UserResponse
)
from app.utils.validation import (
    validate_phone_number,
    validate_email,
    validate_password
)

class TestUserSchema(unittest.TestCase):
    """Test cases for User Schema validation"""

    def setUp(self):
        """Setup test data"""
        self.valid_phone = "13800138000"
        self.invalid_phone = "12345678901"
        self.valid_email = "user@example.com"
        self.invalid_email = "invalid_email"
        self.valid_password = "Password123"
        self.invalid_password = "123456"
        self.valid_name = "张三"
        self.too_short_name = "a"
        self.too_long_name = "a" * 101
        self.valid_uuid = UUID("123e4567-e89b-12d3-a456-426614174000")
        self.valid_role_id = 1

    def test_base_schema_valid(self):
        """Test valid UserBase"""
        user = UserBase(
            id=1,
            uuid=self.valid_uuid,
            user_role_id=self.valid_role_id,
            phone_number=self.valid_phone,
            email=self.valid_email,
            full_name=self.valid_name
        )
        self.assertEqual(user.phone_number, self.valid_phone)
        self.assertEqual(user.email, self.valid_email)
        self.assertEqual(user.full_name, self.valid_name)

    def test_base_schema_invalid_phone(self):
        """Test invalid phone number in UserBase"""
        with self.assertRaises(ValidationError):
            UserBase(
                full_name=self.valid_name,
                phone_number=self.invalid_phone
            )

    def test_base_schema_invalid_email(self):
        """Test invalid email in UserBase"""
        with self.assertRaises(ValidationError):
            UserBase(
                full_name=self.valid_name,
                email=self.invalid_email
            )

    def test_base_schema_name_validation(self):
        """Test name length validation"""
        # Test too short
        with self.assertRaises(ValidationError):
            UserBase(full_name=self.too_short_name)
        
        # Test too long
        with self.assertRaises(ValidationError):
            UserBase(full_name=self.too_long_name)

    def test_create_schema_valid(self):
        """Test valid UserCreate"""
        user = UserCreate(
            user_role_id=self.valid_role_id,
            password=self.valid_password,
            full_name=self.valid_name,
            phone_number=self.valid_phone,
            email=self.valid_email
        )
        self.assertEqual(user.password, self.valid_password)

    def test_create_schema_invalid_password(self):
        """Test invalid password in UserCreate"""
        with self.assertRaises(ValidationError):
            UserCreate(
                user_role_id=self.valid_role_id,
                password=self.invalid_password,
                full_name=self.valid_name
            )

    def test_read_schema_valid(self):
        """Test valid UserRead"""
        user = UserRead(
            id=1,
            uuid=self.valid_uuid,
            user_role_id=self.valid_role_id,
            phone_number=self.valid_phone,
            email=self.valid_email,
            full_name=self.valid_name
        )
        self.assertEqual(user.full_name, self.valid_name)

    def test_update_schema_valid(self):
        """Test valid UserUpdate"""
        user = UserUpdate(
            phone_number=self.valid_phone,
            email=self.valid_email,
            full_name=self.valid_name
        )
        self.assertEqual(user.phone_number, self.valid_phone)

    def test_delete_schema_valid(self):
        """Test valid UserDelete"""
        user = UserDelete(user_id=1)
        self.assertEqual(user.user_id, 1)

    def test_response_schema_valid(self):
        """Test valid UserResponse"""
        response = UserResponse(
            success=True,
            message="Success",
            data={"full_name": self.valid_name},
            uuid=self.valid_uuid,
            timestamp=datetime.now()
        )
        self.assertTrue(response.success)

    def test_all_validation_functions(self):
        """Test all validation functions"""
        # Phone validation
        self.assertTrue(validate_phone_number(self.valid_phone))
        self.assertFalse(validate_phone_number(self.invalid_phone))
        
        # Email validation
        self.assertTrue(validate_email(self.valid_email))
        self.assertFalse(validate_email(self.invalid_email))
        
        # Password validation
        self.assertTrue(validate_password(self.valid_password))
        self.assertFalse(validate_password(self.invalid_password))

if __name__ == '__main__':
    unittest.main()
