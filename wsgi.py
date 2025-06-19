#!/usr/bin/env python
"""生产环境WSGI入口"""
import os
from dotenv import load_dotenv
from app import create_app

# 加载环境变量
load_dotenv()

# 创建生产环境应用实例
app = create_app(os.getenv('FLASK_ENV') or 'production')

if __name__ == '__main__':
    # 直接运行时使用开发服务器
    app.run()
