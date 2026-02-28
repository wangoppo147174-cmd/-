# 化妆检测Web应用部署指南

## 概述

本指南将帮助你将化妆检测Web应用部署到Vercel平台，以便通过手机浏览器访问并分享给团队。应用包含：
- **前端界面**：美图秀秀风格的响应式网页，支持批量上传、图片预览、结果展示
- **后端API**：Flask服务，集成妆容分析算法，提供真实分析能力
- **完整功能**：上传素颜/妆后照、查看量化分析报告、浏览历史记录

**预计部署时间**：20-40分钟（首次部署），后续更新仅需2分钟

## 部署前准备

### 1. 获取应用代码包
确保你已下载完整的应用代码包，包含以下目录结构：
```
化妆检测Web应用.zip
├── frontend/          # 前端界面文件
│   ├── index.html
│   ├── style.css
│   └── script.js
├── backend/           # 后端API代码
│   ├── app.py
│   ├── api/
│   ├── utils.py
│   ├── config.py
│   └── requirements.txt
├── sample_data/       # 示例图片（用于快速测试）
│   ├── baseline_sample.jpg
│   ├── makeup_sample1.jpg
│   └── makeup_sample2.jpg
├── vercel.json        # Vercel平台配置文件
└── deployment_guide.md # 本文档
```

