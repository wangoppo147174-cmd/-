"""
后端工具函数
"""

import os
import shutil
import json
from datetime import datetime, timedelta
from pathlib import Path

def clean_old_uploads(upload_dir, max_age_hours=24):
    """
    清理超过指定时间的临时上传文件
    
    Args:
        upload_dir: 上传目录路径
        max_age_hours: 最大保留时间（小时）
    """
    if not os.path.exists(upload_dir):
        return
    
    now = datetime.now()
    cutoff_time = now - timedelta(hours=max_age_hours)
    
    removed_count = 0
    for filename in os.listdir(upload_dir):
        filepath = os.path.join(upload_dir, filename)
        
        # 获取文件修改时间
        mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
        
        if mtime < cutoff_time:
            try:
                os.remove(filepath)
                removed_count += 1
            except Exception as e:
                print(f"删除文件 {filepath} 失败: {e}")
    
    if removed_count > 0:
        print(f"清理了 {removed_count} 个过期临时文件")

def validate_image_file(filepath):
    """
    验证图片文件是否有效
    
    Args:
        filepath: 图片文件路径
        
    Returns:
        (bool, str): (是否有效, 错误信息)
    """
    if not os.path.exists(filepath):
        return False, "文件不存在"
    
    # 检查文件大小
    file_size = os.path.getsize(filepath)
    if file_size > 10 * 1024 * 1024:  # 10MB
        return False, "文件大小超过10MB限制"
    
    # 检查文件扩展名
    allowed_extensions = {'.png', '.jpg', '.jpeg', '.gif'}
    ext = Path(filepath).suffix.lower()
    if ext not in allowed_extensions:
        return False, f"不支持的文件类型 {ext}"
    
    # 可以添加更详细的图片验证（如通过PIL打开）
    try:
        from PIL import Image
        with Image.open(filepath) as img:
            img.verify()
        return True, "文件有效"
    except Exception as e:
        return False, f"图片文件损坏或格式无效: {e}"

def save_analysis_result(result, save_dir='data/历史'):
    """
    保存分析结果到文件（备用函数，如果分析脚本的保存功能有问题）
    
    Args:
        result: 分析结果字典
        save_dir: 保存目录
        
    Returns:
        str: 保存的文件路径
    """
    os.makedirs(save_dir, exist_ok=True)
    
    timestamp = result.get('timestamp', datetime.now().strftime('%Y%m%d_%H%M%S'))
    filename = f"{timestamp}_analysis.json"
    filepath = os.path.join(save_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    # 同时保存简要版本
    summary = {
        'timestamp': timestamp,
        'date': datetime.now().strftime('%Y-%m-%d'),
        'overall_score': result.get('overall_score', 0),
        'region_scores': {name: result['region_results'][name]['score'] 
                         for name in result['region_results']}
    }
    
    summary_filename = f"{timestamp}_summary.json"
    summary_filepath = os.path.join(save_dir, summary_filename)
    
    with open(summary_filepath, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    return filepath

def get_recent_history(limit=10, days=None):
    """
    获取最近的历史分析结果
    
    Args:
        limit: 返回结果数量限制
        days: 只返回最近N天的结果
        
    Returns:
        list: 历史结果列表
    """
    history_dir = 'data/历史'
    if not os.path.exists(history_dir):
        return []
    
    # 查找所有分析结果文件
    history_files = []
    for filename in os.listdir(history_dir):
        if filename.endswith('_analysis.json'):
            filepath = os.path.join(history_dir, filename)
            history_files.append(filepath)
    
    # 按文件名排序（假设文件名包含时间戳）
    history_files.sort(reverse=True)
    
    # 应用时间筛选
    if days:
        cutoff_date = datetime.now() - timedelta(days=days)
        filtered_files = []
        for filepath in history_files:
            # 从文件名中提取时间戳
            filename = Path(filepath).stem
            timestamp_str = filename.split('_')[0]  # 格式: YYYYMMDD
            
            try:
                file_date = datetime.strptime(timestamp_str, '%Y%m%d')
                if file_date >= cutoff_date:
                    filtered_files.append(filepath)
            except ValueError:
                # 如果文件名格式不对，跳过
                continue
        
        history_files = filtered_files
    
    # 应用数量限制
    history_files = history_files[:limit]
    
    # 读取文件内容
    results = []
    for filepath in history_files:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 添加文件路径信息
            data['_filepath'] = filepath
            results.append(data)
        except Exception as e:
            print(f"读取历史文件 {filepath} 时出错: {e}")
    
    return results