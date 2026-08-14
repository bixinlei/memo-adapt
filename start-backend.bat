@echo off
chcp 65001 >nul
title MEmoAdapt - 后端服务
echo ========================================
echo  启动后端服务...
echo ========================================
cd /d "%~dp0backend"
echo.
echo  安装依赖中...(首次需运行)
echo.
pip install -r requirements.txt 2>nul
echo.
echo  后端 API: http://localhost:8000
echo  API 文档: http://localhost:8000/docs
echo.
python main.py
pause
