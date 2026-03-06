#!/usr/bin/env python3
"""
测试上传接口的具体问题
"""
import sys
import os
import traceback
import pandas as pd
from io import StringIO

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def create_test_csv():
    """创建测试CSV文件"""
    print("=== 创建测试CSV文件 ===")

    test_data = {
        'accident_time': ['2024-01-01 08:30:00', '2024-01-01 09:15:00', '2024-01-01 10:45:00'],
        'latitude': [39.9042, 39.9100, 39.8950],
        'longitude': [116.4074, 116.4200, 116.3900],
        'accident_type': ['追尾事故', '碰撞事故', '刮擦事故'],
        'severity': ['一般', '严重', '轻微'],
        'casualties': [0, 2, 0],
        'weather_condition': ['晴天', '雨天', '晴天'],
        'road_condition': ['良好', '湿滑', '良好'],
        'location_desc': ['某某路口', '某某大街', '某某广场']
    }

    df = pd.DataFrame(test_data)
    test_file = 'test_upload.csv'
    df.to_csv(test_file, index=False, encoding='utf-8')
    print(f"✓ 测试文件已创建: {test_file}")
    return test_file


def test_file_parsing():
    """测试文件解析功能"""
    print("\n=== 测试文件解析 ===")

    try:
        from data_preprocessing import FileParser, DataCleaner

        # 创建测试文件
        test_file = create_test_csv()

        # 测试文件解析
        print("1. 测试文件解析...")
        df = FileParser.parse_file(test_file)
        print(f"✓ 文件解析成功，数据行数: {len(df)}")
        print(f"  列名: {list(df.columns)}")

        # 测试列验证
        print("2. 测试列验证...")
        is_valid, missing_columns = FileParser.validate_required_columns(df)
        if is_valid:
            print("✓ 必需列验证通过")
        else:
            print(f"✗ 缺少必需列: {missing_columns}")

        # 测试数据清洗
        print("3. 测试数据清洗...")
        df_cleaned = DataCleaner.clean_accident_data(df)
        print(f"✓ 数据清洗成功，清洗后行数: {len(df_cleaned)}")

        # 测试转换为字典列表
        print("4. 测试数据转换...")
        data_list = DataCleaner.export_to_dict_list(df_cleaned)
        print(f"✓ 数据转换成功，记录数: {len(data_list)}")
        print(f"  第一条记录: {data_list[0] if data_list else 'None'}")

        # 清理测试文件
        os.remove(test_file)

        return data_list

    except Exception as e:
        print(f"✗ 文件解析测试失败: {e}")
        traceback.print_exc()
        return None


def test_database_operations(data_list):
    """测试数据库操作"""
    print("\n=== 测试数据库操作 ===")

    try:
        from database import DatabaseManager
        from api_server import create_app

        # 创建应用上下文
        app = create_app()
        with app.app_context():
            print("1. 测试数据库批量插入...")

            # 测试批量插入
            result = DatabaseManager.add_accidents_batch(data_list)
            print(f"✓ 批量插入成功，插入记录数: {result}")

            # 测试查询
            print("2. 测试数据查询...")
            accidents = DatabaseManager.get_all_accidents()
            print(f"✓ 查询成功，总记录数: {len(accidents)}")

    except Exception as e:
        print(f"✗ 数据库操作测试失败: {e}")
        traceback.print_exc()


def test_upload_route():
    """测试上传路由"""
    print("\n=== 测试上传路由 ===")

    try:
        from api_server import create_app
        import io

        app = create_app()

        with app.test_client() as client:
            # 创建测试文件数据
            csv_data = """accident_time,latitude,longitude,accident_type,severity,casualties,weather_condition,road_condition,location_desc
2024-01-01 08:30:00,39.9042,116.4074,追尾事故,一般,0,晴天,良好,某某路口
2024-01-01 09:15:00,39.9100,116.4200,碰撞事故,严重,2,雨天,湿滑,某某大街"""

            # 创建文件对象
            file_data = io.BytesIO(csv_data.encode('utf-8'))
            file_data.name = 'test.csv'

            print("1. 发送POST请求到 /api/upload...")

            # 发送POST请求
            response = client.post('/api/upload',
                                   data={'file': (file_data, 'test.csv')},
                                   content_type='multipart/form-data')

            print(f"响应状态码: {response.status_code}")
            print(f"响应内容: {response.get_json()}")

            if response.status_code == 200:
                print("✓ 上传接口测试成功")
            else:
                print(f"✗ 上传接口测试失败，状态码: {response.status_code}")

    except Exception as e:
        print(f"✗ 上传路由测试失败: {e}")
        traceback.print_exc()


def test_file_upload_validation():
    """测试文件上传验证"""
    print("\n=== 测试文件上传验证 ===")

    try:
        from api_server.routes.upload import allowed_file
        from config import Config

        print(f"允许的文件扩展名: {Config.ALLOWED_EXTENSIONS}")

        test_files = ['test.csv', 'test.xlsx', 'test.xls', 'test.txt', 'test.pdf']

        for filename in test_files:
            is_allowed = allowed_file(filename)
            status = "✓" if is_allowed else "✗"
            print(f"{status} {filename}: {'允许' if is_allowed else '不允许'}")

    except Exception as e:
        print(f"✗ 文件验证测试失败: {e}")
        traceback.print_exc()


def check_server_logs():
    """检查服务器可能的错误日志"""
    print("\n=== 检查可能的错误原因 ===")

    # 检查常见问题
    issues = []

    try:
        from config import Config

        # 检查上传目录权限
        upload_dir = Config.UPLOAD_FOLDER
        if not os.path.exists(upload_dir):
            issues.append("上传目录不存在")
        elif not os.access(upload_dir, os.W_OK):
            issues.append("上传目录没有写权限")

        # 检查数据库配置
        if not Config.SQLALCHEMY_DATABASE_URI:
            issues.append("数据库URI未配置")

        # 检查文件大小限制
        max_size = Config.MAX_CONTENT_LENGTH
        print(f"最大文件大小限制: {max_size / (1024 * 1024):.1f} MB")

    except Exception as e:
        issues.append(f"配置检查失败: {e}")

    if issues:
        print("发现的潜在问题:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("✓ 未发现明显的配置问题")


def main():
    """主函数"""
    print("交通事故系统 - 上传接口详细测试")
    print("=" * 60)

    # 测试文件解析
    data_list = test_file_parsing()

    if data_list:
        # 测试数据库操作
        test_database_operations(data_list)

    # 测试上传路由
    test_upload_route()

    # 测试文件验证
    test_file_upload_validation()

    # 检查可能的问题
    check_server_logs()

    print("\n" + "=" * 60)
    print("详细测试完成")

    print("\n建议检查:")
    print("1. 浏览器开发者工具的Network标签，查看具体的错误响应")
    print("2. 服务器控制台输出，查看Python异常信息")
    print("3. 上传的文件格式和内容是否符合要求")
    print("4. 文件大小是否超过限制")


if __name__ == '__main__':
    main()