#!/usr/bin/env python3
"""
化妆检测Web应用后端API
基于Flask框架，提供图片上传、妆容分析、历史查询功能
"""

import os
import sys
import json
import uuid
import shutil
from datetime import datetime
from pathlib import Path

# 添加scripts目录到路径，以便导入makeup_analysis
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'scripts'))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

# 导入工具函数
from utils import clean_old_uploads, validate_image_file

# 尝试导入分析脚本
try:
    from makeup_analysis import MakeupAnalyzer
    ANALYSIS_AVAILABLE = True
except ImportError as e:
    print(f"警告：无法导入分析脚本，分析功能将不可用：{e}")
    ANALYSIS_AVAILABLE = False

# 初始化Flask应用
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB限制
app.config['UPLOAD_FOLDER'] = 'temp/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# 启用CORS（允许前端跨域访问）
CORS(app)

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('data/历史', exist_ok=True)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_baseline_image_path():
    """获取基准素颜照路径"""
    baseline_path = 'data/基准/素颜照.jpg'
    if os.path.exists(baseline_path):
        return baseline_path
    else:
        # 如果默认基准不存在，尝试使用最近上传的素颜照
        return None

@app.route('/')
def index():
    """API根目录，返回服务状态"""
    return jsonify({
        'service': 'Makeup Detection API',
        'version': '1.0',
        'status': 'running',
        'analysis_available': ANALYSIS_AVAILABLE,
        'endpoints': {
            'upload': '/api/upload (POST)',
            'analyze': '/api/analyze (POST)',
            'history': '/api/history (GET)'
        }
    })

@app.route('/api/upload', methods=['POST'])
def upload_images():
    """
    上传图片API
    接收素颜照和妆后照，保存到临时目录
    参数：
    - baseline: 素颜照文件（可选，如果未提供则使用默认基准）
    - makeup: 妆后照文件（必需）
    """
    
    # 清理旧的临时文件（24小时前的）
    clean_old_uploads(app.config['UPLOAD_FOLDER'], max_age_hours=24)
    
    # 检查是否有文件上传
    if 'baseline' not in request.files and 'makeup' not in request.files:
        return jsonify({'error': '没有上传文件'}), 400
    
    # 处理妆后照（必需）
    if 'makeup' not in request.files:
        return jsonify({'error': '请上传妆后照'}), 400
    
    makeup_file = request.files['makeup']
    if makeup_file.filename == '':
        return jsonify({'error': '妆后照文件名为空'}), 400
    
    # 处理素颜照（可选）
    baseline_file = None
    if 'baseline' in request.files:
        baseline_file = request.files['baseline']
        if baseline_file.filename == '':
            baseline_file = None
    
    # 生成唯一会话ID
    session_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 保存上传的文件
    upload_results = {
        'session_id': session_id,
        'timestamp': timestamp,
        'makeup_saved': False,
        'baseline_saved': False,
        'baseline_used_default': False
    }
    
    # 保存妆后照
    if makeup_file and allowed_file(makeup_file.filename):
        makeup_filename = f"{session_id}_{timestamp}_makeup{Path(makeup_file.filename).suffix}"
        makeup_path = os.path.join(app.config['UPLOAD_FOLDER'], makeup_filename)
        makeup_file.save(makeup_path)
        upload_results['makeup_saved'] = True
        upload_results['makeup_path'] = makeup_path
        upload_results['makeup_filename'] = makeup_filename
    else:
        return jsonify({'error': '妆后照文件类型不支持'}), 400
    
    # 保存素颜照（如果上传）
    baseline_path = None
    if baseline_file and baseline_file.filename != '' and allowed_file(baseline_file.filename):
        baseline_filename = f"{session_id}_{timestamp}_baseline{Path(baseline_file.filename).suffix}"
        baseline_path = os.path.join(app.config['UPLOAD_FOLDER'], baseline_filename)
        baseline_file.save(baseline_path)
        upload_results['baseline_saved'] = True
        upload_results['baseline_path'] = baseline_path
        upload_results['baseline_filename'] = baseline_filename
    else:
        # 使用默认基准
        default_baseline = get_baseline_image_path()
        if default_baseline and os.path.exists(default_baseline):
            baseline_path = default_baseline
            upload_results['baseline_used_default'] = True
            upload_results['baseline_path'] = baseline_path
        else:
            return jsonify({'error': '未上传素颜照且默认基准不存在'}), 400
    
    upload_results['success'] = True
    return jsonify(upload_results)