### 2. 注册Vercel账号（如未注册）
- 访问 [vercel.com](https://vercel.com)
- 点击"Sign Up"，推荐使用GitHub账号关联（最方便）
- 完成邮箱验证

### 3. 安装Vercel CLI（可选，网页部署可不安装）
如需命令行部署，执行：
```bash
npm install -g vercel
```

## 分步部署指南（Vercel网页控制台）

### 步骤1：登录Vercel控制台
1. 打开浏览器访问 [vercel.com](https://vercel.com)
2. 点击右上角"Log In"登录账号
3. 进入Dashboard（控制台主页）

**截图示意**：登录后你会看到"Add New..."按钮和项目列表区域。

### 步骤2：创建新项目
1. 点击"Add New..." → "Project"
2. 如果你已将代码托管到GitHub/GitLab/Bitbucket，可以从仓库导入（推荐）
3. **或选择"Drag & Drop"直接上传代码包**：
   - 点击"Drag & Drop"区域
   - 将本地的`化妆检测Web应用.zip`文件拖入，或点击选择文件上传
   - Vercel会自动解压并识别项目结构

### 步骤3：配置项目设置
上传后，Vercel会检测到Python项目并自动配置：

1. **项目名称**：系统生成（如`makeup-detection-web`），可改为更易记的名称
2. **框架预设**：保持"Other"（Vercel会自动识别）
3. **根目录**：保持默认（因为代码包根目录已包含所有文件）
4. **构建命令**：留空（Vercel会自动安装依赖并部署）
5. **输出目录**：留空（静态文件自动服务）

**关键配置检查**：
- ✅ 确保`vercel.json`文件被正确识别
- ✅ 确保`requirements.txt`在根目录
- ✅ 确保`api/index.py`存在（Vercel Python函数入口）

### 步骤4：环境变量（可选）
应用无需必须的环境变量，但如需自定义可添加：
1. 点击"Environment Variables"
2. 添加以下变量（非必需）：
   - `SECRET_KEY`: 任意字符串（用于Flask会话安全）
   - `BASELINE_IMAGE_PATH`: 自定义基准图片路径（默认使用`data/基准/素颜照.jpg`）

### 步骤5：部署
1. 点击"Deploy"按钮
2. Vercel将开始自动构建，过程约1-3分钟
3. 构建过程中可在日志面板查看进度，首次部署会安装Python依赖（Flask、OpenCV等）

### 步骤6：获取访问链接
部署成功后：
1. 页面显示"Congratulations! Your deployment is ready."
2. 你会看到两个链接：
   - **Production URL**：如 `https://makeup-detection-web.vercel.app`（正式环境）
   - **Preview URL**：如 `https://makeup-detection-web-git-main.vercel.app`（预览环境）
3. 点击链接即可在浏览器中打开应用

**截图示意**：部署成功页面显示绿色成功标志和访问链接。

## 本地测试（部署前验证）

为确保代码包完整，建议先在本地模拟测试：

### 1. 解压代码包
```bash
unzip 化妆检测Web应用.zip -d makeup-app
cd makeup-app
```

### 2. 启动后端服务
```bash
cd backend
pip install -r requirements.txt
python app.py
```
后端启动后访问 http://localhost:5000 应看到欢迎信息。

### 3. 测试前端
用浏览器直接打开 `frontend/index.html`，或使用Python简单HTTP服务器：
```bash
cd frontend
python -m http.server 8000
```
访问 http://localhost:8000 查看界面。

### 4. 完整联调测试
1. 确保后端运行在 http://localhost:5000
2. 修改前端`script.js`中的`API_BASE_URL`为`http://localhost:5000/api`
3. 上传示例图片测试分析功能

## 使用Vercel CLI部署（替代网页方案）

若习惯命令行，可执行：

```bash
# 1. 解压代码包
unzip 化妆检测Web应用.zip -d makeup-app
cd makeup-app

# 2. 登录Vercel
vercel login

# 3. 初始化部署
vercel

# 4. 根据提示操作：
#   - 选择项目范围（一般选个人）
#   - 项目名称（回车用默认）
#   - 目录（回车用当前目录）
#   - 自动检测配置（回车确认）

# 5. 部署到生产环境
vercel --prod
```

## 应用使用指南

### 首次访问
1. 用手机或电脑浏览器打开部署后的链接（如 `https://makeup-detection-web.vercel.app`）
2. 界面加载后显示美图秀秀风格主页
3. 功能区域：
   - **上传区**：可同时选择多张素颜照和妆后照
   - **预览区**：上传后缩略图展示，支持删除
   - **分析区**：点击"智能分析"开始处理

### 快速测试
1. 点击"使用示例图片"（如已集成此功能）
2. 或使用`sample_data/`中的图片手动上传：
   - 素颜照：`baseline_sample.jpg`
   - 妆后照：`makeup_sample1.jpg`
3. 等待10-30秒分析完成，查看报告

### 核心功能
- **批量上传**：支持一次性选择多张妆后照，分别对比同一基准
- **量化报告**：面部10区域评分、整体变化指数、前后对比图
- **历史记录**：自动保存每次分析，可随时回溯
- **趋势图表**：可视化展示化妆技巧进步曲线

## 常见问题与解决

### Q1: 部署失败，错误提示"ModuleNotFoundError: No module named 'flask'"
**原因**：Vercel未正确安装Python依赖
**解决**：
1. 确认`requirements.txt`在根目录
2. 在Vercel项目设置中，选择"Build & Development Settings"
3. 将"Build Command"设为 `pip install -r requirements.txt`
4. 重新部署

### Q2: 访问页面显示"404 Not Found"
**原因**：路由配置问题
**解决**：
1. 确认`vercel.json`文件内容正确（见下文配置检查）
2. 静态文件应能通过根路径访问
3. API请求应重写到`api/index.py`

### Q3: 图片上传失败，提示"File too large"
**原因**：Vercel默认文件大小限制10MB
**解决**：
1. 在`vercel.json`中添加：
   ```json
   {
     "functions": {
       "api/index.py": {
         "maxDuration": 30,
         "memory": 1024,
         "maxRequestBodySize": 15728640
       }
     }
   }
   ```
2. 重新部署

### Q4: 分析过程超时（超过10秒）
**原因**：Vercel免费版函数超时时间10秒，复杂分析可能超时
**解决**：
1. 优化图片大小（上传前压缩到1MB以内）
2. 在`vercel.json`中增加`maxDuration`到30秒（Pro版支持）
3. 或考虑简化分析算法

### Q5: 手机浏览器打开界面错乱
**原因**：CSS未正确加载
**解决**：
1. 检查网络，确保所有静态文件可访问
2. 清除浏览器缓存
3. 确认前端文件路径正确

## 配置检查清单

### vercel.json 正确配置
```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python",
      "config": { "runtime": "python3.9" }
    },
    {
      "src": "frontend/**",
      "use": "@vercel/static"
    }
  ],
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "api/index.py"
    },
    {
      "src": "/(.*)",
      "dest": "frontend/$1",
      "continue": true
    },
    {
      "src": "/",
      "dest": "frontend/index.html"
    }
  ]
}
```

### requirements.txt 必要依赖
```
Flask==2.3.3
Flask-CORS==4.0.0
Werkzeug==2.3.7
Pillow==10.0.0
numpy==1.24.3
opencv-python-headless==4.8.1.78
scikit-image==0.21.0
```

## 后续维护与更新

### 更新代码
1. 本地修改代码后，重新打包为ZIP
2. 在Vercel控制台选择对应项目
3. 点击"Deployments" → "Redeploy"
4. 上传新ZIP文件或从Git仓库同步

### 查看日志
1. 在Vercel项目控制台选择"Logs"
2. 可查看实时请求、错误、构建日志
3. 调试API问题时特别有用

### 团队分享
1. 在Vercel项目设置中添加团队成员邮箱
2. 设置权限（可编辑或仅查看）
3. 分享Production URL给团队使用

## 故障排查联系

如遇到本指南未涵盖的问题：
1. 查看Vercel官方文档：[Vercel Docs](https://vercel.com/docs)
2. 检查应用代码包中的`backend/README.md`（含技术细节）
3. 联系部署支持人员（如有）

---

**恭喜！** 至此你已成功部署化妆检测Web应用，可以开始在手机浏览器中使用，并与团队分享化妆技巧进步轨迹。

> 最后更新：2026年2月28日  
> 应用版本：v1.0.0