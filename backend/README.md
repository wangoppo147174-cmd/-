# 化妆检测Web应用后端API

基于Flask的RESTful API，为化妆检测Web应用提供真实分析能力。

## 功能特性

- **图片上传**：支持素颜照和妆后照上传（素颜照可选，未提供时使用默认基准）
- **妆容分析**：调用现有分析脚本，量化面部各区域化妆变化
- **历史查询**：查看过往分析记录
- **批量支持**：支持一次上传多张妆后照
- **跨域支持**：配置CORS，方便前端调用

## API端点

### 根路径
- `GET /` - 服务状态信息

### 图片上传
- `POST /api/upload` - 上传图片到临时目录
  - 参数（form-data）：
    - `baseline`: 素颜照文件（可选）
    - `makeup`: 妆后照文件（必需）
  - 返回：上传结果，包含文件路径

### 妆容分析
- `POST /api/analyze` - 分析化妆效果
  - 参数（JSON）：
    - `makeup_path`: 妆后照路径（必需）
    - `baseline_path`: 素颜照路径（可选）
    - `save_results`: 是否保存结果（默认true）
    - `cleanup`: 是否清理临时文件（默认true）
  - 返回：完整分析结果

### 一站式服务
- `POST /api/upload_and_analyze` - 上传并立即分析
  - 参数（form-data）：
    - `baseline`: 素颜照文件（可选）
    - `makeup`: 妆后照文件（必需）
  - 查询参数：
    - `save_results`: 是否保存结果（默认true）
  - 返回：分析结果，包含session_id

### 历史查询
- `GET /api/history` - 获取历史分析结果
  - 查询参数：
    - `limit`: 返回数量限制（默认10）
    - `offset`: 偏移量（默认0）
    - `date`: 按日期筛选（格式：YYYY-MM-DD）
  - 返回：历史结果列表

- `GET /api/history/<filename>` - 获取特定历史文件详情

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 准备基准图片
确保 `data/基准/素颜照.jpg` 存在，或通过API上传。

### 3. 启动开发服务器
```bash
python app.py
```
默认地址：http://localhost:5000

### 4. 测试API
```bash
# 使用curl测试
curl http://localhost:5000/

# 上传图片测试
curl -X POST -F "makeup=@妆后照.jpg" http://localhost:5000/api/upload_and_analyze
```

## 部署

### Vercel部署（推荐）

1. **准备文件**：
   - `api/index.py` - Vercel入口点
   - `vercel.json` - Vercel配置
   - `requirements.txt` - Python依赖

2. **部署步骤**：
   ```bash
   # 安装Vercel CLI
   npm install -g vercel
   
   # 登录
   vercel login
   
   # 部署
   vercel --prod
   ```

3. **环境变量**（可选）：
   - `SECRET_KEY` - Flask密钥
   - `BASELINE_IMAGE_PATH` - 自定义基准图片路径

### 传统服务器部署

1. **使用Gunicorn**：
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

2. **使用Docker**：
   ```dockerfile
   FROM python:3.9-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]
   ```

## 文件结构

```
app/backend/
├── app.py              # Flask主应用
├── api/
│   └── index.py       # Vercel入口点
├── config.py          # 配置类
├── utils.py           # 工具函数
├── requirements.txt   # Python依赖
├── vercel.json        # Vercel配置
└── README.md          # 本文档
```

## 注意事项

1. **临时文件**：上传的图片默认保存在 `temp/uploads/`，分析完成后自动清理（可配置）
2. **历史数据**：分析结果保存在 `data/历史/` 目录，格式为JSON
3. **错误处理**：API返回标准HTTP状态码和错误信息
4. **安全建议**：生产环境应限制CORS来源、使用HTTPS、设置合适的文件大小限制

## 故障排除

### 导入分析脚本失败
- 确保 `scripts/makeup_analysis.py` 存在且可导入
- 检查Python路径设置

### 图片上传失败
- 检查文件格式（支持png、jpg、jpeg、gif）
- 检查文件大小（默认最大16MB）
- 确保上传目录有写入权限

### 分析过程出错
- 确认基准图片存在且格式正确
- 检查是否有足够内存处理图片
- 查看服务器日志获取详细错误信息

## 版本历史

- v1.0.0 (2026-02-28): 初始版本，提供基本API功能