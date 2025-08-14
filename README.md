# 老年陪伴服务系统 - 后端服务

## 项目概述
本项目是一个基于Flask的老年陪伴服务系统后端，提供RESTful API接口和Web管理界面。系统包含用户管理、服务订单管理、陪伴者管理、健康指标监测等功能模块，旨在为老年人提供专业的陪伴服务。

## 技术栈

### 后端框架
- **Flask 2.3+** - 轻量级Web框架
- **Flask-SQLAlchemy** - ORM数据库操作
- **Flask-JWT-Extended** - JWT认证机制
- **Flask-RESTx** - RESTful API开发
- **Flask-CORS** - 跨域资源共享
- **Flask-Swagger** - API文档生成

### 数据库
- **MySQL 8.0+** - 主数据库
- **PyMySQL** - MySQL Python驱动
- **SQLAlchemy 2.0+** - ORM框架

### 数据验证与序列化
- **Pydantic** - 数据验证和序列化


### 测试框架
- **unittest** - 单元测试框架

### 开发工具
- **python-dotenv** - 环境变量管理
- **Flask-Migrate** - 数据库迁移

## 项目结构
```
app/
├── api/                    # REST API实现
│   ├── resources/         # API资源类
│   ├── namespaces.py      # API命名空间定义
│   └── __init__.py        # API初始化
├── configs/               # 配置管理
│   ├── config.py          # 基础配置
│   ├── development.py     # 开发环境配置
│   ├── production.py      # 生产环境配置
│   └── testing.py         # 测试环境配置
├── models/                # 数据库模型
│   ├── __init__.py        # 模型基类和导入
│   ├── user.py           # 用户模型
│   ├── service_order.py  # 服务订单模型
│   ├── companion.py      # 陪伴者模型
│   └── ...               # 其他业务模型
├── routes/                # Web路由
│   ├── __init__.py        # 路由注册
│   ├── user_route.py     # 用户管理路由
│   ├── auth_route.py     # 认证路由
│   └── ...               # 其他业务路由
├── schemas/               # 数据验证模式
│   ├── __init__.py        # Schema导入
│   ├── user_schema.py    # 用户数据验证
│   ├── auth_schema.py    # 认证数据验证
│   └── ...               # 其他业务Schema
├── services/              # 业务逻辑层
│   ├── __init__.py        # Service导入
│   ├── user_service.py   # 用户业务逻辑
│   ├── auth_service.py   # 认证业务逻辑
│   └── ...               # 其他业务Service
├── static/                # 静态资源
│   ├── css/              # 样式文件
│   └── js/               # JavaScript文件
├── templates/             # 前端模板
│   ├── base/             # 基础模板
│   ├── auth/             # 认证页面
│   ├── user/             # 用户管理页面
│   └── components/       # 组件模板
├── utils/                 # 工具函数
│   ├── security.py       # 安全相关工具
│   ├── response.py       # 响应工具
│   ├── validation.py     # 验证工具
│   └── initializer.py    # 初始化工具
└── db.py                 # 数据库配置
```

## 核心功能模块

### 1. 用户管理系统
- **用户角色**: admin(管理员)、customer(客户)、companion(陪伴者)、family(家属)
- **用户注册/登录**: 支持邮箱和手机号注册，JWT令牌认证
- **用户信息管理**: 完整的CRUD操作，支持密码重置

### 2. 服务订单管理
- **订单状态**: pending(待处理)、matched(已匹配)、in_progress(进行中)、unpaid(未付款)、completed(已完成)、cancelled(已取消)、failed(失败)
- **订单流程**: 从创建到完成的完整生命周期管理
- **服务类型**: 灵活的服务类型配置

### 3. 陪伴者管理
- **技能认证**: 陪伴者技能等级管理(Inexperienced/Competent/Skilled/Advanced/Expert)
- **服务评价**: 基于订单的评分和反馈系统
- **认证管理**: 专业证书和资质管理

### 4. 健康监测系统
- **设备注册**: 支持多种健康监测设备
- **健康指标**: 心率、血压、跌倒检测等
- **实时监控**: 健康数据的实时采集和存储

### 5. 位置服务
- **实时定位**: 用户和服务人员的位置追踪
- **订单关联**: 位置信息与服务订单的关联

### 6. 告警系统
- **告警类型**: System(系统)、Service(服务)、Billing(计费)、Security(安全)
- **严重程度**: Low(低)、Medium(中)、High(高)、Critical(严重)
- **告警处理**: 告警的触发和解决流程

## 数据库设计

### 核心表结构
- **users**: 用户基础信息表
- **user_roles**: 用户角色表
- **service_orders**: 服务订单表
- **companions**: 陪伴者信息表
- **health_metrics**: 健康指标表
- **alerts**: 告警信息表
- **locations**: 位置信息表
- **feedbacks**: 反馈评价表

### 特色功能
- **UUID支持**: 所有表都支持UUID作为唯一标识
- **外键约束**: 完整的外键关系保证数据一致性
- **时间戳**: 自动记录创建和更新时间
- **软删除**: 支持数据的安全删除

## API文档

### RESTful API
- **基础路径**: `/api`
- **文档地址**: `/api/docs` (Swagger UI)
- **认证方式**: Bearer Token (JWT)

