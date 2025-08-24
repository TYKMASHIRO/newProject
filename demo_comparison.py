#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
传统方法 vs YOLO方法对比演示脚本
"""

import time
import sys
import os

def show_menu():
    """显示主菜单"""
    print("\n" + "="*50)
    print("CSV数据自动填充HTML表单 - 方法对比演示")
    print("="*50)
    print("1. 传统方法（基于DOM解析）")
    print("2. YOLO智能识别方法（推荐）")
    print("3. 查看方法对比说明")
    print("4. 检查环境依赖")
    print("0. 退出")
    print("="*50)

def show_comparison():
    """显示两种方法的对比说明"""
    print("\n" + "="*60)
    print("方法对比说明")
    print("="*60)
    
    print("\n【传统方法 - DOM解析】")
    print("✓ 优点：")
    print("  - 快速、轻量级")
    print("  - 依赖简单")
    print("  - 准确率高（对于标准HTML）")
    print("✗ 缺点：")
    print("  - 依赖HTML结构和元素ID")
    print("  - 无法处理动态生成的表单")
    print("  - 对复杂布局适应性差")
    
    print("\n【YOLO智能识别方法】")
    print("✓ 优点：")
    print("  - 视觉识别，不依赖HTML结构")
    print("  - 智能字段映射")
    print("  - 支持OCR文字识别")
    print("  - 可视化检测结果")
    print("  - 适应性强，可处理各种表单")
    print("✗ 缺点：")
    print("  - 需要更多依赖包")
    print("  - 初次运行需要下载模型")
    print("  - 资源消耗较大")
    
    print("\n【推荐使用场景】")
    print("传统方法：标准HTML表单，追求速度和简单性")
    print("YOLO方法：复杂表单，需要高度自适应性")

def check_dependencies():
    """检查环境依赖"""
    print("\n正在检查环境依赖...")
    
    # 基础依赖检查
    basic_deps = ['selenium', 'pandas', 'webdriver_manager']
    yolo_deps = ['ultralytics', 'cv2', 'pytesseract']
    
    print("\n【基础依赖】（传统方法需要）")
    for dep in basic_deps:
        try:
            __import__(dep)
            print(f"✓ {dep}")
        except ImportError:
            print(f"✗ {dep} - 未安装")
    
    print("\n【YOLO依赖】（YOLO方法需要）")
    for dep in yolo_deps:
        try:
            if dep == 'cv2':
                import cv2
            else:
                __import__(dep)
            print(f"✓ {dep}")
        except ImportError:
            print(f"✗ {dep} - 未安装")
    
    print("\n【安装命令】")
    print("基础依赖：pip install -r requirements.txt")
    print("YOLO依赖：pip install -r requirements_yolo.txt")

def run_traditional_method():
    """运行传统方法"""
    print("\n正在启动传统方法...")
    try:
        os.system('python auto_fill_form.py')
    except Exception as e:
        print(f"启动失败: {str(e)}")

def run_yolo_method():
    """运行YOLO方法"""
    print("\n正在启动YOLO智能识别方法...")
    
    # 检查YOLO依赖
    try:
        import ultralytics
        import cv2
        import pytesseract
    except ImportError as e:
        print(f"✗ 缺少YOLO依赖: {str(e)}")
        print("请先安装YOLO依赖：pip install -r requirements_yolo.txt")
        return
    
    try:
        os.system('python yolo_form_filler.py')
    except Exception as e:
        print(f"启动失败: {str(e)}")

def main():
    """主函数"""
    while True:
        show_menu()
        
        try:
            choice = input("\n请选择操作 (0-4): ").strip()
            
            if choice == '1':
                run_traditional_method()
            elif choice == '2':
                run_yolo_method()
            elif choice == '3':
                show_comparison()
                input("\n按回车键返回主菜单...")
            elif choice == '4':
                check_dependencies()
                input("\n按回车键返回主菜单...")
            elif choice == '0':
                print("\n感谢使用！")
                break
            else:
                print("\n无效选择，请重新输入")
                
        except KeyboardInterrupt:
            print("\n\n程序被用户中断")
            break
        except Exception as e:
            print(f"\n发生错误: {str(e)}")

if __name__ == "__main__":
    main() 