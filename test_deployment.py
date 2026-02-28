#!/usr/bin/env python3
"""
部署前验证脚本
检查应用代码包完整性，确保部署无阻塞问题
"""

import os
import sys
import json
import subprocess

def check_file_exists(path, description):
    """检查文件是否存在"""
    if os.path.exists(path):
        print(f"✅ {description}: {path}")
        return True
    else:
        print(f"❌ {description}: {path} 不存在")
        return False

def check_directory_structure():
    """检查目录结构完整性"""
    print("=" * 60)
    print("部署前验证 - 目录结构检查")
    print("=" * 60)
    
    checks = []
    
    # 前端文件
    checks.append(check_file_exists("frontend/index.html", "前端主页面"))
    checks.append(check_file_exists("frontend/style.css", "前端样式表"))
    checks.append(check_file_exists("frontend/script.js", "前端交互脚本"))
    
    # 后端文件
    checks.append(check_file_exists("backend/app.py", "Flask主应用"))
    checks.append(check_file_exists("backend/api/index.py", "Vercel入口点"))
    checks.append(check_file_exists("backend/requirements.txt", "Python依赖文件"))
    checks.append(check_file_exists("backend/config.py", "配置文件"))
    checks.append(check_file_exists("backend/utils.py", "工具函数"))
    
    # 配置文件
    checks.append(check_file_exists("vercel.json", "Vercel配置文件"))
    checks.append(check_file_exists("requirements.txt", "根目录依赖文件"))
    
    # 示例数据
    checks.append(check_file_exists("sample_data/baseline_sample.jpg", "示例素颜照"))
    checks.append(check_file_exists("sample_data/makeup_sample1.jpg", "示例妆后照1"))
    checks.append(check_file_exists("sample_data/makeup_sample2.jpg", "示例妆后照2"))
    checks.append(check_file_exists("sample_data/README.md", "示例数据说明"))
    
    # 部署指南
    checks.append(check_file_exists("deployment_guide.md", "部署指南文档"))
    
    return all(checks)

