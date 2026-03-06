#!/usr/bin/env python3
"""
修复数据库字符集问题
"""
import sys
import os
import pymysql

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config


def check_database_charset():
    """检查数据库字符集"""
    print("=== 检查数据库字符集 ===")

    try:
        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset='utf8mb4'
        )

        with connection.cursor() as cursor:
            # 检查数据库字符集
            cursor.execute("SELECT @@character_set_database, @@collation_database")
            db_charset = cursor.fetchone()
            print(f"数据库字符集: {db_charset[0]}")
            print(f"数据库排序规则: {db_charset[1]}")

            # 检查表字符集
            cursor.execute("SHOW TABLE STATUS WHERE Name = 'accidents'")
            table_info = cursor.fetchone()
            if table_info:
                print(f"accidents表排序规则: {table_info[14]}")  # Collation字段
            else:
                print("accidents表不存在")

            # 检查列字符集
            cursor.execute("SHOW FULL COLUMNS FROM accidents WHERE Field = 'accident_type'")
            column_info = cursor.fetchone()
            if column_info:
                print(f"accident_type列排序规则: {column_info[2]}")  # Collation字段

        connection.close()

    except Exception as e:
        print(f"检查失败: {e}")


def fix_database_charset():
    """修复数据库字符集"""
    print("\n=== 修复数据库字符集 ===")

    try:
        # 连接到MySQL服务器（不指定数据库）
        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            charset='utf8mb4'
        )

        with connection.cursor() as cursor:
            print("1. 删除现有数据库...")
            cursor.execute(f"DROP DATABASE IF EXISTS {Config.DB_NAME}")

            print("2. 创建新数据库（使用utf8mb4字符集）...")
            cursor.execute(f"""
                CREATE DATABASE {Config.DB_NAME} 
                DEFAULT CHARACTER SET utf8mb4 
                COLLATE utf8mb4_unicode_ci
            """)

            print("3. 使用新数据库...")
            cursor.execute(f"USE {Config.DB_NAME}")

            print("4. 创建accidents表...")
            cursor.execute("""
                CREATE TABLE accidents (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
                    accident_time DATETIME NOT NULL COMMENT '事故时间',
                    latitude FLOAT NOT NULL COMMENT '纬度',
                    longitude FLOAT NOT NULL COMMENT '经度',
                    accident_type VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '事故类型',
                    severity VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '严重程度',
                    casualties INT DEFAULT 0 COMMENT '伤亡人数',
                    weather_condition VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '天气状况',
                    road_condition VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '路况',
                    location_desc VARCHAR(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '地点描述',
                    cluster_id INT COMMENT '所属聚类ID',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    INDEX idx_accident_time (accident_time),
                    INDEX idx_cluster_id (cluster_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='事故记录表'
            """)

            print("5. 创建clusters表...")
            cursor.execute("""
                CREATE TABLE clusters (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
                    center_latitude FLOAT NOT NULL COMMENT '中心纬度',
                    center_longitude FLOAT NOT NULL COMMENT '中心经度',
                    accident_count INT DEFAULT 0 COMMENT '事故数量',
                    radius FLOAT COMMENT '热点半径(km)',
                    severity_score FLOAT COMMENT '严重程度评分',
                    main_accident_type VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '主要事故类型',
                    main_time_period VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '主要时段',
                    suggestions TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '治理建议',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='聚类结果表'
            """)

            print("6. 创建weather表...")
            cursor.execute("""
                CREATE TABLE weather (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
                    record_time DATETIME NOT NULL COMMENT '记录时间',
                    temperature FLOAT COMMENT '温度(℃)',
                    humidity FLOAT COMMENT '湿度(%)',
                    rainfall FLOAT COMMENT '降雨量(mm)',
                    wind_speed FLOAT COMMENT '风速(m/s)',
                    visibility FLOAT COMMENT '能见度(km)',
                    weather_type VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '天气类型',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    INDEX idx_record_time (record_time)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='天气信息表'
            """)

            print("7. 添加外键约束...")
            cursor.execute("""
                ALTER TABLE accidents 
                ADD CONSTRAINT fk_cluster 
                FOREIGN KEY (cluster_id) REFERENCES clusters(id) 
                ON DELETE SET NULL
                ON UPDATE CASCADE
            """)

            connection.commit()
            print("✓ 数据库字符集修复完成！")

        connection.close()

    except Exception as e:
        print(f"修复失败: {e}")
        import traceback
        traceback.print_exc()


def test_chinese_insert():
    """测试中文数据插入"""
    print("\n=== 测试中文数据插入 ===")

    try:
        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset='utf8mb4'
        )

        with connection.cursor() as cursor:
            # 插入测试数据
            test_data = {
                'accident_time': '2024-01-01 08:30:00',
                'latitude': 39.9042,
                'longitude': 116.4074,
                'accident_type': '追尾事故',
                'severity': '一般',
                'casualties': 0,
                'weather_condition': '晴天',
                'road_condition': '良好',
                'location_desc': '某某路口'
            }

            sql = """
                INSERT INTO accidents 
                (accident_time, latitude, longitude, accident_type, severity, casualties, weather_condition, road_condition, location_desc)
                VALUES (%(accident_time)s, %(latitude)s, %(longitude)s, %(accident_type)s, %(severity)s, %(casualties)s, %(weather_condition)s, %(road_condition)s, %(location_desc)s)
            """

            cursor.execute(sql, test_data)
            connection.commit()

            # 查询验证
            cursor.execute("SELECT * FROM accidents WHERE id = LAST_INSERT_ID()")
            result = cursor.fetchone()

            print(f"✓ 中文数据插入成功！")
            print(f"  ID: {result[0]}")
            print(f"  事故类型: {result[4]}")
            print(f"  严重程度: {result[5]}")
            print(f"  天气状况: {result[7]}")
            print(f"  地点描述: {result[9]}")

        connection.close()

    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    print("数据库字符集修复工具")
    print("=" * 50)

    # 检查当前字符集
    check_database_charset()

    # 询问是否修复
    print("\n是否要修复数据库字符集？这将删除现有数据！")
    choice = input("输入 'yes' 确认修复: ")

    if choice.lower() == 'yes':
        # 修复字符集
        fix_database_charset()

        # 测试中文插入
        test_chinese_insert()

        print("\n" + "=" * 50)
        print("修复完成！现在可以正常上传中文数据了。")
    else:
        print("取消修复")


if __name__ == '__main__':
    main()