@echo off
chcp 65001 >nul
echo ================================================
echo       7531哲学融合助手启动脚本
echo ================================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python未安装或不在PATH中
    pause
    exit /b 1
)

REM 进入项目目录
cd /d "C:\Users\19586\WorkBuddy\Claw\7531_philosophy"

REM 检查端口占用
netstat -ano | findstr ":8003" >nul
if not errorlevel 1 (
    echo [警告] 端口8003已被占用
    echo 正在查找并终止占用进程...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8003"') do (
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 3 >nul
)

REM 检查依赖
echo 检查Python依赖...
pip list | findstr "fastapi" >nul
if errorlevel 1 (
    echo 安装FastAPI依赖...
    pip install fastapi uvicorn >nul 2>&1
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

REM 创建日志目录
if not exist "logs" mkdir logs

REM 启动服务
echo 正在启动7531哲学融合助手...
start /B python server.py

REM 等待服务启动
echo 等待服务启动...
timeout /t 5 >nul

REM 检查服务状态
curl -s http://localhost:8003/health >nul 2>&1
if not errorlevel 1 (
    echo [成功] 7531哲学融合助手已启动
    echo 访问地址: http://localhost:8003
    echo.
    echo 功能特色:
    echo   - 易经64卦解读与占卜
    echo   - 风水布局分析与建议
    echo   - 中医养生指导
    echo   - 儒释道三家哲学融合
    echo   - 天文地理人文综合分析
    echo.
    echo API文档: http://localhost:8003/docs
    echo.
    
    REM 打开浏览器
    start http://localhost:8003 2>nul
) else (
    echo [错误] 服务启动失败
    echo 请检查:
    echo   1. Python依赖是否安装完整
    echo   2. 端口8003是否被其他程序占用
    echo   3. 查看logs/server.log获取详细错误信息
)

echo.
echo 按任意键退出...
pause >nul