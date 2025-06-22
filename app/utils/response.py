"""老年陪伴服务系统 - 响应工具"""
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from datetime import datetime

class APIResponse:
    """标准API响应工具类"""
    
    @staticmethod
    def success(data=None, message="操作成功", code=200):
        """200成功响应"""
        response = {
            'success': True,
            'code': code,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        return jsonify(response), code
    
    @staticmethod
    def bad_request(message="请求参数错误", code=400):
        """400错误响应"""
        response = {
            'success': False,
            'code': code,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': None
        }
        return jsonify(response), code
    
    @staticmethod
    def unauthorized(message="未授权访问", code=401):
        """401错误响应"""
        response = {
            'success': False,
            'code': code,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': None
        }
        return jsonify(response), code
    
    @staticmethod
    def not_found(message="资源不存在", code=404):
        """404错误响应"""
        response = {
            'success': False,
            'code': code,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': None
        }
        return jsonify(response), code
    
    @staticmethod
    def server_error(message="服务器内部错误", code=500, error_code=None):
        """500错误响应"""
        response = {
            'success': False,
            'code': code,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': None
        }
        if error_code:
            response['error_code'] = error_code
        return jsonify(response), code
    
    @staticmethod
    def created(data=None, message="资源创建成功"):
        """201创建成功响应"""
        response = {
            'success': True,
            'code': 201,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        return jsonify(response), 201
    
    @staticmethod
    def forbidden(message="禁止访问", error_code=None):
        """403禁止访问响应"""
        response = {
            'success': False,
            'code': 403,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': None
        }
        if error_code:
            response['error_code'] = error_code
        return jsonify(response), 403
    
    @staticmethod
    def conflict(message="资源冲突", error_code=None):
        """409冲突响应"""
        response = {
            'success': False,
            'code': 409,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': None
        }
        if error_code:
            response['error_code'] = error_code
        return jsonify(response), 409
    
    @staticmethod
    def validation_error(errors, message="验证失败"):
        """422验证错误响应"""
        response = {
            'success': False,
            'code': 422,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': {'errors': errors}
        }
        return jsonify(response), 422
    
    @staticmethod
    def paginated(data, total, page, per_page, message="查询成功"):
        """分页响应"""
        response = {
            'success': True,
            'code': 200,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'items': data,
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page
            }
        }
        return jsonify(response), 200

def get_current_user_id():
    """获取当前用户ID"""
    return get_jwt_identity()
