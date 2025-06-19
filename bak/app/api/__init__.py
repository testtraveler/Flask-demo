from flask_restx import Api
from flask import Blueprint

# Create blueprint for API
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Initialize Flask-RESTX API
api = Api(
    api_bp,
    version='1.0',
    title='Elderly Care API',
    description='API for Elderly Care Application',
    doc='/docs'  # Enable Swagger UI at /api/docs
)

# Import namespaces (will be added later)
from . import auth, user, companion, health, order, alert

# Add namespaces to API
api.add_namespace(auth.ns)
api.add_namespace(user.ns)
api.add_namespace(companion.ns)
api.add_namespace(health.ns)
api.add_namespace(order.ns)
api.add_namespace(alert.ns)
