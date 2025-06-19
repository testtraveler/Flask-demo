from .config import Config
from .development import DevelopmentConfig
from .production import ProductionConfig
from .testing import TestingConfig

# 配置映射表，便于通过环境变量选择配置
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig  # 默认开发环境
}