### 主要API端点
```
认证相关:
POST   /api/auth/login          # 用户登录
POST   /api/auth/register       # 用户注册
POST   /api/auth/logout         # 用户登出

用户管理:
GET    /api/users               # 获取用户列表
POST   /api/users               # 创建用户
GET    /api/users/{uuid}        # 获取用户详情
PUT    /api/users/{uuid}        # 更新用户信息
DELETE /api/users/{uuid}        # 删除用户

服务订单:
GET    /api/service_orders      # 获取订单列表
POST   /api/service_orders      # 创建订单
GET    /api/service_orders/{uuid} # 获取订单详情
PUT    /api/service_orders/{uuid} # 更新订单
DELETE /api/service_orders/{uuid} # 删除订单

陪伴者管理:
GET    /api/companions          # 获取陪伴者列表
POST   /api/companions          # 创建陪伴者
GET    /api/companions/{uuid}   # 获取陪伴者详情
PUT    /api/companions/{uuid}   # 更新陪伴者信息
DELETE /api/companions/{uuid}   # 删除陪伴者

健康监测:
GET    /api/health_metrics      # 获取健康指标
POST   /api/health_metrics      # 创建健康记录
GET    /api/health_metrics/{uuid} # 获取健康详情

告警管理:
GET    /api/alerts              # 获取告警列表
POST   /api/alerts              # 创建告警
PUT    /api/alerts/{uuid}       # 更新告警状态
```

## 当前实现状态

### ✅ 已完成功能
1. **完整的数据库模型设计** - 15个核心业务模型
2. **RESTful API实现** - 所有业务模块的API接口
3. **数据验证Schema** - 完整的请求/响应数据验证
4. **业务逻辑层** - Service层的完整实现
5. **单元测试覆盖** - 65个测试文件，覆盖Model/Schema/Service/Route
6. **API文档** - 基于Swagger的自动文档生成
7. **基础Web界面** - 用户管理的后台界面
8. **数据库初始化** - 自动建表和初始数据

### ⚠️ 待完善功能
1. **JWT认证机制** - 当前存在实现问题，需要修复
2. **后台管理系统** - 仅完成用户管理页面，其他模块待开发
3. **前端界面优化** - 需要完善用户体验和界面设计
4. **权限控制** - 基于角色的访问控制(RBAC)待实现
5. **日志系统** - 需要完善操作日志和审计功能

### 🔧 技术债务
1. **JWT配置问题** - 需要修复JWT令牌的生成和验证
2. **错误处理** - 需要统一和完善错误处理机制
3. **性能优化** - 数据库查询和API响应优化
4. **安全加固** - 输入验证、SQL注入防护等

## 系统架构图
```mermaid
graph LR
    style A fill:#FFD700,stroke:#FFA500,stroke-width:2px,color:#333,font-weight:bold
    style B fill:#9370DB,stroke:#663399,stroke-width:2px,color:white
    style C fill:#20B2AA,stroke:#008B8B,stroke-width:2px,color:white
    style D fill:#20B2AA,stroke:#008B8B,stroke-width:2px,color:white
    style E fill:#20B2AA,stroke:#008B8B,stroke-width:2px,color:white
    style F fill:#3CB371,stroke:#2E8B57,stroke-width:2px,color:white
    style G fill:#4169E1,stroke:#191970,stroke-width:2px,color:white
    style H fill:#FF6347,stroke:#CD5C5C,stroke-width:2px,color:white
    style I fill:#F08080,stroke:#CD5C5C,stroke-width:2px,color:#333
    style J fill:#B22222,stroke:#8B0000,stroke-width:2px,color:white
    
    A[客户端] -->|HTTP请求| B[Flask应用]
    B --> C[认证模块]
    B --> D[API路由]
    B --> E[Web路由]
    C -->|JWT验证| F[用户服务]
    D --> G[RESTful API]
    E --> H[Web界面]
    F --> I[数据库接口]
    G --> I
    H --> I
    I --> J[(MySQL数据库)]
    
    classDef client fill:#FFD700,stroke:#FFA500,stroke-width:2px,color:#333,font-weight:bold;
    classDef flask fill:#9370DB,stroke:#663399,stroke-width:2px,color:white;
    classDef module fill:#20B2AA,stroke:#008B8B,stroke-width:2px,color:white;
    classDef service fill:#3CB371,stroke:#2E8B57,stroke-width:2px,color:white;
    classDef api fill:#4169E1,stroke:#191970,stroke-width:2px,color:white;
    classDef web fill:#FF6347,stroke:#CD5C5C,stroke-width:2px,color:white;
    classDef dbInterface fill:#F08080,stroke:#CD5C5C,stroke-width:2px,color:#333;
    classDef database fill:#B22222,stroke:#8B0000,stroke-width:2px,color:white;
    
    class A client;
    class B flask;
    class C,D,E module;
    class F service;
    class G api;
    class H web;
    class I dbInterface;
    class J database;
```

## 快速开始

### 环境要求
- Python 3.8+
- MySQL 8.0+

### 安装步骤


1. **创建虚拟环境**
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate     # Windows
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
flask init-db
```

4. **启动服务**
```bash
flask run
```

5. **单元测试**
```bash
python tests/run_tests.py  # 运行全部测试
```


### 访问地址
- **Web界面**: http://localhost:5000
- **API文档**: http://localhost:5000/api/docs
- **API接口**: http://localhost:5000/api

## 开发指南

### 代码规范
- 使用类型注解
- 编写完整的文档字符串
- 保持代码简洁和可读性

### 测试规范
- 每个功能模块都要有对应的测试
- 使用unittest进行单元测试
- 测试数据要独立，避免相互影响

### 提交规范
- 使用清晰的提交信息
- 每次提交只包含一个功能或修复
- 提交前运行测试确保通过




