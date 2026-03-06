-- 交通事故热点分析系统数据库初始化脚本

-- 创建数据库
CREATE DATABASE IF NOT EXISTS traffic_analysis DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE traffic_analysis;

-- 事故记录表
CREATE TABLE IF NOT EXISTS accidents (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    accident_time DATETIME NOT NULL COMMENT '事故时间',
    latitude FLOAT NOT NULL COMMENT '纬度',
    longitude FLOAT NOT NULL COMMENT '经度',
    accident_type VARCHAR(50) COMMENT '事故类型',
    severity VARCHAR(20) COMMENT '严重程度',
    casualties INT DEFAULT 0 COMMENT '伤亡人数',
    weather_condition VARCHAR(50) COMMENT '天气状况',
    road_condition VARCHAR(50) COMMENT '路况',
    location_desc VARCHAR(200) COMMENT '地点描述',
    cluster_id INT COMMENT '所属聚类ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_accident_time (accident_time),
    INDEX idx_cluster_id (cluster_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='事故记录表';

-- 聚类结果表
CREATE TABLE IF NOT EXISTS clusters (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    center_latitude FLOAT NOT NULL COMMENT '中心纬度',
    center_longitude FLOAT NOT NULL COMMENT '中心经度',
    accident_count INT DEFAULT 0 COMMENT '事故数量',
    radius FLOAT COMMENT '热点半径(km)',
    severity_score FLOAT COMMENT '严重程度评分',
    main_accident_type VARCHAR(50) COMMENT '主要事故类型',
    main_time_period VARCHAR(50) COMMENT '主要时段',
    suggestions TEXT COMMENT '治理建议',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='聚类结果表';

-- 天气信息表
CREATE TABLE IF NOT EXISTS weather (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    record_time DATETIME NOT NULL COMMENT '记录时间',
    temperature FLOAT COMMENT '温度(℃)',
    humidity FLOAT COMMENT '湿度(%)',
    rainfall FLOAT COMMENT '降雨量(mm)',
    wind_speed FLOAT COMMENT '风速(m/s)',
    visibility FLOAT COMMENT '能见度(km)',
    weather_type VARCHAR(50) COMMENT '天气类型',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_record_time (record_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='天气信息表';

-- 添加外键约束（如果不存在）
-- 注意：如果已经存在旧的约束，需要先删除
-- ALTER TABLE accidents DROP FOREIGN KEY accidents_ibfk_1;

-- 添加新的外键约束，设置级联删除为SET NULL
ALTER TABLE accidents 
ADD CONSTRAINT fk_cluster 
FOREIGN KEY (cluster_id) REFERENCES clusters(id) 
ON DELETE SET NULL
ON UPDATE CASCADE;

