@echo off
chcp 65001 >nul
title CSV数据自动填充HTML表单工具

echo ========================================
echo CSV数据自动填充HTML表单工具
echo ========================================
echo.

echo 正在检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ✗ 未找到Python，请先安装Python 3.7+
    echo 下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✓ Python环境检查通过
echo.

echo 正在检查依赖包...
pip show selenium >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ✗ 依赖包安装失败，请检查网络连接
        pause
        exit /b 1
    )
)

echo ✓ 依赖包检查完成
echo.

echo 正在启动程序...
echo.
python auto_fill_form.py

echo.
echo 程序已结束，按任意键退出...
pause >nul 