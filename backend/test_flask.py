#!/usr/bin/env python3
"""
测试Flask应用
"""

import sys
import os

# 添加scripts目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))

from app import app

def test_app():
    """测试Flask应用的基本功能"""
    
    # 创建测试客户端
    with app.test_client() as client:
        # 测试根路径
        print("测试根路径 / ...")
        response = client.get('/')
        print(f"状态码: {response.status_code}")
        print(f"响应数据: {response.get_json()}")
        print()
        
        # 测试历史API
        print("测试历史API /api/history ...")
        response = client.get('/api/history')
        print(f"状态码: {response.status_code}")
        data = response.get_json()
        print(f"返回历史记录数量: {data.get('count', 0)}")
        print(f"总数: {data.get('total', 0)}")
        print()
        
        # 测试分析API（无参数，应该返回错误）
        print("测试分析API /api/analyze (无参数)...")
        response = client.post('/api/analyze', json={})
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.get_json()}")
        print()
        
        print("Flask应用基本测试完成！")

if __name__ == '__main__':
    test_app()