"""
文件解析模块
"""
import pandas as pd
import os

class FileParser:
    """文件解析类"""
    
    SUPPORTED_FORMATS = ['csv', 'xlsx', 'xls']
    
    @staticmethod
    def parse_file(file_path):
        """
        解析上传的文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            DataFrame
        """
        file_ext = os.path.splitext(file_path)[1].lower().replace('.', '')
        
        if file_ext not in FileParser.SUPPORTED_FORMATS:
            raise ValueError(f"不支持的文件格式: {file_ext}")
        
        if file_ext == 'csv':
            return FileParser._parse_csv(file_path)
        elif file_ext in ['xlsx', 'xls']:
            return FileParser._parse_excel(file_path)
    
    @staticmethod
    def _parse_csv(file_path):
        """解析CSV文件"""
        try:
            # 尝试UTF-8编码
            df = pd.read_csv(file_path, encoding='utf-8')
        except UnicodeDecodeError:
            # 尝试GBK编码
            df = pd.read_csv(file_path, encoding='gbk')
        
        return FileParser._standardize_columns(df)
    
    @staticmethod
    def _parse_excel(file_path):
        """解析Excel文件"""
        df = pd.read_excel(file_path)
        return FileParser._standardize_columns(df)
    
    @staticmethod
    def _standardize_columns(df):
        """
        标准化列名
        
        支持的列名映射：
        - 时间/事故时间/发生时间 -> accident_time
        - 纬度/lat -> latitude
        - 经度/lng/lon -> longitude
        - 类型/事故类型 -> accident_type
        - 严重程度/等级 -> severity
        - 伤亡人数/人数 -> casualties
        - 天气/天气状况 -> weather_condition
        - 路况/道路状况 -> road_condition
        - 地点/位置/地址 -> location_desc
        """
        column_mapping = {
            '时间': 'accident_time',
            '事故时间': 'accident_time',
            '发生时间': 'accident_time',
            '纬度': 'latitude',
            'lat': 'latitude',
            'Latitude': 'latitude',
            '经度': 'longitude',
            'lng': 'longitude',
            'lon': 'longitude',
            'Longitude': 'longitude',
            '类型': 'accident_type',
            '事故类型': 'accident_type',
            '严重程度': 'severity',
            '等级': 'severity',
            '伤亡人数': 'casualties',
            '人数': 'casualties',
            '天气': 'weather_condition',
            '天气状况': 'weather_condition',
            '路况': 'road_condition',
            '道路状况': 'road_condition',
            '地点': 'location_desc',
            '位置': 'location_desc',
            '地址': 'location_desc'
        }
        
        # 应用列名映射
        df = df.rename(columns=column_mapping)
        
        # 转换为小写
        df.columns = df.columns.str.lower()
        
        return df
    
    @staticmethod
    def validate_required_columns(df):
        """
        验证必需的列是否存在
        
        Args:
            df: DataFrame
            
        Returns:
            (bool, list): (是否有效, 缺失的列列表)
        """
        required_columns = ['accident_time', 'latitude', 'longitude']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        return len(missing_columns) == 0, missing_columns

