#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于YOLO视觉识别的HTML表单自动填充脚本
功能：使用YOLO识别网页表单元素，智能匹配CSV数据并自动填充
"""

import cv2
import numpy as np # type: ignore
import csv
import time
import os
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from ultralytics import YOLO
import pytesseract
from PIL import Image, ImageDraw, ImageFont
import io

class YOLOFormFiller:
    """基于YOLO的智能表单填充器"""
    
    def __init__(self, model_path=None):
        """
        初始化YOLO模型和浏览器
        
        Args:
            model_path: YOLO模型路径，如果为None则使用预训练模型
        """
        print("正在初始化YOLO表单识别系统...")
        
        # 初始化浏览器
        self._init_browser()
        
        # 初始化YOLO模型
        self._init_yolo_model(model_path)
        
        # 初始化OCR
        self._init_ocr()
        
        print("✓ 系统初始化完成")
    
    def _init_browser(self):
        """初始化浏览器"""
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, 10)
    
    def _init_yolo_model(self, model_path):
        """初始化YOLO模型"""
        try:
            if model_path and os.path.exists(model_path):
                self.yolo_model = YOLO(model_path)
                print(f"✓ 加载自定义YOLO模型: {model_path}")
            else:
                # 使用预训练的YOLOv8模型
                self.yolo_model = YOLO('yolov8n.pt')
                print("✓ 加载预训练YOLOv8模型")
        except Exception as e:
            print(f"✗ YOLO模型加载失败: {str(e)}")
            print("将使用传统方法进行元素识别")
            self.yolo_model = None
    
    def _init_ocr(self):
        """初始化OCR"""
        try:
            # 测试OCR是否可用
            pytesseract.get_tesseract_version()
            self.ocr_available = True
            print("✓ OCR引擎初始化成功")
        except Exception as e:
            print(f"✗ OCR引擎初始化失败: {str(e)}")
            print("提示：请安装Tesseract OCR")
            self.ocr_available = False
    
    def load_csv_data(self, csv_file='data.csv'):
        """读取CSV文件数据"""
        data_list = []
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if any(value.strip() for value in row.values()):
                        data_list.append(dict(row))
            print(f"✓ 成功读取 {len(data_list)} 条数据")
            return data_list
        except Exception as e:
            print(f"✗ 读取CSV文件失败: {str(e)}")
            return []
    
    def capture_webpage_screenshot(self):
        """截取网页截图"""
        try:
            # 获取页面尺寸
            page_width = self.driver.execute_script("return document.body.scrollWidth")
            page_height = self.driver.execute_script("return document.body.scrollHeight")
            
            # 设置窗口大小
            self.driver.set_window_size(page_width, page_height)
            time.sleep(1)
            
            # 截取截图
            screenshot = self.driver.get_screenshot_as_png()
            
            # 转换为OpenCV格式
            image = Image.open(io.BytesIO(screenshot))
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            return cv_image, image
        except Exception as e:
            print(f"✗ 截图失败: {str(e)}")
            return None, None
    
    def detect_form_elements_with_yolo(self, image):
        """使用YOLO检测表单元素"""
        if self.yolo_model is None:
            return []
        
        try:
            # YOLO推理
            results = self.yolo_model(image)
            
            detected_elements = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # 获取边界框坐标
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # 获取类别名称
                        class_name = self.yolo_model.names[class_id]
                        
                        detected_elements.append({
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': float(confidence),
                            'class': class_name,
                            'center': [int((x1+x2)/2), int((y1+y2)/2)]
                        })
            
            print(f"✓ YOLO检测到 {len(detected_elements)} 个表单元素")
            return detected_elements
        except Exception as e:
            print(f"✗ YOLO检测失败: {str(e)}")
            return []
    
    def extract_text_with_ocr(self, image, bbox):
        """使用OCR提取文本"""
        if not self.ocr_available:
            return ""
        
        try:
            x1, y1, x2, y2 = bbox
            roi = image[y1:y2, x1:x2]
            
            # 预处理ROI
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            
            # 使用OCR提取文本
            text = pytesseract.image_to_string(gray, lang='chi_sim+eng').strip()
            return text
        except Exception as e:
            print(f"✗ OCR文本提取失败: {str(e)}")
            return ""
    
    def analyze_form_with_vision(self, html_file='test_form_html.html'):
        """使用视觉方法分析表单"""
        # 打开HTML文件
        html_path = os.path.abspath(html_file)
        file_url = f"file:///{html_path}"
        
        print(f"正在打开HTML表单: {html_file}")
        self.driver.get(file_url)
        time.sleep(3)  # 等待页面完全加载
        
        # 截取页面截图
        cv_image, pil_image = self.capture_webpage_screenshot()
        if cv_image is None:
            return []
        
        # 保存截图用于调试
        cv2.imwrite('webpage_screenshot.jpg', cv_image)
        print("✓ 已保存网页截图: webpage_screenshot.jpg")
        
        # 使用YOLO检测表单元素
        detected_elements = self.detect_form_elements_with_yolo(cv_image)
        
        # 结合传统方法获取表单元素
        traditional_elements = self.get_traditional_form_elements()
        
        # 融合检测结果
        form_analysis = self.merge_detection_results(detected_elements, traditional_elements, cv_image)
        
        return form_analysis
    
    def get_traditional_form_elements(self):
        """使用传统方法获取表单元素"""
        elements = []
        
        # 获取所有输入元素
        inputs = self.driver.find_elements(By.TAG_NAME, 'input')
        for inp in inputs:
            try:
                element_info = {
                    'element': inp,
                    'id': inp.get_attribute('id'),
                    'name': inp.get_attribute('name'),
                    'type': inp.get_attribute('type'),
                    'placeholder': inp.get_attribute('placeholder'),
                    'label': self._find_label_text(inp),
                    'location': inp.location,
                    'size': inp.size
                }
                elements.append(element_info)
            except:
                continue
        
        # 获取下拉框
        selects = self.driver.find_elements(By.TAG_NAME, 'select')
        for select in selects:
            try:
                element_info = {
                    'element': select,
                    'id': select.get_attribute('id'),
                    'name': select.get_attribute('name'),
                    'type': 'select',
                    'placeholder': '',
                    'label': self._find_label_text(select),
                    'location': select.location,
                    'size': select.size
                }
                elements.append(element_info)
            except:
                continue
        
        # 获取文本域
        textareas = self.driver.find_elements(By.TAG_NAME, 'textarea')
        for textarea in textareas:
            try:
                element_info = {
                    'element': textarea,
                    'id': textarea.get_attribute('id'),
                    'name': textarea.get_attribute('name'),
                    'type': 'textarea',
                    'placeholder': textarea.get_attribute('placeholder'),
                    'label': self._find_label_text(textarea),
                    'location': textarea.location,
                    'size': textarea.size
                }
                elements.append(element_info)
            except:
                continue
        
        return elements
    
    def _find_label_text(self, element):
        """查找元素对应的标签文本"""
        try:
            element_id = element.get_attribute('id')
            if element_id:
                label = self.driver.find_element(By.CSS_SELECTOR, f'label[for="{element_id}"]')
                return label.text
        except:
            pass
        
        try:
            parent = element.find_element(By.XPATH, '..')
            labels = parent.find_elements(By.TAG_NAME, 'label')
            if labels:
                return labels[0].text
        except:
            pass
        
        return ""
    
    def merge_detection_results(self, yolo_elements, traditional_elements, image):
        """融合YOLO检测结果和传统方法结果"""
        merged_results = []
        
        for trad_elem in traditional_elements:
            # 获取元素在页面上的位置
            location = trad_elem['location']
            size = trad_elem['size']
            
            # 计算元素的边界框
            bbox = [
                int(location['x']),
                int(location['y']),
                int(location['x'] + size['width']),
                int(location['y'] + size['height'])
            ]
            
            # 尝试匹配YOLO检测结果
            matched_yolo = None
            for yolo_elem in yolo_elements:
                if self._is_bbox_overlap(bbox, yolo_elem['bbox']):
                    matched_yolo = yolo_elem
                    break
            
            # 使用OCR提取周围的文本信息
            surrounding_text = self.extract_surrounding_text(image, bbox)
            
            merged_result = {
                'element': trad_elem['element'],
                'id': trad_elem['id'],
                'name': trad_elem['name'],
                'type': trad_elem['type'],
                'label': trad_elem['label'],
                'placeholder': trad_elem['placeholder'],
                'bbox': bbox,
                'surrounding_text': surrounding_text,
                'yolo_match': matched_yolo,
                'confidence': matched_yolo['confidence'] if matched_yolo else 0.0
            }
            merged_results.append(merged_result)
        
        return merged_results
    
    def _is_bbox_overlap(self, bbox1, bbox2, threshold=0.5):
        """判断两个边界框是否重叠"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # 计算重叠区域
        x_overlap = max(0, min(x2_1, x2_2) - max(x1_1, x1_2))
        y_overlap = max(0, min(y2_1, y2_2) - max(y1_1, y1_2))
        overlap_area = x_overlap * y_overlap
        
        # 计算两个框的面积
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        
        # 计算重叠比例
        overlap_ratio = overlap_area / min(area1, area2) if min(area1, area2) > 0 else 0
        
        return overlap_ratio >= threshold
    
    def extract_surrounding_text(self, image, bbox):
        """提取元素周围的文本"""
        if not self.ocr_available:
            return ""
        
        try:
            x1, y1, x2, y2 = bbox
            
            # 扩展区域以包含周围文本
            margin = 50
            height, width = image.shape[:2]
            
            extended_x1 = max(0, x1 - margin)
            extended_y1 = max(0, y1 - margin)
            extended_x2 = min(width, x2 + margin)
            extended_y2 = min(height, y2 + margin)
            
            roi = image[extended_y1:extended_y2, extended_x1:extended_x2]
            
            # 转换为灰度图
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            
            # 使用OCR提取文本
            text = pytesseract.image_to_string(gray, lang='chi_sim+eng').strip()
            
            return text
        except Exception as e:
            return ""
    
    def intelligent_field_mapping(self, form_analysis, csv_columns):
        """智能字段映射"""
        mappings = {}
        
        # 定义关键词映射
        keyword_mappings = {
            '姓名': ['name', '姓名', '用户名', '名字', 'username', 'fullname'],
            '年龄': ['age', '年龄', 'years'],
            '性别': ['gender', '性别', 'sex'],
            '电话': ['phone', '电话', '手机', 'tel', 'mobile', 'telephone'],
            '邮箱': ['email', '邮箱', '邮件', 'mail'],
            '地址': ['address', '地址', 'addr', '住址'],
            '公司': ['company', '公司', '单位', 'organization'],
            '职位': ['position', '职位', 'job', 'title'],
            '教育程度': ['education', '教育', '学历'],
            '出生日期': ['birth', '出生', 'birthday', 'birthdate'],
            '身份证号': ['id', '身份证', 'identity', 'idcard'],
            '备注': ['remark', '备注', 'note', 'comment']
        }
        
        for elem in form_analysis:
            element_id = elem['id'] or ''
            element_name = elem['name'] or ''
            label_text = elem['label'] or ''
            placeholder = elem['placeholder'] or ''
            surrounding_text = elem['surrounding_text'] or ''
            
            # 合并所有文本信息
            all_text = f"{element_id} {element_name} {label_text} {placeholder} {surrounding_text}".lower()
            
            best_match = None
            best_score = 0
            
            for csv_col in csv_columns:
                if csv_col in keyword_mappings:
                    keywords = keyword_mappings[csv_col]
                    score = 0
                    
                    for keyword in keywords:
                        if keyword in all_text:
                            score += 1
                    
                    # 计算匹配分数
                    if score > 0:
                        score = score / len(keywords)
                        
                        # 如果有YOLO检测结果，增加权重
                        if elem['yolo_match']:
                            score *= (1 + elem['confidence'])
                        
                        if score > best_score:
                            best_score = score
                            best_match = csv_col
            
            if best_match and best_score > 0.3:  # 设置匹配阈值
                mappings[best_match] = elem
                print(f"✓ 智能映射: {best_match} -> {element_id or element_name} (置信度: {best_score:.2f})")
        
        return mappings
    
    def fill_form_with_vision(self, data, mappings):
        """使用视觉识别结果填充表单"""
        print(f"\n正在填充数据...")
        
        for csv_field, elem_info in mappings.items():
            if csv_field not in data or not data[csv_field].strip():
                continue
            
            try:
                element = elem_info['element']
                value = data[csv_field]
                
                # 滚动到元素
                self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                time.sleep(0.5)
                
                # 根据元素类型填充
                element_type = elem_info['type']
                
                if element_type in ['text', 'email', 'tel', 'number', 'date', 'password']:
                    element.clear()
                    element.send_keys(str(value))
                    print(f"  ✓ {csv_field}: {value}")
                    
                elif element_type == 'select':
                    select = Select(element)
                    try:
                        select.select_by_visible_text(str(value))
                        print(f"  ✓ {csv_field}: {value}")
                    except:
                        print(f"  ✗ 下拉框选项不匹配: {csv_field}")
                        
                elif element_type == 'textarea':
                    element.clear()
                    element.send_keys(str(value))
                    print(f"  ✓ {csv_field}: {value}")
                    
                elif element_type == 'radio':
                    # 处理单选框（性别）
                    if csv_field == '性别':
                        radio_value = value
                        if radio_value == '男':
                            male_radio = self.driver.find_element(By.ID, 'male')
                            male_radio.click()
                        elif radio_value == '女':
                            female_radio = self.driver.find_element(By.ID, 'female')
                            female_radio.click()
                        print(f"  ✓ {csv_field}: {value}")
                        
            except Exception as e:
                print(f"  ✗ 填充失败 {csv_field}: {str(e)}")
    
    def visualize_detection_results(self, image, form_analysis, output_path='detection_results.jpg'):
        """可视化检测结果"""
        result_image = image.copy()
        
        for elem in form_analysis:
            bbox = elem['bbox']
            x1, y1, x2, y2 = bbox
            
            # 绘制边界框
            color = (0, 255, 0) if elem['yolo_match'] else (0, 0, 255)
            cv2.rectangle(result_image, (x1, y1), (x2, y2), color, 2)
            
            # 添加标签
            label = elem['label'] or elem['id'] or elem['name'] or 'Unknown'
            cv2.putText(result_image, label, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        cv2.imwrite(output_path, result_image)
        print(f"✓ 检测结果已保存: {output_path}")
    
    def auto_fill_with_vision(self, csv_file='data.csv', html_file='test_form_html.html'):
        """使用视觉识别进行自动填充"""
        # 读取CSV数据
        data_list = self.load_csv_data(csv_file)
        if not data_list:
            return
        
        # 分析表单结构
        print("正在使用YOLO分析表单结构...")
        form_analysis = self.analyze_form_with_vision(html_file)
        
        if not form_analysis:
            print("✗ 表单分析失败")
            return
        
        # 创建智能映射
        csv_columns = list(data_list[0].keys())
        mappings = self.intelligent_field_mapping(form_analysis, csv_columns)
        
        if not mappings:
            print("✗ 未找到匹配的字段映射")
            return
        
        print(f"\n找到 {len(mappings)} 个字段映射")
        
        # 可视化检测结果
        cv_image, _ = self.capture_webpage_screenshot()
        if cv_image is not None:
            self.visualize_detection_results(cv_image, form_analysis)
        
        # 批量填充
        for i, data in enumerate(data_list, 1):
            print(f"\n=== 第 {i}/{len(data_list)} 条记录 ===")
            
            if i > 1:
                self.driver.refresh()
                time.sleep(2)
            
            # 填充表单
            self.fill_form_with_vision(data, mappings)
            
            # 等待用户确认
            choice = input("按回车继续下一条，输入's'提交表单，输入'q'退出: ").strip().lower()
            
            if choice == 's':
                try:
                    submit_btn = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
                    submit_btn.click()
                    print("✓ 已提交表单")
                    time.sleep(3)
                except Exception as e:
                    print(f"✗ 提交失败: {str(e)}")
            elif choice == 'q':
                break
        
        print(f"\n✓ 处理完成！")
    
    def close(self):
        """关闭浏览器"""
        self.driver.quit()


def main():
    """主函数"""
    print("=== 基于YOLO的智能表单填充系统 ===")
    
    # 检查依赖
    try:
        import ultralytics
        import pytesseract
        print("✓ 依赖检查通过")
    except ImportError as e:
        print(f"✗ 缺少依赖包: {str(e)}")
        print("请运行: pip install ultralytics pytesseract")
        return
    
    filler = YOLOFormFiller()
    
    try:
        filler.auto_fill_with_vision()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n程序运行出错: {str(e)}")
    finally:
        filler.close()


if __name__ == "__main__":
    main() 