# app/controllers/device_registry_controller.py
from flask_jwt_extended import get_jwt_identity
from app.models import DeviceRegistry, User
from app.utils.response import APIResponse
from app import db
from app.utils.auth import login_required, admin_required
from flask import request
from datetime import datetime

