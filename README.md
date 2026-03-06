# 🚦 交通事故热点分析系统

基于 Python + Flask + HTML 的交通事故热点智能分析系统，采用 K-Means 聚类算法挖掘事故热点，实现数据可视化展示、成因分析与治理建议输出。

## ✨ 功能特性

- 📊 **数据管理**: 支持CSV/Excel格式事故数据上传和预处理
- 🧠 **智能聚类**: 基于K-Means算法自动识别事故热点区域
- 🗺️ **地图展示**: 使用Leaflet地图可视化热点分布
- 📈 **统计分析**: 多维度统计图表（事故类型、时段分布等）
- 📄 **报表生成**: 自动生成PDF/Word格式分析报告
- ⏰ **定时任务**: 支持每日自动聚类和周报生成
- 🔍 **热点详情**: 查看每个热点的详细信息和治理建议

## 🏗️ 系统架构

```
交通事故热点分析系统/
├── api_server/          # 后端API服务
│   ├── app.py          # Flask应用主文件
│   └── routes/         # 路由模块
├── database/           # 数据库模块
│   ├── models.py       # 数据模型
│   └── db_manager.py   # 数据库管理
├── data_preprocessing/ # 数据预处理模块
│   ├── data_cleaner.py # 数据清洗
│   └── file_parser.py  # 文件解析
├── ml_clustering/      # 机器学习聚类模块
│   ├── kmeans_cluster.py    # K-Means实现
│   └── cluster_analyzer.py  # 聚类分析
├── report_engine/      # 报表生成模块
│   └── report_generator.py
├── scheduler/          # 任务调度模块
│   └── task_scheduler.py
├── templates/          # HTML模板
│   └── index.html
├── static/            # 静态资源
│   ├── css/
│   └── js/
├── config.py          # 配置文件
├── requirements.txt   # 依赖包
└── run.py            # 启动脚本
```

## 📋 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | HTML5 + CSS3 + JavaScript | 页面展示和交互 |
| 地图 | Leaflet.js | 地图展示和标记 |
| 图表 | Chart.js | 数据可视化 |
| 后端 | Flask 2.3+ | Web框架 |
| 数据库 | MySQL | 数据存储 |
| 机器学习 | scikit-learn | K-Means聚类 |
| 数据处理 | pandas + numpy | 数据清洗和分析 |
| 报表 | ReportLab + python-docx | PDF/Word报告生成 |
| 调度 | APScheduler | 定时任务 |

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- MySQL 5.7+
- 现代浏览器（Chrome、Firefox、Edge等）

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖包
pip install -r requirements.txt
```

### 3. 配置数据库

```bash
# 登录MySQL
mysql -u root -p

# 执行初始化脚本
source init_db.sql
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=traffic_analysis

# Flask配置
FLASK_ENV=development
SECRET_KEY=your_secret_key
```

### 5. 启动系统

```bash
python run.py
```

系统将在 `http://localhost:5000` 启动。

## 📖 使用指南

### 1. 上传数据

1. 点击"上传数据"按钮
2. 选择CSV或Excel格式的事故数据文件
3. 系统自动清洗和验证数据

**数据格式要求：**

必需字段：
- `accident_time`: 事故时间（YYYY-MM-DD HH:MM:SS）
- `latitude`: 纬度（浮点数）
- `longitude`: 经度（浮点数）

可选字段：
- `accident_type`: 事故类型
- `severity`: 严重程度
- `casualties`: 伤亡人数
- `weather_condition`: 天气状况
- `road_condition`: 路况
- `location_desc`: 地点描述

### 2. 训练模型

1. 点击"训练模型"按钮
2. 系统自动确定最优聚类数量
3. 执行K-Means聚类分析
4. 生成热点区域和分析结果

### 3. 查看结果

- **地图展示**: 查看热点在地图上的分布
- **统计图表**: 查看事故类型、时段分布等
- **热点列表**: 查看详细的热点排行榜
- **热点详情**: 点击标记或"详情"按钮查看具体信息

