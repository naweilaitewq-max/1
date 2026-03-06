@echo off
chcp 65001 >nul
echo ========================================
echo 🚦 交通事故热点分析系统
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo ✅ Python版本检测通过
echo.

REM 检查虚拟环境
if not exist "venv\" (
    echo 📦 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo ✅ 虚拟环境创建成功
    echo.
)

REM 激活虚拟环境
echo 🔄 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查是否已安装依赖
if not exist "venv\Lib\site-packages\flask\" (
    echo 📥 安装依赖包（首次运行需要几分钟）...
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    if errorlevel 1 (
        echo ❌ 安装依赖失败
        pause
        exit /b 1
    )
    echo ✅ 依赖安装完成
    echo.
)

REM 检查.env文件
if not exist ".env" (
    echo ⚠️  未找到.env配置文件
    echo 📝 请先配置数据库信息：
    echo    1. 复制 .env.example 为 .env
    echo    2. 修改数据库连接信息
    echo    3. 执行 init_db.sql 初始化数据库
    echo.
    pause
    exit /b 1
)

REM 启动系统
echo 🚀 启动系统...
echo.
python run.py

pause

