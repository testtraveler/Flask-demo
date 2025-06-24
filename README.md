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
python -m unittest tests.test_services.test_location_service
```

## 层级设计


1. Database (数据存储层)

    职责：纯数据库表结构和SQL操作，由ORM（如SQLAlchemy）自动映射。

2. Model (数据模型层)

    职责：封装数据库表的Python对象表示，处理数据完整性和基础验证。
    
3. Schema (数据交换层)

    职责：定义API请求/响应的数据结构，隔离外部世界与内部模型。
   （使用Pydantic）

4. Service (业务逻辑层)

    职责：处理核心业务逻辑，协调Model和外部服务。
        处理业务规则（如默认角色分配）。
        调用外部服务（如密码哈希、短信验证）。
        不直接处理HTTP。

5. Route (API端点层)

    职责：定义HTTP路由，调用Service，返回标准化响应。
    FastAPI
        仅处理HTTP相关逻辑（状态码、异常包装）。
        依赖注入（如数据库会话）。

6. API (接口表现层)

    职责：对外暴露的API规范（OpenAPI/Swagger文档），由Route层自动生成。
        通过FastAPI的 router 和 response_model 自动生成文档。


层级依赖关系

flowchart LR
  API --> Route --> Controller --> Model --> Database
  Schema --> Controller
  Schema --> Route

    单向依赖：高层可依赖低层，反之禁止（如Model不感知Controller）。
    Schema为中心：隔离输入/输出与内部Model。
    Controller为核心：协调业务逻辑，但不耦合HTTP或数据库细节。
