# 🗺️ 坐标系转换使用指南

## 支持的坐标系

| 坐标系 | 代码 | 说明 | 使用场景 |
|--------|------|------|----------|
| WGS84 | `wgs84` | GPS原始坐标，国际标准 | GPS设备、国际地图 |
| GCJ02 | `gcj02` | 火星坐标系，国测局标准 | 高德地图、腾讯地图 |
| BD09 | `bd09` | 百度坐标系 | 百度地图 |

## 快速开始

### 基本转换

```python
from data_preprocessing import CoordinateConverter

# WGS84 → GCJ02（火星坐标）
lat, lon = 39.9042, 116.4074  # WGS84坐标
gcj_lat, gcj_lon = CoordinateConverter.wgs84_to_gcj02(lat, lon)
print(f"GCJ02: ({gcj_lat}, {gcj_lon})")

# GCJ02 → WGS84
wgs_lat, wgs_lon = CoordinateConverter.gcj02_to_wgs84(gcj_lat, gcj_lon)
print(f"WGS84: ({wgs_lat}, {wgs_lon})")

# WGS84 → BD09（百度坐标）
bd_lat, bd_lon = CoordinateConverter.wgs84_to_bd09(lat, lon)
print(f"BD09: ({bd_lat}, {bd_lon})")
```

### 批量转换

```python
# 准备坐标列表
coordinates = [
    (39.9042, 116.4074),  # 北京天安门
    (31.2304, 121.4737),  # 上海
    (23.1291, 113.2644),  # 广州
]

# 批量转换 WGS84 → GCJ02
gcj_coords = CoordinateConverter.convert_batch(
    coordinates,
    from_type='wgs84',
    to_type='gcj02'
)

for i, (lat, lon) in enumerate(gcj_coords):
    print(f"地点{i+1}: ({lat:.6f}, {lon:.6f})")
```

## 常见使用场景

### 场景1: GPS数据转换为高德地图坐标

```python
# GPS设备采集的WGS84坐标
gps_data = [
    {'lat': 39.9042, 'lon': 116.4074, 'time': '2024-01-01 08:00'},
    {'lat': 39.9043, 'lon': 116.4075, 'time': '2024-01-01 08:05'},
]

# 转换为GCJ02用于高德地图显示
for point in gps_data:
    gcj_lat, gcj_lon = CoordinateConverter.wgs84_to_gcj02(
        point['lat'], 
        point['lon']
    )
    point['gcj_lat'] = gcj_lat
    point['gcj_lon'] = gcj_lon
    print(f"{point['time']}: GCJ02({gcj_lat:.6f}, {gcj_lon:.6f})")
```

### 场景2: 百度地图数据转换为标准WGS84

```python
# 从百度地图获取的BD09坐标
baidu_coords = [
    (39.915, 116.404),
    (31.236, 121.480),
]

# 转换为WGS84标准坐标
wgs_coords = CoordinateConverter.convert_batch(
    baidu_coords,
    from_type='bd09',
    to_type='wgs84'
)

print("百度坐标 → WGS84:")
for bd, wgs in zip(baidu_coords, wgs_coords):
    print(f"  {bd} → {wgs}")
```

### 场景3: 数据导入时自动转换

```python
import pandas as pd
from data_preprocessing import CoordinateConverter

# 读取CSV文件（假设是WGS84坐标）
df = pd.read_csv('accidents.csv')

# 批量转换坐标
coords = list(zip(df['latitude'], df['longitude']))
gcj_coords = CoordinateConverter.convert_batch(
    coords,
    from_type='wgs84',
    to_type='gcj02'
)

# 添加转换后的坐标
df['gcj_latitude'] = [lat for lat, lon in gcj_coords]
df['gcj_longitude'] = [lon for lat, lon in gcj_coords]

# 保存
df.to_csv('accidents_gcj02.csv', index=False)
```

## API参考

### 单点转换

```python
# WGS84 → GCJ02
CoordinateConverter.wgs84_to_gcj02(lat, lon)

# GCJ02 → WGS84
CoordinateConverter.gcj02_to_wgs84(lat, lon)

# GCJ02 → BD09
CoordinateConverter.gcj02_to_bd09(lat, lon)

# BD09 → GCJ02
CoordinateConverter.bd09_to_gcj02(lat, lon)

# WGS84 → BD09（直接）
CoordinateConverter.wgs84_to_bd09(lat, lon)

# BD09 → WGS84（直接）
CoordinateConverter.bd09_to_wgs84(lat, lon)
```

### 批量转换

```python
CoordinateConverter.convert_batch(
    coordinates,      # 坐标列表 [(lat1, lon1), (lat2, lon2), ...]
    from_type='wgs84',  # 源坐标系
    to_type='gcj02'     # 目标坐标系
)
```

### 辅助函数

```python
# 判断是否在中国境外
is_foreign = CoordinateConverter.is_out_of_china(lat, lon)
# 境外坐标不做转换（返回原值）
```

