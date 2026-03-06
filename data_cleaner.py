"""
数据清洗模块
"""
import pandas as pd
import numpy as np
from datetime import datetime

class DataCleaner:
    """数据清洗类"""
    
    @staticmethod
    def clean_accident_data(df):
        """
        清洗事故数据
        
        Args:
            df: 原始数据DataFrame
            
        Returns:
            清洗后的DataFrame
        """
        # 复制数据避免修改原始数据
        df = df.copy()
        
        # 1. 删除重复记录
        df = df.drop_duplicates()
        
        # 2. 处理缺失值
        df = DataCleaner._handle_missing_values(df)
        
        # 3. 标准化时间格式
        df = DataCleaner._standardize_datetime(df)
        
        # 4. 验证经纬度
        df = DataCleaner._validate_coordinates(df)
        
        # 5. 标准化分类字段
        df = DataCleaner._standardize_categories(df)
        
        # 6. 删除异常值
        df = DataCleaner._remove_outliers(df)
        
        return df
    
    @staticmethod
    def _handle_missing_values(df):
        """处理缺失值"""
        # 必填字段：时间、经纬度
        required_columns = ['accident_time', 'latitude', 'longitude']
        
        for col in required_columns:
            if col in df.columns:
                df = df.dropna(subset=[col])
        
        # 可选字段填充默认值
        if 'accident_type' in df.columns:
            df['accident_type'] = df['accident_type'].fillna('未知')
        
        if 'severity' in df.columns:
            df['severity'] = df['severity'].fillna('一般')
        
        if 'casualties' in df.columns:
            df['casualties'] = df['casualties'].fillna(0)
        
        if 'weather_condition' in df.columns:
            df['weather_condition'] = df['weather_condition'].fillna('晴天')
        
        if 'road_condition' in df.columns:
            df['road_condition'] = df['road_condition'].fillna('良好')
        
        if 'location_desc' in df.columns:
            df['location_desc'] = df['location_desc'].fillna('')
        
        return df
    
    @staticmethod
    def _standardize_datetime(df):
        """标准化时间格式"""
        if 'accident_time' in df.columns:
            # 尝试多种时间格式
            df['accident_time'] = pd.to_datetime(df['accident_time'], errors='coerce')
            # 删除无法转换的时间
            df = df.dropna(subset=['accident_time'])
        
        return df
    
    @staticmethod
    def _validate_coordinates(df):
        """验证经纬度有效性"""
        if 'latitude' in df.columns and 'longitude' in df.columns:
            # 中国境内经纬度范围
            # 纬度：3.86°N - 53.55°N
            # 经度：73.66°E - 135.05°E
            df = df[
                (df['latitude'] >= 3.86) & (df['latitude'] <= 53.55) &
                (df['longitude'] >= 73.66) & (df['longitude'] <= 135.05)
            ]
        
        return df
    
    @staticmethod
    def _standardize_categories(df):
        """标准化分类字段"""
        # 事故类型标准化
        if 'accident_type' in df.columns:
            type_mapping = {
                '追尾': '追尾事故',
                '侧翻': '侧翻事故',
                '碰撞': '碰撞事故',
                '刮擦': '刮擦事故',
                '撞人': '人车事故',
                '其他': '其他事故'
            }
            df['accident_type'] = df['accident_type'].replace(type_mapping)
        
        # 严重程度标准化
        if 'severity' in df.columns:
            severity_mapping = {
                '轻微': '轻微',
                '一般': '一般',
                '严重': '严重',
                '特大': '特别重大'
            }
            df['severity'] = df['severity'].replace(severity_mapping)
        
        return df
    
    @staticmethod
    def _remove_outliers(df):
        """删除异常值"""
        # 删除伤亡人数异常的记录（>100）
        if 'casualties' in df.columns:
            df = df[df['casualties'] <= 100]
        
        return df
    
    @staticmethod
    def prepare_for_clustering(df):
        """
        为聚类准备数据
        
        Args:
            df: 清洗后的数据
            
        Returns:
            聚类用的特征矩阵和原始数据
        """
        # 提取经纬度作为聚类特征
        X = df[['latitude', 'longitude']].values
        
        return X, df
    
    @staticmethod
    def export_to_dict_list(df):
        """
        将DataFrame转换为字典列表
        
        Args:
            df: DataFrame数据
            
        Returns:
            字典列表
        """
        return df.to_dict('records')