def check_vercel_config():
    """验证vercel.json配置"""
    print("\n" + "=" * 60)
    print("Vercel配置验证")
    print("=" * 60)
    
    try:
        with open("vercel.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        # 检查必要字段
        required_fields = ["version", "builds", "routes"]
        for field in required_fields:
            if field in config:
                print(f"✅ 配置包含 {field}")
            else:
                print(f"❌ 配置缺少 {field}")
                return False
        
        # 检查构建配置
        builds = config.get("builds", [])
        python_build = any(b.get("src") == "backend/api/index.py" for b in builds)
        static_build = any(b.get("src") == "frontend/**" for b in builds)
        
        if python_build:
            print("✅ Python函数构建配置正确")
        else:
            print("❌ Python函数构建配置缺失或错误")
            
        if static_build:
            print("✅ 静态文件构建配置正确")
        else:
            print("❌ 静态文件构建配置缺失或错误")
        
        # 检查路由
        routes = config.get("routes", [])
        api_route = any(r.get("src") == "/api/(.*)" for r in routes)
        frontend_route = any(r.get("src") == "/" for r in routes)
        
        if api_route:
            print("✅ API路由配置正确")
        else:
            print("❌ API路由配置缺失")
            
        if frontend_route:
            print("✅ 前端路由配置正确")
        else:
            print("❌ 前端路由配置缺失")
        
        return python_build and static_build and api_route and frontend_route
        
    except json.JSONDecodeError as e:
        print(f"❌ vercel.json JSON解析错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 配置验证异常: {e}")
        return False

def check_python_imports():
    """检查Python模块导入"""
    print("\n" + "=" * 60)
    print("Python模块导入检查")
    print("=" * 60)
    
    # 添加backend目录到Python路径
    backend_path = os.path.join(os.getcwd(), "backend")
    if backend_path not in sys.path:
        sys.path.insert(0, backend_path)
    
    modules_to_check = [
        ("Flask", "flask"),
        ("Flask-CORS", "flask_cors"),
        ("Pillow", "PIL"),
        ("numpy", "numpy"),
        ("cv2", "cv2"),
        ("skimage", "skimage"),
    ]
    
    all_ok = True
    for display_name, module_name in modules_to_check:
        try:
            __import__(module_name)
            print(f"✅ {display_name} 可导入")
        except ImportError as e:
            print(f"⚠️  {display_name} 导入警告: {e}")
            # 不强制要求所有模块，因为部署时会安装
        except Exception as e:
            print(f"❌ {display_name} 导入错误: {e}")
            all_ok = False
    
    return all_ok

def check_sample_data_size():
    """检查示例图片大小"""
    print("\n" + "=" * 60)
    print("示例图片大小检查")
    print("=" * 60)
    
    max_size_mb = 5  # 最大推荐大小
    
    sample_files = [
        "sample_data/baseline_sample.jpg",
        "sample_data/makeup_sample1.jpg",
        "sample_data/makeup_sample2.jpg",
    ]
    
    all_ok = True
    for file_path in sample_files:
        if os.path.exists(file_path):
            size_bytes = os.path.getsize(file_path)
            size_mb = size_bytes / (1024 * 1024)
            if size_mb > max_size_mb:
                print(f"⚠️  {file_path}: {size_mb:.1f}MB (超过{max_size_mb}MB，可能影响上传)")
                all_ok = False
            else:
                print(f"✅ {file_path}: {size_mb:.1f}MB")
        else:
            print(f"❌ {file_path}: 文件不存在")
            all_ok = False
    
    return all_ok

def run_quick_flask_test():
    """快速Flask启动测试"""
    print("\n" + "=" * 60)
    print("Flask应用启动测试")
    print("=" * 60)
    
    # 检查app.py是否存在
    if not os.path.exists("backend/app.py"):
        print("❌ backend/app.py 不存在，跳过启动测试")
        return False
    
    # 尝试导入Flask应用
    try:
        # 临时修改sys.path
        import sys
        sys.path.insert(0, "backend")
        
        # 导入应用
        from app import app as flask_app
        
        print("✅ Flask应用导入成功")
        
        # 检查路由
        routes = [str(rule) for rule in flask_app.url_map.iter_rules()]
        required_routes = ["/", "/api/upload", "/api/analyze", "/api/history"]
        
        print(f"✅ 应用包含 {len(routes)} 个路由")
        for route in required_routes:
            if any(route in r for r in routes):
                print(f"✅ 路由 {route} 存在")
            else:
                print(f"⚠️  路由 {route} 未找到")
        
        return True
        
    except ImportError as e:
        print(f"❌ Flask应用导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ Flask测试异常: {e}")
        return False

def main():
    """主验证流程"""
    print("化妆检测Web应用部署前验证")
    print("当前工作目录:", os.getcwd())
    print()
    
    # 检查是否在app目录下
    if not os.path.exists("frontend") or not os.path.exists("backend"):
        print("⚠️  警告: 似乎不在应用根目录，请切换到包含frontend和backend的目录")
        print("建议: cd /path/to/app")
        # 尝试自动切换到上级目录
        if os.path.exists("app"):
            os.chdir("app")
            print("已切换到 app/ 目录")
        else:
            print("未找到app目录，验证可能失败")
    
    all_passed = True
    
    # 执行各项检查
    if not check_directory_structure():
        all_passed = False
    
    if not check_vercel_config():
        all_passed = False
    
    if not check_python_imports():
        all_passed = False
    
    if not check_sample_data_size():
        all_passed = False
    
    # 可选：Flask启动测试（可能因依赖缺失失败）
    try:
        if not run_quick_flask_test():
            print("⚠️  Flask启动测试未通过，但可能因缺少依赖，部署时会安装")
    except Exception as e:
        print(f"⚠️  Flask测试跳过: {e}")
    
    print("\n" + "=" * 60)
    print("验证结果汇总")
    print("=" * 60)
    
    if all_passed:
        print("🎉 所有关键检查通过！应用代码包完整，可以部署到Vercel。")
        print("\n下一步：")
        print("1. 将整个app目录打包为ZIP文件")
        print("2. 按照 deployment_guide.md 指南部署到Vercel")
        print("3. 分享链接给团队成员")
        return 0
    else:
        print("⚠️  部分检查未通过，请修复问题后再部署。")
        print("\n常见问题解决：")
        print("- 缺少文件：从原始项目复制")
        print("- vercel.json配置错误：参考 deployment_guide.md 中的正确配置")
        print("- 图片过大：使用图片压缩工具缩小尺寸")
        return 1

if __name__ == "__main__":
    sys.exit(main())