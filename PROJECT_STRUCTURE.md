# 项目结构说明

## 📁 完整目录结构

```
交通事故热点分析系统/
│
├── 📄 run.py                      # 系统启动文件
├── 📄 config.py                   # 配置文件
├── 📄 requirements.txt            # Python依赖包
├── 📄 .gitignore                  # Git忽略文件
├── 📄 init_db.sql                 # 数据库初始化脚本
├── 📄 sample_data.csv             # 示例数据
│
├── 📄 start.bat                   # Windows启动脚本
├── 📄 start.sh                    # Linux/Mac启动脚本
│
├── 📖 README.md                   # 项目说明文档
├── 📖 QUICKSTART.md               # 快速开始指南
├── 📖 DEPLOY.md                   # 部署指南
├── 📖 PROJECT_STRUCTURE.md        # 本文件
├── 📖 开发文档.md                 # 原始需求文档
│
├── 📂 api_server/                 # 后端API服务模块
│   ├── __init__.py
│   ├── app.py                     # Flask应用主文件
│   └── routes/                    # 路由模块
│       ├── __init__.py            # 路由注册
│       ├── index.py               # 主页路由
│       ├── upload.py              # 文件上传路由
│       ├── train.py               # 模型训练路由
│       ├── hotspot.py             # 热点查询路由
│       ├── statistics.py          # 统计分析路由
│       └── report.py              # 报表生成路由
│
├── 📂 database/                   # 数据库模块
│   ├── __init__.py
│   ├── models.py                  # 数据模型（ORM）
│   │   ├── Accident              # 事故记录模型
│   │   ├── Cluster               # 聚类结果模型
│   │   └── Weather               # 天气信息模型
│   └── db_manager.py              # 数据库管理类
│
├── 📂 data_preprocessing/         # 数据预处理模块
│   ├── __init__.py
│   ├── data_cleaner.py            # 数据清洗
│   │   ├── 删除重复记录
│   │   ├── 处理缺失值
│   │   ├── 验证经纬度
│   │   ├── 标准化时间格式
│   │   └── 删除异常值
│   └── file_parser.py             # 文件解析
│       ├── CSV解析
│       ├── Excel解析
│       └── 列名标准化
│
├── 📂 ml_clustering/              # 机器学习聚类模块
│   ├── __init__.py
│   ├── kmeans_cluster.py          # K-Means聚类算法
│   │   ├── 标准聚类
│   │   ├── 增量更新
│   │   ├── 最优K值计算
│   │   └── 模型保存/加载
│   └── cluster_analyzer.py        # 聚类分析器
│       ├── 事故类型分析
│       ├── 时段分布分析
│       ├── 严重程度评分
│       ├── 半径计算
│       └── 建议生成
│
├── 📂 report_engine/              # 报表生成模块
│   ├── __init__.py
│   └── report_generator.py        # 报表生成器
│       ├── PDF报告生成
│       └── Word报告生成
│
├── 📂 scheduler/                  # 任务调度模块
│   ├── __init__.py
│   └── task_scheduler.py          # 任务调度器
│       ├── 每日聚类任务
│       └── 周报生成任务
│
├── 📂 templates/                  # HTML模板
│   └── index.html                 # 主页模板
│
├── 📂 static/                     # 静态资源
│   ├── css/
│   │   └── style.css              # 主样式表
│   └── js/
│       └── main.js                # 主JavaScript文件
│
├── 📂 uploads/                    # 上传文件目录（自动创建）
├── 📂 reports/                    # 报告文件目录（自动创建）
└── 📂 venv/                       # Python虚拟环境（自动创建）
```

## 📦 核心模块说明

### 1. API Server（后端服务）

**文件**: `api_server/`

**功能**: 
- Flask Web框架
- RESTful API接口
- 路由管理
- 错误处理

**主要接口**:
- `POST /api/upload` - 上传数据
- `POST /api/train` - 训练模型
- `GET /api/hotspots` - 获取热点列表
- `GET /api/hotspots/<id>` - 获取热点详情
- `GET /api/statistics` - 获取统计信息
- `GET /api/report` - 生成报告

### 2. Database（数据库）

**文件**: `database/`

**功能**:
- SQLAlchemy ORM
- 数据模型定义
- 数据库操作封装

**数据表**:
- `accidents` - 事故记录表
- `clusters` - 聚类结果表
- `weather` - 天气信息表

### 3. Data Preprocessing（数据预处理）

**文件**: `data_preprocessing/`

**功能**:
- 文件解析（CSV/Excel）
- 数据清洗
- 数据验证
- 格式标准化

**处理流程**:
```
原始数据 → 解析 → 清洗 → 验证 → 标准化 → 入库
```

### 4. ML Clustering（机器学习聚类）

**文件**: `ml_clustering/`

**功能**:
- K-Means聚类算法
- 自动确定最优K值
- 聚类分析
- 特征提取

**算法流程**:
```
事故数据 → 特征提取 → K-Means聚类 → 结果分析 → 生成建议
```

