/* 美妆检测助手 - 前端交互脚本 */

// 应用状态
const AppState = {
    files: [], // 已上传的文件列表
    uploadType: 'both', // 上传类型：both, bareface, makeup
    analysisResult: null, // 分析结果
    isAnalyzing: false, // 是否正在分析中
};

// DOM元素缓存
const DOM = {
    fileInput: document.getElementById('fileInput'),
    selectFilesBtn: document.getElementById('selectFilesBtn'),
    uploadZone: document.getElementById('uploadZone'),
    uploadProgress: document.getElementById('uploadProgress'),
    progressFill: document.getElementById('progressFill'),
    progressText: document.getElementById('progressText'),
    previewContainer: document.getElementById('previewContainer'),
    clearAllBtn: document.getElementById('clearAllBtn'),
    analyzeBtn: document.getElementById('analyzeBtn'),
    resultsPlaceholder: document.getElementById('resultsPlaceholder'),
    resultsContent: document.getElementById('resultsContent'),
    uploadTypeOptions: document.querySelectorAll('.type-option'),
    settingsBtn: document.getElementById('settingsBtn'),
    closeSettingsBtn: document.getElementById('closeSettingsBtn'),
    settingsPanel: document.getElementById('settingsPanel'),
    overlay: document.getElementById('overlay'),
};

// 初始化应用
function initApp() {
    // 绑定事件监听器
    bindEvents();
    
    // 更新UI状态
    updateUI();
    
    // 显示欢迎消息
    showMessage('欢迎使用美妆检测助手！请上传素颜和妆后照片开始分析。', 'info');
}

// 绑定所有事件监听器
function bindEvents() {
    // 文件选择按钮
    DOM.selectFilesBtn.addEventListener('click', () => DOM.fileInput.click());
    
    // 文件输入变化
    DOM.fileInput.addEventListener('change', handleFileSelect);
    
    // 拖放上传事件
    DOM.uploadZone.addEventListener('dragover', handleDragOver);
    DOM.uploadZone.addEventListener('dragleave', handleDragLeave);
    DOM.uploadZone.addEventListener('drop', handleDrop);
    
    // 清空所有按钮
    DOM.clearAllBtn.addEventListener('click', clearAllFiles);
    
    // 分析按钮
    DOM.analyzeBtn.addEventListener('click', performAnalysis);
    
    // 上传类型选择
    DOM.uploadTypeOptions.forEach(option => {
        option.addEventListener('click', () => {
            const type = option.dataset.type;
            setUploadType(type);
        });
    });
    
    // 设置面板
    DOM.settingsBtn.addEventListener('click', openSettings);
    DOM.closeSettingsBtn.addEventListener('click', closeSettings);
    DOM.overlay.addEventListener('click', closeSettings);
}

// 处理文件选择
function handleFileSelect(event) {
    const files = Array.from(event.target.files);
    if (files.length > 0) {
        processFiles(files);
        DOM.fileInput.value = ''; // 重置文件输入
    }
}

// 处理拖放事件
function handleDragOver(event) {
    event.preventDefault();
    DOM.uploadZone.classList.add('drag-over');
    DOM.uploadZone.style.borderColor = 'var(--primary-red)';
}

function handleDragLeave(event) {
    event.preventDefault();
    DOM.uploadZone.classList.remove('drag-over');
    DOM.uploadZone.style.borderColor = '';
}

function handleDrop(event) {
    event.preventDefault();
    DOM.uploadZone.classList.remove('drag-over');
    DOM.uploadZone.style.borderColor = '';
    
    const files = Array.from(event.dataTransfer.files);
    if (files.length > 0) {
        processFiles(files);
    }
}

// 处理上传的文件
function processFiles(files) {
    const validFiles = [];
    const invalidFiles = [];
    
    files.forEach(file => {
        // 验证文件类型
        if (!file.type.startsWith('image/')) {
            invalidFiles.push({ file, reason: '不是图片文件' });
            return;
        }
        
        // 验证文件大小 (10MB)
        if (file.size > 10 * 1024 * 1024) {
            invalidFiles.push({ file, reason: '文件大小超过10MB' });
            return;
        }
        
        validFiles.push(file);
    });
    
    // 显示验证结果
    if (invalidFiles.length > 0) {
        const errorMsg = `${invalidFiles.length}个文件无效：${invalidFiles.map(f => `${f.file.name} (${f.reason})`).join(', ')}`;
        showMessage(errorMsg, 'error');
    }
    
    if (validFiles.length > 0) {
        // 添加到应用状态
        AppState.files.push(...validFiles);
        
        // 显示上传进度
        simulateUploadProgress(() => {
            // 上传完成
            showMessage(`成功上传${validFiles.length}张照片`, 'success');
            updateUI();
        });
    }
}

