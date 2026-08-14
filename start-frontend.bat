@echo off
chcp 65001 >nul
title MEmoAdapt - 前端开发服务
echo ========================================
echo  启动前端服务...
echo ========================================
cd /d "%~dp0frontend"
echo.
echo  安装依赖中...(首次需运行)
echo.
call npm install 2>nul
echo.
echo  前端页面: http://localhost:5173
echo.
npm run dev
pause