### 4. 生成报告

点击"生成报告"按钮，系统自动生成包含以下内容的分析报告：

- 数据概览统计
- 热点区域详情
- 事故分布分析
- 治理建议

## 🔧 API 接口

### 数据上传

```http
POST /api/upload
Content-Type: multipart/form-data

参数:
- file: 数据文件

响应:
{
  "success": true,
  "message": "上传成功",
  "data": {
    "total_count": 100,
    "valid_count": 95,
    "invalid_count": 5
  }
}
```

### 模型训练

```http
POST /api/train
Content-Type: application/json

Body:
{
  "n_clusters": 5,  // 可选
  "auto_k": true    // 可选，自动确定K值
}

响应:
{
  "success": true,
  "message": "训练完成",
  "data": {
    "n_clusters": 5,
    "total_accidents": 100,
    "clusters": [...]
  }
}
```

### 获取热点列表

```http
GET /api/hotspots

响应:
{
  "success": true,
  "data": {
    "total": 5,
    "hotspots": [...]
  }
}
```

### 获取热点详情

```http
GET /api/hotspots/{id}

响应:
{
  "success": true,
  "data": {
    "id": 1,
    "center_latitude": 39.9042,
    "center_longitude": 116.4074,
    ...
  }
}
```

### 获取统计信息

```http
GET /api/statistics

响应:
{
  "success": true,
  "data": {
    "total_count": 100,
    "total_hotspots": 5,
    "type_stats": [...],
    "hour_stats": [...]
  }
}
```

### 生成报告

```http
GET /api/report          # PDF格式
GET /api/report/word     # Word格式

响应: 文件下载
```

## ⏰ 定时任务

系统支持以下定时任务：

1. **每日聚类任务**: 每天凌晨2点自动执行聚类分析
2. **周报生成任务**: 每周一早上8点自动生成周报

可在 `run.py` 中修改任务时间。

## 🎨 数据可视化

### 地图展示

- 使用热力标记显示事故热点
- 圆形覆盖层表示影响范围
- 点击标记查看详情
- 支持缩放和平移

### 统计图表

- 饼图：事故类型分布
- 柱状图：事故时段分布
- 动态加载和更新

## 📊 聚类算法

### K-Means 聚类

- 基于事故地理位置（经纬度）进行聚类
- 支持自动确定最优K值（肘部法）
- 支持增量更新（MiniBatchKMeans）
- 输出聚类中心和统计信息

### 热点分析

每个热点包含以下分析：

- 事故数量统计
- 事故类型分布
- 时段分布分析
- 严重程度评分
- 影响半径计算
- 治理建议生成

## 🛡️ 数据清洗

自动处理以下问题：

- ✅ 删除重复记录
- ✅ 处理缺失值
- ✅ 验证经纬度范围
- ✅ 标准化时间格式
- ✅ 标准化分类字段
- ✅ 删除异常值

## 📝 开发说明

### 添加新的事故类型

修改 `data_preprocessing/data_cleaner.py` 中的 `type_mapping`:

```python
type_mapping = {
    '新类型': '标准类型名称',
    ...
}
```

### 修改聚类参数

在 `config.py` 中调整参数：

```python
DEFAULT_K_VALUE = 5      # 默认聚类数
MIN_CLUSTER_SIZE = 3     # 最小聚类大小
MAX_K_VALUE = 20         # 最大K值
```

### 自定义报告模板

修改 `report_engine/report_generator.py` 中的报告生成逻辑。

## 🐛 故障排查

### 数据库连接失败

检查 `.env` 文件中的数据库配置是否正确。

### 文件上传失败

检查文件格式是否为CSV或Excel，且包含必需字段。

### 聚类失败

确保数据量足够（至少3条记录），且经纬度数据有效。

## 📄 许可证

MIT License

## 👥 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题，请提交 Issue 或联系开发团队。

---

**© 2024 交通事故热点分析系统**

