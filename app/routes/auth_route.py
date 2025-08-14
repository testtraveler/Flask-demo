from flask import Blueprint, request, current_app, render_template, redirect, url_for, flash
from pydantic import ValidationError
from app.services.auth_service import AuthService
from app.schemas.auth_schema import LoginRequest, RegisterRequest
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录接口
    
    GET: 返回登录页面
    POST: 处理登录请求
    
    Args (POST通过请求体):
        full_name: 用户名
        password: 密码
        
    Returns:
        GET: 返回登录页面
        POST: 
            成功: 返回用户信息和访问令牌
            失败: 返回相应的错误信息
    """
    if request.method == 'GET':
        return render_template('auth/login.html')
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    try:
        # 验证请求数据
        login_data = LoginRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    try:
        # 调用认证服务
        service = AuthService(db)
        result = service.authenticate(login_data)
        
        # 处理成功登录
        if result[1] == 200:
            # 在JSON响应中添加redirect_url
            result[0].json['data']['redirect_url'] = url_for('main.index')
            result[0].set_cookie('access_token', result[0].json['data']['token']['access_token'], httponly=True)
            
        return result
    except Exception as e:
        current_app.logger.error(f"登录异常: {str(e)}")
        return APIResponse.server_error("登录处理失败")

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册接口
    
    GET: 返回注册页面
    POST: 处理注册请求
    
    Args (POST通过请求体):
        full_name: 用户全名
        password: 密码
        email: 邮箱
        phone_number: 手机号(可选)
        gender: 性别(可选)
        
    Returns:
        GET: 返回注册页面
        POST: 
            成功: 返回用户信息和访问令牌
            失败: 返回相应的错误信息
    """
    if request.method == 'GET':
        return render_template('auth/register.html')
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    try:
        # 支持JSON和form-data两种格式
        if request.content_type == 'application/json':
            register_data = RegisterRequest.model_validate_json(request.get_data())
        else:
            form_data = {
                'full_name': request.form.get('full_name'),
                'password': request.form.get('password'),
                'email': request.form.get('email'),
                'phone_number': request.form.get('phone_number') or None,
                'gender': request.form.get('gender') or None
            }
            register_data = RegisterRequest(**form_data)
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    try:
        # 获取默认用户角色
        from app.models.user_role import UserRole
        default_role = db.query(UserRole).filter_by(role_name='admin').first()
        if not default_role:
            return APIResponse.server_error("系统配置错误：缺少默认用户角色")
        
        current_app.logger.info(f"开始处理注册请求，用户邮箱: {register_data.email}")
    
        # 调用注册服务
        service = AuthService(db)
        result = service.register(default_role.uuid, register_data)
        
        # 设置JWT到cookie
        if result[1] == 201:  # 注册成功
            current_app.logger.info(f"result[0]: {result[0].json}")
            access_token = result[0].json['data']['token']['access_token']
            response = redirect(url_for('auth.login'), code=303)
            response.set_cookie('access_token', access_token, httponly=True)
            flash('注册成功，请登录', 'success')
            
            current_app.logger.info(f"注册成功，用户邮箱: {register_data.email}，跳转到登录页面")
            return response
            
        current_app.logger.info(f"注册处理完成，状态码: {result[1]}")
        
        return result
    except Exception as e:
        import traceback
        current_app.logger.error(f"注册异常: {str(e)}\n完整堆栈:\n{traceback.format_exc()}")
        current_app.logger.error(f"当前register_data: {register_data}")
        if 'result' in locals():
            current_app.logger.error(f"当前result状态: {result}")
        return APIResponse.server_error("注册处理失败")

@bp.route('/logout', methods=['POST'])
def logout():
    """用户登出接口
    
    Args (通过请求头):
        Authorization: Bearer <access_token>
        
    Returns:
        成功: 返回登出成功消息
        失败: 返回相应的错误信息
    """
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    # 从请求头获取令牌
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return APIResponse.unauthorized("缺少有效的认证令牌")
    
    token = auth_header.split(' ')[1]
    
    try:
        # 调用登出服务使令牌失效
        service = AuthService(db)
        return service.invalidate_token(token)
    except Exception as e:
        current_app.logger.error(f"登出异常: {str(e)}")
        return APIResponse.server_error("登出处理失败")

