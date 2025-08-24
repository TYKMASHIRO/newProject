# 基于YOLO的智能表单填充系统

## 功能特色

这是一个结合了**YOLO目标检测**、**OCR文字识别**和**智能字段映射**的高级表单自动填充系统，具备以下特点：

- 🤖 **YOLO视觉识别**：自动检测网页中的表单元素
- 🔍 **OCR文字提取**：识别表单标签和周围文本
- 🧠 **智能字段映射**：基于多种信息源自动匹配字段
- 📊 **可视化结果**：生成检测结果的可视化图像
- ⚡ **混合识别**：结合传统DOM解析和视觉识别的优势

## 系统架构

```
CSV数据 → YOLO检测 → OCR识别 → 智能映射 → 自动填充
    ↓         ↓         ↓         ↓         ↓
  数据源   视觉识别   文字提取   字段匹配   表单填充
```

## 环境要求

### 基础环境
- Python 3.8+
- Chrome浏览器
- 至少4GB内存

### 必需依赖
- YOLO模型（YOLOv8）
- OpenCV
- Tesseract OCR
- Selenium WebDriver

## 安装指南

### 1. 安装Python依赖
```bash
pip install -r requirements_yolo.txt
```

### 2. 安装Tesseract OCR

#### Windows系统
1. 下载安装包：https://github.com/UB-Mannheim/tesseract/wiki
2. 安装到默认路径（通常是 `C:\Program Files\Tesseract-OCR\`）
3. 添加到系统PATH环境变量

#### macOS系统
```bash
brew install tesseract
```

#### Linux系统
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim
```

### 3. 下载中文语言包
如果需要识别中文文本，请下载中文语言包：
```bash
# 下载中文简体语言包
wget https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata
# 复制到Tesseract数据目录
```

## 使用方法

### 基本使用
```bash
python yolo_form_filler.py
```

### 高级用法

#### 1. 使用自定义YOLO模型
```python
from yolo_form_filler import YOLOFormFiller

# 使用自定义训练的模型
filler = YOLOFormFiller(model_path='custom_model.pt')
filler.auto_fill_with_vision()
```

#### 2. 单独使用各个组件
```python
# 只进行表单分析
form_analysis = filler.analyze_form_with_vision('form.html')

# 只进行字段映射
mappings = filler.intelligent_field_mapping(form_analysis, csv_columns)

# 可视化检测结果
filler.visualize_detection_results(image, form_analysis)
```

## 工作流程详解

### 1. 网页截图阶段
- 自动调整浏览器窗口大小
- 捕获完整页面截图
- 转换为OpenCV格式进行处理

### 2. YOLO检测阶段
- 使用YOLOv8模型检测表单元素
- 识别输入框、按钮、下拉框等控件
- 获取边界框坐标和置信度

### 3. 传统方法补充
- 使用Selenium DOM解析获取元素信息
- 提取ID、name、标签等属性
- 融合两种方法的检测结果

### 4. OCR文字识别
- 对每个检测到的元素周围区域进行OCR
- 提取标签文本和相关描述信息
- 支持中英文混合识别

### 5. 智能字段映射
- 基于多种信息源进行字段匹配：
  - HTML属性（id、name、placeholder）
  - 标签文本（label）
  - OCR识别的周围文本
  - YOLO检测的置信度
- 使用加权算法计算匹配分数

### 6. 自动填充执行
- 根据映射关系填充表单
- 支持多种输入类型（文本、下拉、单选等）
- 提供实时反馈和错误处理

## 配置选项

### 检测参数调整
```python
# 边界框重叠阈值
overlap_threshold = 0.5

# 字段映射置信度阈值  
mapping_threshold = 0.3

# OCR文本提取边距
ocr_margin = 50
```

### 关键词映射自定义
```python
keyword_mappings = {
    '姓名': ['name', '姓名', '用户名', '名字', 'username', 'fullname'],
    '电话': ['phone', '电话', '手机', 'tel', 'mobile', 'telephone'],
    # 添加更多映射关系...
}
```

## 输出文件说明

### 1. webpage_screenshot.jpg
- 完整的网页截图
- 用于调试和验证

### 2. detection_results.jpg  
- 带有检测框的可视化结果
- 绿色框：YOLO成功检测的元素
- 红色框：仅通过传统方法检测的元素

## 性能优化建议

### 1. 硬件要求
- **CPU**：推荐4核以上
- **内存**：至少4GB，推荐8GB+
- **GPU**：可选，但能显著提升YOLO推理速度

### 2. 软件优化
```python
# 使用GPU加速（如果可用）
import torch
if torch.cuda.is_available():
    model = YOLO('yolov8n.pt').cuda()

# 调整图像尺寸以提升速度
model.predict(image, imgsz=640)  # 较小尺寸更快
model.predict(image, imgsz=1280) # 较大尺寸更准确
```

## 故障排除

### 1. YOLO模型加载失败
**可能原因**：
- 网络连接问题
- 磁盘空间不足
- PyTorch版本不兼容

**解决方案**：
```bash
# 手动下载模型
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

# 检查PyTorch版本
pip install torch torchvision --upgrade
```

### 2. OCR识别效果差
**可能原因**：
- 图像质量低
- 字体过小或模糊
- 语言包缺失

**解决方案**：
```bash
# 安装更多语言包
sudo apt-get install tesseract-ocr-eng tesseract-ocr-chi-sim

# 调整OCR参数
pytesseract.image_to_string(image, config='--psm 6')
```

### 3. 字段映射不准确
**解决方案**：
- 调整匹配阈值
- 增加关键词映射
- 检查HTML结构

### 4. 内存不足
**解决方案**：
```python
# 释放YOLO模型内存
del model
torch.cuda.empty_cache()

# 处理大图像时分块处理
```

## 扩展开发

### 1. 自定义YOLO模型训练
```python
from ultralytics import YOLO

# 训练自定义模型
model = YOLO('yolov8n.yaml')
model.train(data='form_dataset.yaml', epochs=100)
```

### 2. 添加新的表单元素类型
```python
def handle_custom_element(self, element, value):
    """处理自定义表单元素"""
    if element.tag_name == 'custom-input':
        # 自定义处理逻辑
        pass
```

### 3. 集成其他OCR引擎
```python
# 使用PaddleOCR替代Tesseract
from paddleocr import PaddleOCR
ocr = PaddleOCR(use_angle_cls=True, lang='ch')
```

## 最佳实践

1. **数据准备**：确保CSV数据格式规范，字段名称清晰
2. **网页适配**：测试不同分辨率下的表单显示效果
3. **模型选择**：根据精度要求选择合适的YOLO模型
4. **参数调优**：根据实际表单特点调整检测和映射参数
5. **错误处理**：实现完善的异常捕获和恢复机制

## 技术支持

遇到问题时，请提供以下信息：
1. 系统环境（操作系统、Python版本）
2. 依赖包版本
3. 错误日志和截图
4. HTML表单结构示例

## 更新日志

- **v1.0**：基础YOLO检测功能
- **v1.1**：添加OCR文字识别
- **v1.2**：智能字段映射算法优化
- **v1.3**：可视化结果输出 