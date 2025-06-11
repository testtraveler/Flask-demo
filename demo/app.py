# app.py
from flask import (
    Flask, render_template, request, redirect, url_for, flash, jsonify
)
from .config import Config

from .models import db, UserRole
from flask_migrate import Migrate  # 数据库迁移工具（需安装）

# 初始化应用
app = Flask(__name__)
app.config.from_object(Config)  # 加载配置

# 初始化数据库及迁移工具
db.init_app(app)
migrate = Migrate(app, db)

# ======================
# 路由定义
# ======================

# 首页：显示角色列表（支持HTML和JSON响应）
@app.route('/')
@app.route('/roles')
def get_roles():
    roles = UserRole.query.all()
    # 判断是否请求JSON（可根据Accept头优化，此处简化处理）
    if request.accept_mimetypes['application/json'] >= request.accept_mimetypes['text/html']:
        return jsonify([{'id': role.id, 'role_name': role.role_name} for role in roles])
    return render_template('roles.html', roles=roles)

# 添加角色（支持表单提交和API接口）
@app.route('/add_role', methods=['GET', 'POST'])
def add_role():
    if request.method == 'POST':
        # 正确处理表单数据和JSON数据
        if request.content_type.startswith('application/json'):
            data = request.get_json()
        else:
            data = request.form
        
        role_name = data.get('role_name', '').strip()
        
        if not role_name:
            message = '角色名不能为空'
            if request.content_type.startswith('application/json'):
                return jsonify({'error': message}), 400
            flash(message, 'error')
            return redirect(url_for('get_roles'))
        
        # 检查唯一性
        if UserRole.query.filter_by(role_name=role_name).first():
            message = '角色名已存在'
            if request.content_type.startswith('application/json'):
                return jsonify({'error': message}), 400
            flash(message, 'error')
            return redirect(url_for('get_roles'))
        
        try:
            new_role = UserRole(role_name=role_name)
            db.session.add(new_role)
            db.session.commit()
            if request.content_type.startswith('application/json'):
                return jsonify({'id': new_role.id, 'role_name': new_role.role_name}), 201
            flash('角色添加成功', 'success')
            return redirect(url_for('get_roles'))
        except Exception as e:
            db.session.rollback()
            if request.content_type.startswith('application/json'):
                return jsonify({'error': '数据库操作失败'}), 500
            flash('添加角色失败，请重试', 'error')
            return redirect(url_for('get_roles'))
    
    return render_template('add_role.html')

# 示例：删除角色（仅演示，实际需添加权限控制）
@app.route('/delete_role/<int:role_id>', methods=['POST'])
def delete_role(role_id):
    role = UserRole.query.get_or_404(role_id)
    
    # 检查是否有关联用户
    if role.users:  # 假设User模型有user_role_id外键
        flash('无法删除该角色，因为有用户正在使用', 'error')
        return redirect(url_for('get_roles'))
    
    db.session.delete(role)
    db.session.commit()
    flash('角色已删除', 'success')
    return redirect(url_for('get_roles'))

# ======================
# 模板渲染（需创建templates目录）
# ======================

# 角色列表模板（templates/roles.html）
@app.route('/roles.html')
def roles_template():
    roles = UserRole.query.all()
    return render_template('roles.html', roles=roles)

# ======================
# 错误处理
# ======================

@app.errorhandler(404)
def not_found(error):
    if request.is_json:
        return jsonify({'error': '资源未找到'}), 404
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(error):
    if request.is_json:
        return jsonify({'error': '服务器内部错误'}), 500
    flash('服务器发生错误，请联系管理员', 'error')
    return redirect(url_for('get_roles'))

# ======================
# 应用启动
# ======================

if __name__ == '__main__':
    app.run()