// 模拟上传进度（实际应用中应替换为真实的上传逻辑）
function simulateUploadProgress(onComplete) {
    DOM.uploadProgress.style.display = 'block';
    DOM.uploadZone.querySelector('.upload-content').style.display = 'none';
    
    let progress = 0;
    const interval = setInterval(() => {
        progress += 5 + Math.random() * 15;
        if (progress > 100) {
            progress = 100;
            clearInterval(interval);
            
            DOM.progressFill.style.width = '100%';
            DOM.progressText.textContent = '上传完成！';
            
            setTimeout(() => {
                DOM.uploadProgress.style.display = 'none';
                DOM.uploadZone.querySelector('.upload-content').style.display = 'flex';
                DOM.progressFill.style.width = '0%';
                if (onComplete) onComplete();
            }, 500);
        } else {
            DOM.progressFill.style.width = `${progress}%`;
            DOM.progressText.textContent = `上传中... ${Math.round(progress)}%`;
        }
    }, 100);
}

// 设置上传类型
function setUploadType(type) {
    AppState.uploadType = type;
    
    // 更新UI
    DOM.uploadTypeOptions.forEach(option => {
        if (option.dataset.type === type) {
            option.classList.add('active');
        } else {
            option.classList.remove('active');
        }
    });
    
    showMessage(`已切换到${getUploadTypeName(type)}模式`, 'info');
    updateUI();
}

// 获取上传类型名称
function getUploadTypeName(type) {
    const names = {
        'both': '素颜+妆后',
        'bareface': '仅素颜',
        'makeup': '仅妆后',
    };
    return names[type] || type;
}

// 清空所有文件
function clearAllFiles() {
    if (AppState.files.length === 0) {
        showMessage('暂无文件可清空', 'info');
        return;
    }
    
    if (confirm(`确定要清空所有${AppState.files.length}张照片吗？`)) {
        AppState.files = [];
        AppState.analysisResult = null;
        showMessage('已清空所有照片', 'success');
        updateUI();
    }
}

// 执行分析
function performAnalysis() {
    if (AppState.files.length === 0) {
        showMessage('请先上传照片', 'error');
        return;
    }
    
    // 检查是否满足分析条件
    const hasBareface = AppState.files.some(f => f.type.includes('image'));
    const hasMakeup = AppState.files.length >= 2;
    
    if (AppState.uploadType === 'both' && AppState.files.length < 2) {
        showMessage('请上传至少一张素颜照和一张妆后照', 'error');
        return;
    }
    
    // 设置分析状态
    AppState.isAnalyzing = true;
    updateUI();
    
    // 显示分析中状态
    DOM.analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 分析中...';
    DOM.analyzeBtn.disabled = true;
    
    // 模拟分析过程（实际应用中应调用后端API）
    setTimeout(() => {
        // 生成模拟分析结果
        generateMockAnalysisResult();
        
        // 重置分析状态
        AppState.isAnalyzing = false;
        
        // 更新UI
        updateUI();
        
        // 显示结果
        displayAnalysisResult();
        
        showMessage('分析完成！已生成详细报告', 'success');
    }, 2000);
}

// 生成模拟分析结果
function generateMockAnalysisResult() {
    // 基于首次分析结果生成模拟数据
    AppState.analysisResult = {
        overallScore: 7.7,
        timestamp: new Date().toISOString(),
        details: {
            skin: {
                score: 6.2,
                improvement: '肤色均匀度提升15%，轻微遮瑕效果',
                progress: 62
            },
            eyes: {
                score: 8.5,
                improvement: '眼妆明显，睫毛清晰度提升30%',
                progress: 85
            },
            lips: {
                score: 7.1,
                improvement: '唇色饱和度提升25%，轮廓更清晰',
                progress: 71
            },
            cheeks: {
                score: 5.8,
                improvement: '腮红效果微弱，可尝试更明显色彩',
                progress: 58
            },
            brows: {
                score: 9.2,
                improvement: '眉形修饰效果显著，线条流畅',
                progress: 92
            }
        },
        recommendations: [
            '尝试更明显的眼妆色彩，增强眼部立体感',
            '腮红可适当加重，提升气色',
            '唇妆可尝试渐变效果，增强层次感',
            '整体妆容协调性良好，继续保持'
        ],
        comparisonData: {
            beforeImage: 'data/基准/素颜照.jpg',
            afterImage: 'data/历史/20260227_妆后照.jpg',
            heatmapGenerated: true
        }
    };
}

// 显示分析结果
function displayAnalysisResult() {
    if (!AppState.analysisResult) return;
    
    // 隐藏占位符，显示结果内容
    DOM.resultsPlaceholder.style.display = 'none';
    DOM.resultsContent.style.display = 'block';
    
    // 生成结果HTML
    DOM.resultsContent.innerHTML = generateResultsHTML();
}