### 5. Report Engine（报表生成）

**文件**: `report_engine/`

**功能**:
- PDF报告生成
- Word报告生成
- 数据可视化
- 自动排版

**报告内容**:
- 数据概览
- 热点详情
- 统计图表
- 治理建议

### 6. Scheduler（任务调度）

**文件**: `scheduler/`

**功能**:
- 定时任务调度
- 自动化分析
- 报告生成

**任务类型**:
- 每日自动聚类
- 周报自动生成

### 7. Frontend（前端）

**文件**: `templates/`, `static/`

**功能**:
- 响应式网页设计
- 交互式地图展示
- 数据可视化图表
- 实时数据更新

**技术栈**:
- HTML5 + CSS3
- JavaScript (ES6+)
- Leaflet.js (地图)
- Chart.js (图表)

## 🔄 数据流程

### 1. 数据上传流程

```
用户上传文件
    ↓
FileParser解析文件
    ↓
DataCleaner清洗数据
    ↓
验证数据有效性
    ↓
DatabaseManager保存到数据库
    ↓
返回上传结果
```

### 2. 模型训练流程

```
触发训练请求
    ↓
从数据库读取事故数据
    ↓
DataCleaner准备聚类数据
    ↓
KMeansCluster执行聚类
    ↓
ClusterAnalyzer分析聚类
    ↓
保存聚类结果
    ↓
返回训练结果
```

### 3. 数据展示流程

```
前端请求数据
    ↓
API查询数据库
    ↓
格式化数据
    ↓
返回JSON数据
    ↓
前端渲染展示
```

## 🗄️ 数据库设计

### accidents（事故记录表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| accident_time | DATETIME | 事故时间 |
| latitude | FLOAT | 纬度 |
| longitude | FLOAT | 经度 |
| accident_type | VARCHAR(50) | 事故类型 |
| severity | VARCHAR(20) | 严重程度 |
| casualties | INT | 伤亡人数 |
| weather_condition | VARCHAR(50) | 天气状况 |
| road_condition | VARCHAR(50) | 路况 |
| location_desc | VARCHAR(200) | 地点描述 |
| cluster_id | INT | 所属聚类ID |
| created_at | DATETIME | 创建时间 |

### clusters（聚类结果表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| center_latitude | FLOAT | 中心纬度 |
| center_longitude | FLOAT | 中心经度 |
| accident_count | INT | 事故数量 |
| radius | FLOAT | 热点半径(km) |
| severity_score | FLOAT | 严重程度评分 |
| main_accident_type | VARCHAR(50) | 主要事故类型 |
| main_time_period | VARCHAR(50) | 主要时段 |
| suggestions | TEXT | 治理建议 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### weather（天气信息表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| record_time | DATETIME | 记录时间 |
| temperature | FLOAT | 温度(℃) |
| humidity | FLOAT | 湿度(%) |
| rainfall | FLOAT | 降雨量(mm) |
| wind_speed | FLOAT | 风速(m/s) |
| visibility | FLOAT | 能见度(km) |
| weather_type | VARCHAR(50) | 天气类型 |
| created_at | DATETIME | 创建时间 |

## 🔧 配置说明

### config.py

核心配置项：

- **数据库配置**: MySQL连接参数
- **Flask配置**: 密钥、调试模式
- **上传配置**: 文件大小、允许格式
- **聚类配置**: K值范围、最小聚类大小
- **路径配置**: 上传目录、报告目录

### .env

环境变量（不提交到Git）：

- 数据库密码
- 密钥
- 敏感配置

## 📚 依赖包说明

### 核心依赖

- **Flask**: Web框架
- **Flask-SQLAlchemy**: ORM
- **Flask-CORS**: 跨域支持
- **pandas**: 数据处理
- **numpy**: 数值计算
- **scikit-learn**: 机器学习
- **PyMySQL**: MySQL驱动
- **reportlab**: PDF生成
- **python-docx**: Word生成
- **APScheduler**: 任务调度

## 🚀 扩展建议

### 功能扩展

1. **用户系统**: 添加用户登录和权限管理
2. **数据导出**: 支持导出Excel、CSV等格式
3. **实时预警**: 基于热点预测实时预警
4. **移动端**: 开发移动端应用
5. **数据对接**: 对接交警数据系统

### 算法优化

1. **DBSCAN算法**: 支持密度聚类
2. **时空聚类**: 考虑时间维度
3. **深度学习**: 使用神经网络预测
4. **特征工程**: 增加更多特征维度

### 性能优化

1. **缓存系统**: 使用Redis缓存热点数据
2. **异步处理**: 使用Celery处理耗时任务
3. **数据库优化**: 增加索引、分表
4. **CDN加速**: 静态资源CDN

## 📞 技术支持

遇到问题？查看：
- [README.md](README.md) - 完整文档
- [QUICKSTART.md](QUICKSTART.md) - 快速入门
- [DEPLOY.md](DEPLOY.md) - 部署指南

---

**© 2024 交通事故热点分析系统**

