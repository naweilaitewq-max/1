#!/bin/bash

echo "========================================"
echo "🚦 交通事故热点分析系统"
echo "========================================"
echo ""

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 未检测到Python3，请先安装Python 3.8+"
    exit 1
fi

echo "✅ Python版本检测通过"
echo ""

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ 创建虚拟环境失败"
        exit 1
    fi
    echo "✅ 虚拟环境创建成功"
    echo ""
fi

# 激活虚拟环境
echo "🔄 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
if [ ! -d "venv/lib/python3.*/site-packages/flask" ]; then
    echo "📥 安装依赖包（首次运行需要几分钟）..."
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    if [ $? -ne 0 ]; then
        echo "❌ 安装依赖失败"
        exit 1
    fi
    echo "✅ 依赖安装完成"
    echo ""
fi

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "⚠️  未找到.env配置文件"
    echo "📝 请先配置数据库信息："
    echo "   1. 复制 .env.example 为 .env"
    echo "   2. 修改数据库连接信息"
    echo "   3. 执行 init_db.sql 初始化数据库"
    echo ""
    exit 1
fi

# 启动系统
echo "🚀 启动系统..."
echo ""
python run.py

