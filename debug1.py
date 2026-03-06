#!/usr/bin/env python3
"""
调试上传接口问题
"""
import sys
import os
import traceback

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """测试导入"""
    print("=== 测试导入 ===")

    try:
        from config import Config
        print("✓ Config 导入成功")
        print(f"  数据库URI: {Config.SQLALCHEMY_DATABASE_URI}")
        print(f"  上传目录: {Config.UPLOAD_FOLDER}")
    except Exception as e:
        print(f"✗ Config 导入失败: {e}")
        traceback.print_exc()

    try:
        from data_preprocessing import FileParser, DataCleaner
        print("✓ 数据预处理模块导入成功")
    except Exception as e:
        print(f"✗ 数据预处理模块导入失败: {e}")
        traceback.print_exc()

    try:
        from database import DatabaseManager
        print("✓ 数据库管理器导入成功")
    except Exception as e:
        print(f"✗ 数据库管理器导入失败: {e}")
        traceback.print_exc()


def test_database_connection():
    """测试数据库连接"""
    print("\n=== 测试数据库连接 ===")

    try:
        import pymysql
        from config import Config

        # 解析数据库配置
        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset='utf8mb4'
        )

        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            print(f"✓ 数据库连接成功: {result}")

        connection.close()

    except Exception as e:
        print(f"✗ 数据库连接失败: {e}")
        traceback.print_exc()


def test_upload_directory():
    """测试上传目录"""
    print("\n=== 测试上传目录 ===")

    try:
        from config import Config

        upload_dir = Config.UPLOAD_FOLDER
        print(f"上传目录: {upload_dir}")

        if os.path.exists(upload_dir):
            print("✓ 上传目录存在")
            if os.access(upload_dir, os.W_OK):
                print("✓ 上传目录可写")
            else:
                print("✗ 上传目录不可写")
        else:
            print("✗ 上传目录不存在")
            print("尝试创建目录...")
            os.makedirs(upload_dir, exist_ok=True)
            print("✓ 上传目录已创建")

    except Exception as e:
        print(f"✗ 上传目录检查失败: {e}")
        traceback.print_exc()


def test_flask_app():
    """测试Flask应用创建"""
    print("\n=== 测试Flask应用 ===")

    try:
        from api_server import create_app

        app = create_app()
        print("✓ Flask应用创建成功")

        # 测试应用上下文
        with app.app_context():
            print("✓ 应用上下文正常")

            # 测试数据库初始化
            from database import db
            print("✓ 数据库对象创建成功")

    except Exception as e:
        print(f"✗ Flask应用创建失败: {e}")
        traceback.print_exc()


def main():
    """主函数"""
    print("交通事故系统 - 上传接口调试")
    print("=" * 50)

    test_imports()
    test_database_connection()
    test_upload_directory()
    test_flask_app()

    print("\n" + "=" * 50)
    print("调试完成")


if __name__ == '__main__':
    main()
