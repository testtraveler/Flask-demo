#!/bin/bash
# 创建项目目录结构
# mkdir -p elderly_care_service
# cd elderly_care_service

# 创建应用目录
mkdir -p app
mkdir -p app/models
mkdir -p app/schemas
mkdir -p app/controllers
mkdir -p app/routes
mkdir -p app/config
mkdir -p app/templates
mkdir -p app/api

# 创建其他必要目录
mkdir -p tests
mkdir -p docs
mkdir -p logs
mkdir -p migrations

# 创建空文件
touch app/__init__.py
touch app/models/__init__.py
touch app/schemas/__init__.py
touch app/controllers/__init__.py
touch app/routes/__init__.py
touch app/config/__init__.py
touch app/api/__init__.py
touch .env
touch .gitignore
touch requirements.txt
touch README.md
touch run.py

echo "项目目录结构已创建完成！"
