"""
网页信息识别与自动填充脚本
功能：从文件中读取数据，自动识别网页表单字段并填充
"""

import json
import csv
import time
import re
from typing import Dict, List, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd

class WebFormFiller:
    """网页表单自动填充器"""
    
    def __init__(self, driver_path: str = None):
        """
        初始化浏览器驱动
        
        Args:
            driver_path: ChromeDriver路径，如果为None则使用系统PATH中的驱动
        """
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        if driver_path:
            self.driver = webdriver.Chrome(executable_path=driver_path, options=options)
        else:
            self.driver = webdriver.Chrome(options=options)
        
        self.wait = WebDriverWait(self.driver, 10)
        self.field_mappings = {}
        
    def load_data_from_file(self, file_path: str, file_type: str = 'auto') -> List[Dict]:
        """
        从文件加载数据
        
        Args:
            file_path: 文件路径
            file_type: 文件类型 ('csv', 'json', 'excel', 'auto')
        
        Returns:
            数据列表
        """
        if file_type == 'auto':
            if file_path.endswith('.csv'):
                file_type = 'csv'
            elif file_path.endswith('.json'):
                file_type = 'json'
            elif file_path.endswith(('.xlsx', '.xls')):
                file_type = 'excel'
        
        if file_type == 'csv':
            return self._load_csv(file_path)
        elif file_type == 'json':
            return self._load_json(file_path)
        elif file_type == 'excel':
            return self._load_excel(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _load_csv(self, file_path: str) -> List[Dict]:
        """加载CSV文件"""
        data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(dict(row))
        return data
    
    def _load_json(self, file_path: str) -> List[Dict]:
        """加载JSON文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict):
            return [data]
        return data
    
    def _load_excel(self, file_path: str) -> List[Dict]:
        """加载Excel文件"""
        df = pd.read_excel(file_path)
        return df.to_dict('records')
    
    def analyze_form_fields(self, url: str) -> Dict[str, Any]:
        """
        分析网页表单字段
        
        Args:
            url: 网页URL
        
        Returns:
            表单字段信息
        """
        self.driver.get(url)
        time.sleep(2)  # 等待页面加载
        
        form_info = {
            'text_inputs': [],
            'selects': [],
            'checkboxes': [],
            'radios': [],
            'textareas': [],
            'buttons': []
        }
        
        # 查找所有输入字段
        inputs = self.driver.find_elements(By.TAG_NAME, 'input')
        for inp in inputs:
            field_info = self._extract_field_info(inp)
            input_type = inp.get_attribute('type') or 'text'
            
            if input_type in ['text', 'email', 'tel', 'number', 'password', 'date']:
                form_info['text_inputs'].append(field_info)
            elif input_type == 'checkbox':
                form_info['checkboxes'].append(field_info)
            elif input_type == 'radio':
                form_info['radios'].append(field_info)
            elif input_type in ['submit', 'button']:
                form_info['buttons'].append(field_info)
        
        # 查找下拉框
        selects = self.driver.find_elements(By.TAG_NAME, 'select')
        for select in selects:
            field_info = self._extract_field_info(select)
            form_info['selects'].append(field_info)
        
        # 查找文本域
        textareas = self.driver.find_elements(By.TAG_NAME, 'textarea')
        for textarea in textareas:
            field_info = self._extract_field_info(textarea)
            form_info['textareas'].append(field_info)
        
        return form_info
    
    def _extract_field_info(self, element) -> Dict:
        """提取字段信息"""
        return {
            'id': element.get_attribute('id'),
            'name': element.get_attribute('name'),
            'class': element.get_attribute('class'),
            'placeholder': element.get_attribute('placeholder'),
            'label': self._find_label_text(element),
            'element': element
        }
    
    def _find_label_text(self, element) -> str:
        """查找字段对应的标签文本"""
        # 尝试通过for属性查找label
        element_id = element.get_attribute('id')
        if element_id:
            try:
                label = self.driver.find_element(By.CSS_SELECTOR, f'label[for="{element_id}"]')
                return label.text
            except NoSuchElementException:
                pass
        
        # 尝试查找父元素中的label
        try:
            parent = element.find_element(By.XPATH, '..')
            labels = parent.find_elements(By.TAG_NAME, 'label')
            if labels:
                return labels[0].text
        except:
            pass
        
        return ""
    
    def create_field_mapping(self, form_fields: Dict, data_keys: List[str]) -> Dict[str, str]:
        """
        创建字段映射关系（使用智能匹配）
        
        Args:
            form_fields: 表单字段信息
            data_keys: 数据文件中的键名列表
        
        Returns:
            映射关系字典
        """
        mappings = {}
        all_fields = []
        
        # 收集所有字段
        for field_type in ['text_inputs', 'selects', 'textareas']:
            all_fields.extend(form_fields.get(field_type, []))
        
        # 智能匹配
        for field in all_fields:
            field_key = field['id'] or field['name'] or ''
            field_label = field['label'].lower() if field['label'] else ''
            field_placeholder = field['placeholder'].lower() if field['placeholder'] else ''
            
            best_match = None
            best_score = 0
            
            for data_key in data_keys:
                score = self._calculate_match_score(
                    data_key.lower(),
                    field_key.lower(),
                    field_label,
                    field_placeholder
                )
                
                if score > best_score:
                    best_score = score
                    best_match = data_key
            
            if best_match and best_score > 0.5:  # 匹配阈值
                mappings[best_match] = field
        
        return mappings
    
    def _calculate_match_score(self, data_key: str, field_id: str, 
                              field_label: str, field_placeholder: str) -> float:
        """计算字段匹配分数"""
        score = 0
        
        # 完全匹配
        if data_key == field_id or data_key == field_label:
            return 1.0
        
        # 包含关系匹配
        if data_key in field_id or field_id in data_key:
            score += 0.7
        if data_key in field_label or field_label in data_key:
            score += 0.6
        if data_key in field_placeholder or field_placeholder in data_key:
            score += 0.5
        
        # 关键词匹配
        keywords_map = {
            'name': ['姓名', 'name', '名字', 'username'],
            'phone': ['电话', 'phone', '手机', 'tel', 'mobile'],
            'email': ['邮箱', 'email', '邮件', 'mail'],
            'address': ['地址', 'address', 'addr', '住址'],
            'age': ['年龄', 'age'],
            'gender': ['性别', 'gender', 'sex'],
            'company': ['公司', 'company', '单位', 'organization'],
            'id': ['身份证', 'id', 'identity', 'idcard']
        }
        
        for key, keywords in keywords_map.items():
            if any(kw in data_key for kw in keywords):
                if any(kw in field_id or kw in field_label or kw in field_placeholder 
                       for kw in keywords):
                    score += 0.4
        
        return min(score, 1.0)
    
    def fill_form(self, data: Dict, mappings: Dict = None):
        """
        填充表单
        
        Args:
            data: 要填充的数据
            mappings: 字段映射关系，如果为None则使用自动映射
        """
        if mappings is None:
            mappings = self.field_mappings
        
        for data_key, field_info in mappings.items():
            if data_key not in data:
                continue
            
            value = data[data_key]
            element = field_info['element']
            
            try:
                # 滚动到元素可见
                self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                time.sleep(0.5)
                
                # 根据元素类型填充
                tag_name = element.tag_name.lower()
                
                if tag_name == 'input':
                    element.clear()
                    element.send_keys(str(value))
                elif tag_name == 'select':
                    select = Select(element)
                    # 尝试通过文本选择
                    try:
                        select.select_by_visible_text(str(value))
                    except:
                        # 尝试通过值选择
                        try:
                            select.select_by_value(str(value))
                        except:
                            # 尝试通过索引选择
                            if str(value).isdigit():
                                select.select_by_index(int(value))
                elif tag_name == 'textarea':
                    element.clear()
                    element.send_keys(str(value))
                
                print(f"✓ 已填充字段: {data_key} = {value}")
                
            except Exception as e:
                print(f"✗ 填充字段失败: {data_key}, 错误: {str(e)}")
    
    def batch_fill(self, url: str, data_list: List[Dict], 
                   submit_button_text: str = None, delay: float = 2.0):
        """
        批量填充表单
        
        Args:
            url: 网页URL
            data_list: 数据列表
            submit_button_text: 提交按钮文本
            delay: 每次提交后的延迟时间（秒）
        """
        # 分析表单
        print("正在分析表单结构...")
        form_fields = self.analyze_form_fields(url)
        
        # 创建映射
        if data_list:
            data_keys = list(data_list[0].keys())
            self.field_mappings = self.create_field_mapping(form_fields, data_keys)
            print(f"\n已创建 {len(self.field_mappings)} 个字段映射")
        
        # 批量填充
        for i, data in enumerate(data_list, 1):
            print(f"\n正在处理第 {i}/{len(data_list)} 条数据...")
            
            # 刷新页面或导航到URL
            if i > 1:
                self.driver.get(url)
                time.sleep(2)
                # 重新获取元素引用
                form_fields = self.analyze_form_fields(url)
                self.field_mappings = self.create_field_mapping(form_fields, data_keys)
            
            # 填充表单
            self.fill_form(data)
            
            # 提交表单（如果指定了提交按钮）
            if submit_button_text:
                try:
                    submit_btn = self.driver.find_element(
                        By.XPATH, 
                        f"//button[contains(text(), '{submit_button_text}')] | "
                        f"//input[@type='submit' and @value='{submit_button_text}']"
                    )
                    submit_btn.click()
                    print(f"✓ 已提交表单")
                except:
                    print(f"✗ 未找到提交按钮: {submit_button_text}")
            
            time.sleep(delay)
    
    def close(self):
        """关闭浏览器"""
        self.driver.quit()


# 使用示例
def main():
    # 创建填充器实例
    filler = WebFormFiller()
    
    try:
        # 1. 加载数据文件
        data = filler.load_data_from_file('data.csv')  # 支持 CSV, JSON, Excel
        
        # 2. 批量填充表单
        filler.batch_fill(
            url='https://example.com/form',  # 替换为实际的网页URL
            data_list=data,
            submit_button_text='提交',  # 可选：自动点击提交按钮
            delay=2.0  # 每次提交后等待2秒
        )
        
        # 或者：手动控制填充过程
        """
        # 分析表单结构
        form_fields = filler.analyze_form_fields('https://example.com/form')
        print("表单字段:", json.dumps(form_fields, ensure_ascii=False, indent=2))
        
        # 创建自定义映射
        custom_mapping = {
            '姓名': form_fields['text_inputs'][0],
            '电话': form_fields['text_inputs'][1],
            # ...
        }
        
        # 填充单条数据
        filler.fill_form(data[0], custom_mapping)
        """
        
    finally:
        # 关闭浏览器
        filler.close()


if __name__ == "__main__":
    main()