@app.route('/api/analyze', methods=['POST'])
def analyze_makeup():
    """
    分析化妆效果API
    参数（JSON格式）：
    - makeup_path: 妆后照路径（必需）
    - baseline_path: 素颜照路径（可选，如果未提供则使用默认基准）
    - save_results: 是否保存结果到历史目录（默认True）
    - cleanup: 分析完成后是否清理临时文件（默认True）
    """
    
    if not ANALYSIS_AVAILABLE:
        return jsonify({'error': '分析功能不可用，请检查后端配置'}), 503
    
    # 获取请求数据
    data = request.json
    if not data:
        return jsonify({'error': '请求数据应为JSON格式'}), 400
    
    makeup_path = data.get('makeup_path')
    baseline_path = data.get('baseline_path')
    save_results = data.get('save_results', True)
    cleanup = data.get('cleanup', True)
    
    if not makeup_path or not os.path.exists(makeup_path):
        return jsonify({'error': '妆后照路径无效或文件不存在'}), 400
    
    # 如果没有提供素颜照路径，使用默认基准
    if not baseline_path or not os.path.exists(baseline_path):
        baseline_path = get_baseline_image_path()
        if not baseline_path or not os.path.exists(baseline_path):
            return jsonify({'error': '素颜照路径无效且默认基准不存在'}), 400
    
    try:
        # 初始化分析器
        analyzer = MakeupAnalyzer(baseline_path)
        
        # 执行分析
        analysis_result = analyzer.analyze_makeup(makeup_path, save_results=save_results)
        
        # 清理临时文件
        if cleanup:
            try:
                # 如果是临时上传的文件（在temp/uploads目录），则删除
                if 'temp/uploads' in makeup_path:
                    os.remove(makeup_path)
                    print(f"已清理临时文件: {makeup_path}")
                
                if 'temp/uploads' in baseline_path and baseline_path != get_baseline_image_path():
                    os.remove(baseline_path)
                    print(f"已清理临时文件: {baseline_path}")
            except Exception as e:
                print(f"清理临时文件时出错: {e}")
        
        # 返回分析结果
        return jsonify({
            'success': True,
            'analysis_result': analysis_result,
            'result_saved': save_results
        })
        
    except Exception as e:
        print(f"分析过程中发生错误：{e}")
        return jsonify({'error': f'分析失败：{str(e)}'}), 500

