# app/controllers/health_metric_controller.py
from app.models import HealthMetric, User, DeviceRegistry
from app.utils.response import APIResponse
from app import db
from app.utils.auth import login_required, admin_required
from flask import request
from flask_jwt_extended import get_jwt_identity
from datetime import datetime

