# app/controllers/companion_controller.py
from app.models import Companion, User
from app.utils.response import APIResponse
from app import db
from app.utils.auth import login_required, companion_required, admin_required
from flask import request
from flask_jwt_extended import get_jwt_identity

