@echo off
echo ============================================
echo        7531哲学助手 - 一键启动器
echo        基于MiniMax M2.7高速模型
echo ============================================
echo.

echo [1/4] 检查Python环境...
python --version
if errorlevel 1 (
    echo ❌ Python未找到，请先安装Python 3.10+
    pause
    exit /b 1
)

echo [2/4] 检查必要依赖...
pip list | findstr "fastapi uvicorn"
if errorlevel 1 (
    echo ⚠️ 缺少必要依赖，正在安装...
    pip install fastapi uvicorn httpx
)

echo [3/4] 启动7531哲学助手服务...
start "7531哲学助手服务" python server_enhanced.py

echo [4/4] 等待服务启动...
timeout /t 3 >nul

echo.
echo ✅ 7531哲学助手已启动！
echo 📍 访问地址: http://localhost:8003
echo 📂 测试页面: start_test_page.html
echo.

echo 🚀 正在打开测试页面...
start "" "start_test_page.html"

echo.
echo 💡 提示：浏览器会自动打开测试界面
echo 📊 功能包含：哲学问答、易经占卜、风水分析、中医养生
echo 💰 成本控制：月度预算100元，系统自动管理
echo.

echo 按任意键查看服务状态...
pause >nul

echo.
echo ============================================
echo         服务状态检查
echo ============================================
curl -s http://localhost:8003/health
echo.
echo 按任意键退出...
pause >nul