// 生成结果HTML
function generateResultsHTML() {
    const result = AppState.analysisResult;
    
    return `
        <div class="result-card">
            <h3 class="result-card-title">整体评分</h3>
            <div class="result-score">${result.overallScore}/100</div>
            <p>基于多维度AI分析，您的妆容变化指数为${result.overallScore}分</p>
        </div>
        
        <div class="result-card">
            <h3 class="result-card-title">各部位分析</h3>
            <div class="result-details">
                ${Object.entries(result.details).map(([key, detail]) => `
                    <div class="detail-item">
                        <div class="detail-label">${getDetailLabel(key)}</div>
                        <div class="detail-value">${detail.score}/100</div>
                        <div class="detail-progress">
                            <div class="detail-progress-fill" style="width: ${detail.progress}%"></div>
                        </div>
                        <p class="detail-hint">${detail.improvement}</p>
                    </div>
                `).join('')}
            </div>
        </div>
        
        <div class="result-card">
            <h3 class="result-card-title">专业建议</h3>
            <ul style="padding-left: 20px; margin-top: var(--spacing-sm);">
                ${result.recommendations.map(rec => `<li style="margin-bottom: var(--spacing-xs);">${rec}</li>`).join('')}
            </ul>
        </div>
        
        <div class="result-card">
            <h3 class="result-card-title">对比分析</h3>
            <p>系统已生成可视化对比图，包含素颜与妆后并排展示及差异热力图。</p>
            <div style="margin-top: var(--spacing-md); display: flex; gap: var(--spacing-sm); flex-wrap: wrap;">
                <div style="flex: 1; min-width: 150px;">
                    <div style="background: var(--bg-dark); border-radius: var(--radius-small); padding: var(--spacing-sm); text-align: center;">
                        <i class="fas fa-image" style="font-size: 2rem; color: var(--text-muted); margin-bottom: var(--spacing-xs);"></i>
                        <p>素颜照</p>
                    </div>
                </div>
                <div style="flex: 1; min-width: 150px;">
                    <div style="background: var(--bg-dark); border-radius: var(--radius-small); padding: var(--spacing-sm); text-align: center;">
                        <i class="fas fa-sparkles" style="font-size: 2rem; color: var(--primary-yellow); margin-bottom: var(--spacing-xs);"></i>
                        <p>妆后照</p>
                    </div>
                </div>
                <div style="flex: 1; min-width: 150px;">
                    <div style="background: var(--bg-dark); border-radius: var(--radius-small); padding: var(--spacing-sm); text-align: center;">
                        <i class="fas fa-fire" style="font-size: 2rem; color: var(--primary-red); margin-bottom: var(--spacing-xs);"></i>
                        <p>差异热力图</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div style="text-align: center; margin-top: var(--spacing-xl);">
            <button class="btn-primary" id="downloadReportBtn" style="margin-right: var(--spacing-sm);">
                <i class="fas fa-download"></i> 下载完整报告
            </button>
            <button class="btn-secondary" id="shareResultsBtn">
                <i class="fas fa-share-alt"></i> 分享结果
            </button>
        </div>
    `;
}

// 获取部位标签
function getDetailLabel(key) {
    const labels = {
        'skin': '肌肤',
        'eyes': '眼部',
        'lips': '唇部',
        'cheeks': '脸颊',
        'brows': '眉部'
    };
    return labels[key] || key;
}

// 更新UI状态
function updateUI() {
    // 更新文件预览
    updateFilePreview();
    
    // 更新分析按钮状态
    updateAnalyzeButton();
    
    // 更新结果区域
    if (AppState.analysisResult && !AppState.isAnalyzing) {
        displayAnalysisResult();
    } else {
        DOM.resultsPlaceholder.style.display = 'block';
        DOM.resultsContent.style.display = 'none';
    }
}

// 更新文件预览
function updateFilePreview() {
    if (AppState.files.length === 0) {
        DOM.previewContainer.innerHTML = `
            <div class="empty-preview">
                <i class="fas fa-image"></i>
                <p>暂无照片，请先上传照片</p>
            </div>
        `;
        return;
    }
    
    // 创建预览网格
    DOM.previewContainer.innerHTML = `
        <div class="preview-grid" id="previewGrid"></div>
    `;
    
    const previewGrid = document.getElementById('previewGrid');
    
    // 为每个文件创建预览项
    AppState.files.forEach((file, index) => {
        const previewItem = createPreviewItem(file, index);
        previewGrid.appendChild(previewItem);
    });
}

