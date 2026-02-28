"""
Vercel无服务器函数入口点
适配Flask应用以在Vercel Python运行时中运行
"""

import sys
import os

# 添加父目录到路径，以便导入app模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入Flask应用
from app import app

# Vercel需要这个变量
handler = app