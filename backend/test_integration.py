#!/usr/bin/env python3
"""
测试后端API与分析脚本的集成
"""

import sys
import os
from pathlib import Path

# 添加scripts目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'scripts'))

try:
    from makeup_analysis import MakeupAnalyzer
    print("✓ 成功导入MakeupAnalyzer")
    
    # 检查基准图片
    baseline_path = 'data/基准/素颜照.jpg'
    if os.path.exists(baseline_path):
        print(f"✓ 基准图片存在: {baseline_path}")
        
        # 尝试初始化分析器
        try:
            analyzer = MakeupAnalyzer(baseline_path)
            print("✓ 成功初始化分析器")
            
            # 检查是否有历史数据
            history_dir = 'data/历史'
            if os.path.exists(history_dir):
                history_files = [f for f in os.listdir(history_dir) if f.endswith('_analysis.json')]
                print(f"✓ 找到 {len(history_files)} 个历史分析文件")
                
                if history_files:
                    # 尝试读取一个历史文件
                    import json
                    sample_file = os.path.join(history_dir, history_files[0])
                    with open(sample_file, 'r', encoding='utf-8') as f:
                        sample_data = json.load(f)
                    print(f"✓ 成功读取历史文件，整体评分: {sample_data.get('overall_score', 'N/A')}")
                    
                    # 检查是否有妆后照用于测试
                    makeup_test_path = 'data/历史/20260227_妆后照_加急.jpg'
                    if os.path.exists(makeup_test_path):
                        print(f"✓ 找到测试妆后照: {makeup_test_path}")
                        
                        # 尝试进行分析（不保存结果）
                        try:
                            result = analyzer.analyze_makeup(makeup_test_path, save_results=False)
                            print(f"✓ 成功执行分析，整体评分: {result.get('overall_score', 'N/A')}")
                            print("✓ 分析脚本集成测试通过！")
                        except Exception as e:
                            print(f"✗ 分析过程中出错: {e}")
                    else:
                        print("⚠ 未找到测试妆后照，跳过分析测试")
                else:
                    print("⚠ 没有历史分析文件")
            else:
                print("⚠ 历史目录不存在")
                
        except Exception as e:
            print(f"✗ 初始化分析器失败: {e}")
    else:
        print(f"✗ 基准图片不存在: {baseline_path}")
        
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    print(f"当前Python路径: {sys.path}")