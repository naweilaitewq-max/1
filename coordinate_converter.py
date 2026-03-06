"""
坐标系转换模块
支持：WGS84、GCJ02（火星坐标）、BD09（百度坐标）
"""
import math

class CoordinateConverter:
    """坐标系转换器"""
    
    # 常量
    X_PI = math.pi * 3000.0 / 180.0
    PI = math.pi
    A = 6378245.0  # 长半轴
    EE = 0.00669342162296594323  # 偏心率平方
    
    @staticmethod
    def is_out_of_china(lat, lon):
        """
        判断是否在中国境外
        
        Args:
            lat: 纬度
            lon: 经度
            
        Returns:
            bool: True表示在境外
        """
        if lon < 72.004 or lon > 137.8347:
            return True
        if lat < 0.8293 or lat > 55.8271:
            return True
        return False
    
    @staticmethod
    def _transform_lat(x, y):
        """纬度转换"""
        ret = (-100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 
               0.1 * x * y + 0.2 * math.sqrt(abs(x)))
        ret += (20.0 * math.sin(6.0 * x * CoordinateConverter.PI) + 
                20.0 * math.sin(2.0 * x * CoordinateConverter.PI)) * 2.0 / 3.0
        ret += (20.0 * math.sin(y * CoordinateConverter.PI) + 
                40.0 * math.sin(y / 3.0 * CoordinateConverter.PI)) * 2.0 / 3.0
        ret += (160.0 * math.sin(y / 12.0 * CoordinateConverter.PI) + 
                320 * math.sin(y * CoordinateConverter.PI / 30.0)) * 2.0 / 3.0
        return ret
    
    @staticmethod
    def _transform_lon(x, y):
        """经度转换"""
        ret = (300.0 + x + 2.0 * y + 0.1 * x * x + 
               0.1 * x * y + 0.1 * math.sqrt(abs(x)))
        ret += (20.0 * math.sin(6.0 * x * CoordinateConverter.PI) + 
                20.0 * math.sin(2.0 * x * CoordinateConverter.PI)) * 2.0 / 3.0
        ret += (20.0 * math.sin(x * CoordinateConverter.PI) + 
                40.0 * math.sin(x / 3.0 * CoordinateConverter.PI)) * 2.0 / 3.0
        ret += (150.0 * math.sin(x / 12.0 * CoordinateConverter.PI) + 
                300.0 * math.sin(x / 30.0 * CoordinateConverter.PI)) * 2.0 / 3.0
        return ret
    
    @staticmethod
    def wgs84_to_gcj02(lat, lon):
        """
        WGS84转GCJ02（火星坐标）
        
        Args:
            lat: WGS84纬度
            lon: WGS84经度
            
        Returns:
            (gcj_lat, gcj_lon): GCJ02坐标
        """
        if CoordinateConverter.is_out_of_china(lat, lon):
            return lat, lon
        
        dlat = CoordinateConverter._transform_lat(lon - 105.0, lat - 35.0)
        dlon = CoordinateConverter._transform_lon(lon - 105.0, lat - 35.0)
        
        radlat = lat / 180.0 * CoordinateConverter.PI
        magic = math.sin(radlat)
        magic = 1 - CoordinateConverter.EE * magic * magic
        sqrtmagic = math.sqrt(magic)
        
        dlat = (dlat * 180.0) / ((CoordinateConverter.A * (1 - CoordinateConverter.EE)) / 
                                   (magic * sqrtmagic) * CoordinateConverter.PI)
        dlon = (dlon * 180.0) / (CoordinateConverter.A / sqrtmagic * 
                                   math.cos(radlat) * CoordinateConverter.PI)
        
        mglat = lat + dlat
        mglon = lon + dlon
        
        return mglat, mglon
    
    @staticmethod
    def gcj02_to_wgs84(lat, lon):
        """
        GCJ02转WGS84（精确转换）
        
        Args:
            lat: GCJ02纬度
            lon: GCJ02经度
            
        Returns:
            (wgs_lat, wgs_lon): WGS84坐标
        """
        if CoordinateConverter.is_out_of_china(lat, lon):
            return lat, lon
        
        dlat = CoordinateConverter._transform_lat(lon - 105.0, lat - 35.0)
        dlon = CoordinateConverter._transform_lon(lon - 105.0, lat - 35.0)
        
        radlat = lat / 180.0 * CoordinateConverter.PI
        magic = math.sin(radlat)
        magic = 1 - CoordinateConverter.EE * magic * magic
        sqrtmagic = math.sqrt(magic)
        
        dlat = (dlat * 180.0) / ((CoordinateConverter.A * (1 - CoordinateConverter.EE)) / 
                                   (magic * sqrtmagic) * CoordinateConverter.PI)
        dlon = (dlon * 180.0) / (CoordinateConverter.A / sqrtmagic * 
                                   math.cos(radlat) * CoordinateConverter.PI)
        
        mglat = lat - dlat
        mglon = lon - dlon
        
        return mglat, mglon
    
    @staticmethod
    def gcj02_to_bd09(lat, lon):
        """
        GCJ02转BD09（百度坐标）
        
        Args:
            lat: GCJ02纬度
            lon: GCJ02经度
            
        Returns:
            (bd_lat, bd_lon): BD09坐标
        """
        z = math.sqrt(lon * lon + lat * lat) + 0.00002 * math.sin(lat * CoordinateConverter.X_PI)
        theta = math.atan2(lat, lon) + 0.000003 * math.cos(lon * CoordinateConverter.X_PI)
        
        bd_lon = z * math.cos(theta) + 0.0065
        bd_lat = z * math.sin(theta) + 0.006
        
        return bd_lat, bd_lon
    
    @staticmethod
    def bd09_to_gcj02(lat, lon):
        """
        BD09转GCJ02
        
        Args:
            lat: BD09纬度
            lon: BD09经度
            
        Returns:
            (gcj_lat, gcj_lon): GCJ02坐标
        """
        x = lon - 0.0065
        y = lat - 0.006
        z = math.sqrt(x * x + y * y) - 0.00002 * math.sin(y * CoordinateConverter.X_PI)
        theta = math.atan2(y, x) - 0.000003 * math.cos(x * CoordinateConverter.X_PI)
        
        gcj_lon = z * math.cos(theta)
        gcj_lat = z * math.sin(theta)
        
        return gcj_lat, gcj_lon
    
    @staticmethod
    def wgs84_to_bd09(lat, lon):
        """
        WGS84直接转BD09
        
        Args:
            lat: WGS84纬度
            lon: WGS84经度
            
        Returns:
            (bd_lat, bd_lon): BD09坐标
        """
        gcj_lat, gcj_lon = CoordinateConverter.wgs84_to_gcj02(lat, lon)
        return CoordinateConverter.gcj02_to_bd09(gcj_lat, gcj_lon)
    
    @staticmethod
    def bd09_to_wgs84(lat, lon):
        """
        BD09直接转WGS84
        
        Args:
            lat: BD09纬度
            lon: BD09经度
            
        Returns:
            (wgs_lat, wgs_lon): WGS84坐标
        """
        gcj_lat, gcj_lon = CoordinateConverter.bd09_to_gcj02(lat, lon)
        return CoordinateConverter.gcj02_to_wgs84(gcj_lat, gcj_lon)
    
    @staticmethod
    def convert_batch(coordinates, from_type='wgs84', to_type='gcj02'):
        """
        批量坐标转换
        
        Args:
            coordinates: 坐标列表 [(lat1, lon1), (lat2, lon2), ...]
            from_type: 源坐标系 ('wgs84', 'gcj02', 'bd09')
            to_type: 目标坐标系 ('wgs84', 'gcj02', 'bd09')
            
        Returns:
            转换后的坐标列表
        """
        if from_type == to_type:
            return coordinates
        
        convert_func_map = {
            ('wgs84', 'gcj02'): CoordinateConverter.wgs84_to_gcj02,
            ('wgs84', 'bd09'): CoordinateConverter.wgs84_to_bd09,
            ('gcj02', 'wgs84'): CoordinateConverter.gcj02_to_wgs84,
            ('gcj02', 'bd09'): CoordinateConverter.gcj02_to_bd09,
            ('bd09', 'wgs84'): CoordinateConverter.bd09_to_wgs84,
            ('bd09', 'gcj02'): CoordinateConverter.bd09_to_gcj02,
        }
        
        convert_func = convert_func_map.get((from_type.lower(), to_type.lower()))
        
        if not convert_func:
            raise ValueError(f"不支持从 {from_type} 到 {to_type} 的转换")
        
        return [convert_func(lat, lon) for lat, lon in coordinates]