// 创建单个预览项
function createPreviewItem(file, index) {
    const item = document.createElement('div');
    item.className = 'preview-item';
    item.dataset.index = index;
    
    // 创建缩略图（使用URL.createObjectURL）
    const imageUrl = URL.createObjectURL(file);
    
    // 格式化文件大小
    const fileSize = formatFileSize(file.size);
    
    item.innerHTML = `
        <img src="${imageUrl}" alt="${file.name}" class="preview-image">
        <div class="preview-info">
            <div class="preview-filename" title="${file.name}">${file.name}</div>
            <div class="preview-size">${fileSize}</div>
        </div>
        <button class="preview-remove" data-index="${index}" title="删除">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // 绑定删除事件
    const removeBtn = item.querySelector('.preview-remove');
    removeBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        removeFile(index);
    });
    
    // 点击预览项查看大图
    item.addEventListener('click', (e) => {
        if (!e.target.closest('.preview-remove')) {
            showImagePreview(imageUrl, file.name);
        }
    });
    
    return item;
}

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 删除文件
function removeFile(index) {
    if (index >= 0 && index < AppState.files.length) {
        const fileName = AppState.files[index].name;
        AppState.files.splice(index, 1);
        showMessage(`已删除文件: ${fileName}`, 'success');
        updateUI();
    }
}

// 显示图片预览（简易版）
function showImagePreview(imageUrl, fileName) {
    // 创建预览模态框
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.9);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 3000;
        padding: var(--spacing-md);
    `;
    
    modal.innerHTML = `
        <div style="position: relative; max-width: 90%; max-height: 90%;">
            <img src="${imageUrl}" alt="${fileName}" style="max-width: 100%; max-height: 80vh; border-radius: var(--radius-medium);">
            <div style="position: absolute; top: -40px; right: 0;">
                <button id="closePreviewBtn" style="background: var(--primary-red); border: none; border-radius: var(--radius-circle); width: 32px; height: 32px; color: white; font-size: 1.2rem; cursor: pointer;">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div style="color: white; text-align: center; margin-top: var(--spacing-sm);">${fileName}</div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // 绑定关闭事件
    const closeBtn = document.getElementById('closePreviewBtn');
    closeBtn.addEventListener('click', () => {
        document.body.removeChild(modal);
        URL.revokeObjectURL(imageUrl);
    });
    
    // 点击背景关闭
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            document.body.removeChild(modal);
            URL.revokeObjectURL(imageUrl);
        }
    });
    
    // ESC键关闭
    document.addEventListener('keydown', function closeOnEsc(e) {
        if (e.key === 'Escape') {
            document.body.removeChild(modal);
            URL.revokeObjectURL(imageUrl);
            document.removeEventListener('keydown', closeOnEsc);
        }
    });
}

// 更新分析按钮状态
function updateAnalyzeButton() {
    const canAnalyze = AppState.files.length >= (AppState.uploadType === 'both' ? 2 : 1);
    
    DOM.analyzeBtn.disabled = !canAnalyze || AppState.isAnalyzing;
    
    if (AppState.isAnalyzing) {
        DOM.analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 分析中...';
    } else {
        DOM.analyzeBtn.innerHTML = `
            <i class="fas fa-magic"></i>
            开始智能分析
            <span class="analyze-hint">${canAnalyze ? '点击开始分析' : '请先上传照片'}</span>
        `;
    }
}

// 设置面板相关功能
function openSettings() {
    DOM.settingsPanel.classList.add('active');
    DOM.overlay.classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeSettings() {
    DOM.settingsPanel.classList.remove('active');
    DOM.overlay.classList.remove('active');
    document.body.style.overflow = '';
}

// 显示消息
function showMessage(text, type = 'info') {
    // 移除现有消息
    const existingMsg = document.querySelector('.message');
    if (existingMsg) {
        existingMsg.remove();
    }
    
    // 创建新消息
    const message = document.createElement('div');
    message.className = `message ${type}`;
    
    const icon = type === 'success' ? 'check-circle' : 
                 type === 'error' ? 'exclamation-circle' : 'info-circle';
    
    message.innerHTML = `
        <i class="fas fa-${icon}"></i>
        <span>${text}</span>
    `;
    
    // 插入到主容器顶部
    const mainContainer = document.querySelector('.main-container');
    if (mainContainer.firstChild) {
        mainContainer.insertBefore(message, mainContainer.firstChild);
    } else {
        mainContainer.appendChild(message);
    }
    
    // 5秒后自动移除
    setTimeout(() => {
        if (message.parentNode) {
            message.style.opacity = '0';
            message.style.transition = 'opacity 0.5s ease';
            setTimeout(() => {
                if (message.parentNode) {
                    message.remove();
                }
            }, 500);
        }
    }, 5000);
}

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', initApp);

// 导出到全局作用域（用于开发调试）
window.AppState = AppState;
window.DOM = DOM;