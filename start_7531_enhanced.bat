@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   7531哲学融合助手 - 增强版
echo   (支持多模型切换：MiniMax/DeepSeek)
echo ========================================
echo.

REM 检查Python环境
where python > nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [错误] 未找到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

python --version
echo.

REM 检查必要的包
echo 检查依赖包...
python -c "import fastapi" 2>nul
if %ERRORLEVEL% neq 0 (
    echo [提示] 安装FastAPI...
    pip install fastapi uvicorn[standard] python-multipart
)

python -c "import openai" 2>nul
if %ERRORLEVEL% neq 0 (
    echo [提示] 安装OpenAI客户端...
    pip install openai
)

echo.

REM 检查模型管理器
echo 检查模型管理器...
if not exist "..\model_manager\model_manager.py" (
    echo [警告] 模型管理器未找到，将使用简化模式
    echo 建议运行: cd .. && mkdir model_manager
)

REM 启动服务
echo.
echo [信息] 启动7531哲学融合助手...
echo [信息] 端口: 8003
echo [信息] 模型: MiniMax-M2.7-highspeed
echo [信息] AI功能: 已启用
echo.

REM 设置Python路径
set PYTHONPATH=..;%PYTHONPATH%

REM 启动服务器
python server_enhanced.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo [错误] 服务器启动失败
    echo 可能的原因：
    echo 1. 端口8003被占用
    echo 2. API密钥配置错误
    echo 3. 依赖包未安装
    echo.
    echo 尝试使用简化模式启动：
    python server.py
)

pause