## 转换精度

| 转换类型 | 精度 | 说明 |
|---------|------|------|
| WGS84 ↔ GCJ02 | ~10-100米 | 使用官方算法，精度较高 |
| GCJ02 ↔ BD09 | ~10米 | 百度偏移算法 |
| WGS84 ↔ BD09 | ~10-100米 | 经过两次转换 |

## 注意事项

### 1. 境外坐标
境外坐标（中国大陆以外）不会进行偏移转换，直接返回原值。

```python
# 境外坐标（美国纽约）
lat, lon = 40.7128, -74.0060
gcj_lat, gcj_lon = CoordinateConverter.wgs84_to_gcj02(lat, lon)
# 返回值与输入值相同
```

### 2. 坐标顺序
**重要**: 所有函数都使用 `(纬度, 经度)` 顺序！

```python
# 正确 ✅
lat, lon = 39.9042, 116.4074
result = CoordinateConverter.wgs84_to_gcj02(lat, lon)

# 错误 ❌（经纬度顺序颠倒）
result = CoordinateConverter.wgs84_to_gcj02(lon, lat)
```

### 3. 精度损失
多次转换会累积误差，建议：
- 原始数据保存WGS84坐标
- 显示时根据地图类型实时转换

### 4. 性能优化
批量转换比单点转换效率更高：

```python
# 推荐 ✅（批量）
coords = [(lat1, lon1), (lat2, lon2), ...]
result = CoordinateConverter.convert_batch(coords, 'wgs84', 'gcj02')

# 不推荐 ❌（循环单点）
result = []
for lat, lon in coords:
    result.append(CoordinateConverter.wgs84_to_gcj02(lat, lon))
```

## 实际案例

### 案例1: 交通事故数据转换

```python
from database import DatabaseManager
from data_preprocessing import CoordinateConverter
import pandas as pd

# 获取所有事故数据（假设是WGS84）
accidents = DatabaseManager.get_all_accidents()

# 提取坐标
coords = [(acc.latitude, acc.longitude) for acc in accidents]

# 转换为GCJ02（用于高德地图展示）
gcj_coords = CoordinateConverter.convert_batch(
    coords,
    from_type='wgs84',
    to_type='gcj02'
)

# 更新数据库或导出
for acc, (gcj_lat, gcj_lon) in zip(accidents, gcj_coords):
    print(f"事故ID {acc.id}: WGS84({acc.latitude}, {acc.longitude}) "
          f"→ GCJ02({gcj_lat:.6f}, {gcj_lon:.6f})")
```

### 案例2: 地图API适配

```python
def get_coordinates_for_map(lat, lon, map_type='amap'):
    """
    根据地图类型返回正确的坐标
    
    Args:
        lat: 原始纬度（WGS84）
        lon: 原始经度（WGS84）
        map_type: 地图类型 ('amap', 'baidu', 'google')
        
    Returns:
        (lat, lon): 对应地图的坐标
    """
    if map_type == 'amap':  # 高德地图
        return CoordinateConverter.wgs84_to_gcj02(lat, lon)
    elif map_type == 'baidu':  # 百度地图
        return CoordinateConverter.wgs84_to_bd09(lat, lon)
    else:  # Google、Leaflet等使用WGS84
        return lat, lon

# 使用
lat, lon = 39.9042, 116.4074
amap_coords = get_coordinates_for_map(lat, lon, 'amap')
baidu_coords = get_coordinates_for_map(lat, lon, 'baidu')
```

## 测试代码

```python
def test_coordinate_conversion():
    """测试坐标转换功能"""
    # 测试点：北京天安门
    wgs_lat, wgs_lon = 39.9042, 116.4074
    
    # WGS84 → GCJ02 → WGS84
    gcj_lat, gcj_lon = CoordinateConverter.wgs84_to_gcj02(wgs_lat, wgs_lon)
    back_lat, back_lon = CoordinateConverter.gcj02_to_wgs84(gcj_lat, gcj_lon)
    
    print(f"原始坐标: ({wgs_lat}, {wgs_lon})")
    print(f"GCJ02:   ({gcj_lat:.6f}, {gcj_lon:.6f})")
    print(f"还原坐标: ({back_lat:.6f}, {back_lon:.6f})")
    print(f"误差: {abs(wgs_lat-back_lat):.8f}, {abs(wgs_lon-back_lon):.8f}")
    
    # 批量测试
    test_coords = [
        (39.9042, 116.4074),  # 北京
        (31.2304, 121.4737),  # 上海
        (23.1291, 113.2644),  # 广州
    ]
    
    print("\n批量转换测试:")
    gcj_coords = CoordinateConverter.convert_batch(
        test_coords, 'wgs84', 'gcj02'
    )
    for orig, conv in zip(test_coords, gcj_coords):
        print(f"  {orig} → {conv}")

if __name__ == '__main__':
    test_coordinate_conversion()
```

---

**坐标系转换完整支持！** 🗺️

