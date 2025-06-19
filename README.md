# 老年陪伴服务系统

基于Flask的老年陪伴服务管理系统，为老年人提供便捷的服务预约、健康监测和陪伴服务。

## 功能特点

- **多角色用户系统**：老人、家属、陪伴者
- **服务订单管理**：创建、分配、状态跟踪
- **实时位置追踪与健康监测**
- **智能告警系统**：健康异常、位置异常
- **服务评价与反馈机制**
- **陪伴者技能管理**
- **陪伴者评分系统**：
  - 动态计算平均评分
  - 支持1-5星评分
  - 自动更新服务次数

## 技术栈

- **后端**：Python Flask
- **数据库**：MySQL (使用SQLAlchemy ORM)
- **API文档**：Swagger
- **前端模板**：Jinja2 + Bootstrap
- **认证**：Session + Cookies
- **日志**：Flask内置logger
- **测试**：pytest
- **部署**：WSGI + Gunicorn

## 详细项目结构

```
.
├── app
│   ├── api
│   │   ├── docs.py
│   │   └── __init__.py
│   ├── config
│   │   ├── config.py
│   │   ├── development.py
│   │   ├── __init__.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── controllers
│   │   ├── alert_controller.py
│   │   ├── auth_controller.py
│   │   ├── companion_controller.py
│   │   ├── health_controller.py
│   │   ├── __init__.py
│   │   └── order_controller.py
│   ├── db.py
│   ├── __init__.py
│   ├── models
│   │   ├── alert.py
│   │   ├── companion.py
│   │   ├── companion_skill.py
│   │   ├── device.py
│   │   ├── feedback.py
│   │   ├── health.py
│   │   ├── __init__.py
│   │   ├── location.py
│   │   ├── order.py
│   │   ├── order_status.py
│   │   ├── pet.py
│   │   ├── role.py
│   │   ├── service_type.py
│   │   └── user.py
│   ├── routes
│   │   ├── alert.py
│   │   ├── auth.py
│   │   ├── companion.py
│   │   ├── health.py
│   │   ├── __init__.py
│   │   ├── order.py
│   │   └── user.py
│   ├── schemas
│   │   ├── companion_schema.py
│   │   ├── health_schema.py
│   │   ├── __init__.py
│   │   ├── order_schema.py
│   │   └── user_schema.py
│   ├── static
│   │   └── css
│   │       ├── auth.css
│   │       ├── main.css
│   │       └── user.css
│   ├── templates
│   │   ├── auth
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── base.html
│   │   └── user
│   │       ├── dashboard.html
│   │       └── profile.html
│   └── utils
│       ├── auth.py
│       ├── __init__.py
│       ├── response.py
│       └── validation.py
├── create_project.sh
├── docs
├── logs
│   └── test.log
├── README.md
├── README.md.bak
├── requirements.txt
├── run.py
├── tests
└── wsgi.py
```

## 安装与运行

```bash
# 克隆仓库
git clone https://github.com/yourusername/elderly_care_service.git
cd elderly_care_service

# 安装依赖
pip install -r requirements.txt

# 运行应用
flask run
```

## 测试

```bash
python -m unittest tests.test_models.test_alert
```

## 贡献指南

欢迎贡献！请遵循以下步骤：
1. Fork 项目仓库
2. 创建特性分支
3. 提交更改
4. 创建Pull Request
