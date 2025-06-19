# app/controllers/pet_controller.py
from app.models import Pet, User
from app.utils.response import APIResponse
from app import db
from app.utils.auth import login_required, elderly_required, admin_required
from flask import request
from flask_jwt_extended import get_jwt_identity

