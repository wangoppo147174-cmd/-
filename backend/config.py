"""
后端配置
"""

import os

class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'makeup-detection-secret-key-2026'
    
    # 上传配置
    UPLOAD_FOLDER = 'temp/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # 分析配置
    BASELINE_IMAGE_PATH = 'data/基准/素颜照.jpg'
    HISTORY_DIR = 'data/历史'
    
    # 临时文件清理配置
    CLEANUP_MAX_AGE_HOURS = 24
    
    # CORS配置
    CORS_ORIGINS = ['*']  # 生产环境应该限制为具体域名
    
class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    
class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    UPLOAD_FOLDER = 'temp/test_uploads'

# 配置映射
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}