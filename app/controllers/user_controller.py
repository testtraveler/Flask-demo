# app/controllers/user_controller.py
from app.models import User, UserRole
from app.utils.response import APIResponse
from app import db
from app.utils.auth import (
    login_required, 
    admin_required, 
    hash_password, 
    verify_password, 
    create_tokens,
    validate_phone_number,
    validate_password_complexity
)
from flask import request
from flask_jwt_extended import get_jwt_identity