@app.route('/api/upload_and_analyze', methods=['POST'])
def upload_and_analyze():
    """
    上传并立即分析API（一站式服务）
    接收素颜照和妆后照，直接进行分析并返回结果
    参数（form-data）：
    - baseline: 素颜照文件（可选）
    - makeup: 妆后照文件（必需）
    - save_results: 是否保存结果（默认True，通过查询参数或表单字段）
    """
    
    if not ANALYSIS_AVAILABLE:
        return jsonify({'error': '分析功能不可用，请检查后端配置'}), 503
    
    # 获取查询参数
    save_results = request.args.get('save_results', default='true').lower() == 'true'
    
    # 检查是否有文件上传
    if 'makeup' not in request.files:
        return jsonify({'error': '请上传妆后照'}), 400
    
    makeup_file = request.files['makeup']
    if makeup_file.filename == '':
        return jsonify({'error': '妆后照文件名为空'}), 400
    
    # 处理素颜照（可选）
    baseline_file = None
    if 'baseline' in request.files:
        baseline_file = request.files['baseline']
        if baseline_file.filename == '':
            baseline_file = None
    
    # 生成唯一文件名
    session_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 保存妆后照
    makeup_path = None
    if makeup_file and allowed_file(makeup_file.filename):
        makeup_filename = f"{session_id}_{timestamp}_makeup{Path(makeup_file.filename).suffix}"
        makeup_path = os.path.join(app.config['UPLOAD_FOLDER'], makeup_filename)
        makeup_file.save(makeup_path)
    else:
        return jsonify({'error': '妆后照文件类型不支持'}), 400
    
    # 保存素颜照或使用默认基准
    baseline_path = None
    if baseline_file and baseline_file.filename != '' and allowed_file(baseline_file.filename):
        baseline_filename = f"{session_id}_{timestamp}_baseline{Path(baseline_file.filename).suffix}"
        baseline_path = os.path.join(app.config['UPLOAD_FOLDER'], baseline_filename)
        baseline_file.save(baseline_path)
    else:
        # 使用默认基准
        default_baseline = get_baseline_image_path()
        if default_baseline and os.path.exists(default_baseline):
            baseline_path = default_baseline
        else:
            # 清理已保存的妆后照
            if makeup_path and os.path.exists(makeup_path):
                os.remove(makeup_path)
            return jsonify({'error': '未上传素颜照且默认基准不存在'}), 400
    
    try:
        # 初始化分析器
        analyzer = MakeupAnalyzer(baseline_path)
        
        # 执行分析
        analysis_result = analyzer.analyze_makeup(makeup_path, save_results=save_results)
        
        # 清理临时文件
        try:
            if 'temp/uploads' in makeup_path:
                os.remove(makeup_path)
            
            if baseline_path != get_baseline_image_path() and 'temp/uploads' in baseline_path:
                os.remove(baseline_path)
        except Exception as e:
            print(f"清理临时文件时出错（不影响分析结果）: {e}")
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'timestamp': timestamp,
            'analysis_result': analysis_result,
            'result_saved': save_results
        })
        
    except Exception as e:
        # 发生错误时清理临时文件
        try:
            if makeup_path and os.path.exists(makeup_path):
                os.remove(makeup_path)
            if baseline_path and baseline_path != get_baseline_image_path() and os.path.exists(baseline_path):
                os.remove(baseline_path)
        except Exception as cleanup_error:
            print(f"清理临时文件时出错: {cleanup_error}")
        
        print(f"上传并分析过程中发生错误：{e}")
        return jsonify({'error': f'分析失败：{str(e)}'}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """
    获取历史分析结果API
    参数（查询参数）：
    - limit: 返回结果数量限制（默认10）
    - offset: 偏移量（默认0）
    - date: 按日期筛选（格式：YYYY-MM-DD）
    """
    
    history_dir = 'data/历史'
    if not os.path.exists(history_dir):
        return jsonify({'history': [], 'count': 0})
    
    # 获取查询参数
    limit = request.args.get('limit', default=10, type=int)
    offset = request.args.get('offset', default=0, type=int)
    date_filter = request.args.get('date', default=None)
    
    # 查找所有分析结果文件
    history_files = []
    for filename in os.listdir(history_dir):
        if filename.endswith('_analysis.json'):
            filepath = os.path.join(history_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 应用日期筛选
                if date_filter:
                    # 从timestamp提取日期部分
                    timestamp = data.get('timestamp', '')
                    if timestamp.startswith(date_filter.replace('-', '')):
                        history_files.append((filepath, data))
                else:
                    history_files.append((filepath, data))
            except Exception as e:
                print(f"读取历史文件 {filename} 时出错：{e}")
    
    # 按时间戳排序（最新的在前）
    history_files.sort(key=lambda x: x[1].get('timestamp', ''), reverse=True)
    
    # 应用分页
    paginated_files = history_files[offset:offset + limit]
    
    # 提取结果数据
    history_results = []
    for filepath, data in paginated_files:
        # 简化数据，只返回关键信息
        simplified = {
            'timestamp': data.get('timestamp', ''),
            'baseline_image': data.get('baseline_image', ''),
            'makeup_image': data.get('makeup_image', ''),
            'overall_score': data.get('overall_score', 0),
            'file_path': filepath
        }
        history_results.append(simplified)
    
    return jsonify({
        'history': history_results,
        'count': len(history_results),
        'total': len(history_files),
        'limit': limit,
        'offset': offset
    })

@app.route('/api/history/<filename>', methods=['GET'])
def get_history_detail(filename):
    """获取特定历史分析结果的详细信息"""
    
    filepath = os.path.join('data/历史', filename)
    if not os.path.exists(filepath):
        return jsonify({'error': '文件不存在'}), 404
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': f'读取文件失败：{str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'API端点不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    # 开发模式运行
    print("启动化妆检测API服务...")
    print(f"分析功能可用: {ANALYSIS_AVAILABLE}")
    print(f"默认基准路径: {get_baseline_image_path()}")
    
    app.run(host='0.0.0.0', port=5000, debug=True)