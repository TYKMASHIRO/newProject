#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV数据自动填充HTML表单脚本
功能：读取data.csv文件中的数据，自动填充本地HTML表单
"""

import csv
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

class CSVFormFiller:
    """CSV数据表单自动填充器"""
    
    def __init__(self):
        """初始化浏览器"""
        print("正在初始化浏览器...")
        
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # 使用webdriver-manager自动管理ChromeDriver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, 10)
        
        print("✓ 浏览器初始化完成")
    
    def load_csv_data(self, csv_file='data.csv'):
        """
        读取CSV文件数据
        
        Args:
            csv_file: CSV文件路径
        
        Returns:
            数据列表
        """
        data_list = []
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # 过滤掉空行
                    if any(value.strip() for value in row.values()):
                        data_list.append(dict(row))
            print(f"✓ 成功读取 {len(data_list)} 条数据")
            return data_list
        except Exception as e:
            print(f"✗ 读取CSV文件失败: {str(e)}")
            return []
    
    def open_html_form(self, html_file='test_form_html.html'):
        """
        打开本地HTML表单文件
        
        Args:
            html_file: HTML文件路径
        """
        html_path = os.path.abspath(html_file)
        file_url = f"file:///{html_path}"
        
        print(f"正在打开HTML表单: {html_file}")
        self.driver.get(file_url)
        time.sleep(2)  # 等待页面加载
    
    def fill_single_record(self, data):
        """
        填充单条记录到表单
        
        Args:
            data: 单条数据字典
        """
        print(f"\n正在填充数据: {data.get('姓名', 'Unknown')}")
        
        # 定义字段映射关系（CSV字段名 -> HTML表单元素ID/name）
        field_mappings = {
            '姓名': 'name',
            '年龄': 'age', 
            '电话': 'phone',
            '邮箱': 'email',
            '地址': 'address',
            '公司': 'company',
            '职位': 'position',
            '教育程度': 'education',
            '出生日期': 'birthdate',
            '身份证号': 'id_number',
            '备注': 'remarks'
        }
        
        # 填充文本输入框
        for csv_field, element_id in field_mappings.items():
            if csv_field in data and data[csv_field].strip():
                try:
                    element = self.driver.find_element(By.ID, element_id)
                    element.clear()
                    element.send_keys(data[csv_field])
                    print(f"  ✓ {csv_field}: {data[csv_field]}")
                except NoSuchElementException:
                    print(f"  ✗ 未找到字段: {element_id}")
                except Exception as e:
                    print(f"  ✗ 填充失败 {csv_field}: {str(e)}")
        
        # 填充性别单选框
        if '性别' in data and data['性别'].strip():
            try:
                gender_value = data['性别']
                if gender_value == '男':
                    radio = self.driver.find_element(By.ID, 'male')
                elif gender_value == '女':
                    radio = self.driver.find_element(By.ID, 'female')
                else:
                    radio = self.driver.find_element(By.ID, 'other')
                radio.click()
                print(f"  ✓ 性别: {gender_value}")
            except Exception as e:
                print(f"  ✗ 性别填充失败: {str(e)}")
        
        # 填充教育程度下拉框
        if '教育程度' in data and data['教育程度'].strip():
            try:
                select_element = self.driver.find_element(By.ID, 'education')
                select = Select(select_element)
                select.select_by_visible_text(data['教育程度'])
                print(f"  ✓ 教育程度: {data['教育程度']}")
            except Exception as e:
                print(f"  ✗ 教育程度填充失败: {str(e)}")
    
    def batch_fill_forms(self, csv_file='data.csv', html_file='test_form_html.html', auto_submit=False):
        """
        批量填充表单
        
        Args:
            csv_file: CSV文件路径
            html_file: HTML文件路径
            auto_submit: 是否自动提交表单
        """
        # 读取CSV数据
        data_list = self.load_csv_data(csv_file)
        if not data_list:
            return
        
        # 打开HTML表单
        self.open_html_form(html_file)
        
        print(f"\n开始批量填充 {len(data_list)} 条记录...")
        
        for i, data in enumerate(data_list, 1):
            print(f"\n=== 第 {i}/{len(data_list)} 条记录 ===")
            
            # 如果不是第一条记录，刷新页面
            if i > 1:
                self.driver.refresh()
                time.sleep(2)
            
            # 填充当前记录
            self.fill_single_record(data)
            
            # 是否自动提交
            if auto_submit:
                try:
                    submit_btn = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
                    submit_btn.click()
                    print("  ✓ 已提交表单")
                    time.sleep(3)  # 等待提交完成
                except Exception as e:
                    print(f"  ✗ 提交失败: {str(e)}")
            else:
                # 等待用户查看
                input(f"  按回车键继续下一条记录...")
        
        print(f"\n✓ 批量填充完成！共处理 {len(data_list)} 条记录")
    
    def interactive_fill(self, csv_file='data.csv', html_file='test_form_html.html'):
        """
        交互式填充表单（用户可以选择要填充的记录）
        
        Args:
            csv_file: CSV文件路径  
            html_file: HTML文件路径
        """
        # 读取CSV数据
        data_list = self.load_csv_data(csv_file)
        if not data_list:
            return
        
        # 打开HTML表单
        self.open_html_form(html_file)
        
        while True:
            print(f"\n=== 可用数据记录 ===")
            for i, data in enumerate(data_list, 1):
                print(f"{i}. {data.get('姓名', 'Unknown')} - {data.get('年龄', 'Unknown')}岁 - {data.get('公司', 'Unknown')}")
            
            print("0. 退出程序")
            
            try:
                choice = input(f"\n请选择要填充的记录 (1-{len(data_list)}, 0退出): ").strip()
                
                if choice == '0':
                    break
                
                index = int(choice) - 1
                if 0 <= index < len(data_list):
                    # 刷新页面
                    self.driver.refresh()
                    time.sleep(2)
                    
                    # 填充选中的记录
                    self.fill_single_record(data_list[index])
                    
                    # 询问是否提交
                    submit_choice = input("是否提交表单？(y/n): ").strip().lower()
                    if submit_choice == 'y':
                        try:
                            submit_btn = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
                            submit_btn.click()
                            print("✓ 已提交表单")
                            time.sleep(3)
                        except Exception as e:
                            print(f"✗ 提交失败: {str(e)}")
                else:
                    print("无效的选择，请重新输入")
                    
            except ValueError:
                print("请输入有效的数字")
            except KeyboardInterrupt:
                print("\n用户中断操作")
                break
    
    def close(self):
        """关闭浏览器"""
        self.driver.quit()


def main():
    """主函数"""
    filler = CSVFormFiller()
    
    try:
        print("=== CSV数据自动填充HTML表单工具 ===")
        print("1. 批量自动填充（不提交）")
        print("2. 批量自动填充（自动提交）") 
        print("3. 交互式填充（手动选择记录）")
        print("0. 退出")
        
        choice = input("\n请选择操作模式: ").strip()
        
        if choice == '1':
            filler.batch_fill_forms(auto_submit=False)
        elif choice == '2':
            filler.batch_fill_forms(auto_submit=True)
        elif choice == '3':
            filler.interactive_fill()
        elif choice == '0':
            print("退出程序")
        else:
            print("无效选择")
            
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n程序运行出错: {str(e)}")
    finally:
        filler.close()


if __name__ == "__main__":
    main() 