"""
聚类分析模块
"""
import numpy as np
import pandas as pd
from collections import Counter
from datetime import datetime

class ClusterAnalyzer:
    """聚类分析器"""
    
    @staticmethod
    def analyze_cluster(cluster_data, accidents_df):
        """
        分析单个聚类的特征
        
        Args:
            cluster_data: 聚类数据（包含中心点和标签）
            accidents_df: 事故数据DataFrame
            
        Returns:
            聚类分析结果
        """
        cluster_id = cluster_data['id']
        
        # 筛选属于该聚类的事故
        cluster_accidents = accidents_df[accidents_df['cluster_id'] == cluster_id]
        
        if len(cluster_accidents) == 0:
            return None
        
        analysis = {
            'cluster_id': cluster_id,
            'accident_count': len(cluster_accidents),
            'center': {
                'latitude': cluster_data['center_latitude'],
                'longitude': cluster_data['center_longitude']
            }
        }
        
        # 分析事故类型分布
        analysis['accident_types'] = ClusterAnalyzer._analyze_accident_types(cluster_accidents)
        
        # 分析时段分布
        analysis['time_distribution'] = ClusterAnalyzer._analyze_time_distribution(cluster_accidents)
        
        # 分析严重程度
        analysis['severity_distribution'] = ClusterAnalyzer._analyze_severity(cluster_accidents)
        
        # 分析天气影响
        analysis['weather_impact'] = ClusterAnalyzer._analyze_weather(cluster_accidents)
        
        # 计算半径
        analysis['radius'] = ClusterAnalyzer._calculate_radius(
            cluster_accidents,
            cluster_data['center_latitude'],
            cluster_data['center_longitude']
        )
        
        # 计算严重程度评分
        analysis['severity_score'] = ClusterAnalyzer._calculate_severity_score(cluster_accidents)
        
        # 生成治理建议
        analysis['suggestions'] = ClusterAnalyzer._generate_suggestions(analysis)
        
        return analysis
    
    @staticmethod
    def _analyze_accident_types(df):
        """分析事故类型分布"""
        if 'accident_type' not in df.columns:
            return {}
        
        type_counts = df['accident_type'].value_counts().to_dict()
        main_type = max(type_counts, key=type_counts.get) if type_counts else '未知'
        
        return {
            'distribution': type_counts,
            'main_type': main_type
        }
    
    @staticmethod
    def _analyze_time_distribution(df):
        """分析时段分布"""
        if 'accident_time' not in df.columns:
            return {}
        
        # 按小时统计
        df['hour'] = pd.to_datetime(df['accident_time']).dt.hour
        hour_counts = df['hour'].value_counts().to_dict()
        
        # 确定高峰时段
        if hour_counts:
            peak_hour = max(hour_counts, key=hour_counts.get)
            if 6 <= peak_hour < 9:
                time_period = '早高峰(6-9时)'
            elif 17 <= peak_hour < 20:
                time_period = '晚高峰(17-20时)'
            elif 9 <= peak_hour < 17:
                time_period = '白天(9-17时)'
            else:
                time_period = '夜间(20-6时)'
        else:
            time_period = '未知'
        
        return {
            'hour_distribution': hour_counts,
            'main_period': time_period
        }
    
    @staticmethod
    def _analyze_severity(df):
        """分析严重程度分布"""
        if 'severity' not in df.columns:
            return {}
        
        severity_counts = df['severity'].value_counts().to_dict()
        
        # 计算伤亡情况
        total_casualties = 0
        if 'casualties' in df.columns:
            total_casualties = df['casualties'].sum()
        
        return {
            'distribution': severity_counts,
            'total_casualties': int(total_casualties)
        }
    
    @staticmethod
    def _analyze_weather(df):
        """分析天气影响"""
        if 'weather_condition' not in df.columns:
            return {}
        
        weather_counts = df['weather_condition'].value_counts().to_dict()
        main_weather = max(weather_counts, key=weather_counts.get) if weather_counts else '晴天'
        
        return {
            'distribution': weather_counts,
            'main_weather': main_weather
        }
    
    @staticmethod
    def _calculate_radius(df, center_lat, center_lon):
        """
        计算聚类半径（km）
        
        使用Haversine公式计算距离
        """
        if len(df) == 0:
            return 0
        
        def haversine(lat1, lon1, lat2, lon2):
            """计算两点间距离（km）"""
            R = 6371  # 地球半径(km)
            
            lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            
            a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
            c = 2 * np.arcsin(np.sqrt(a))
            
            return R * c
        
        distances = df.apply(
            lambda row: haversine(center_lat, center_lon, row['latitude'], row['longitude']),
            axis=1
        )
        
        # 使用90分位数作为半径
        radius = np.percentile(distances, 90)
        
        return round(radius, 2)
    
    @staticmethod
    def _calculate_severity_score(df):
        """
        计算严重程度评分（0-100）
        
        综合考虑：事故数量、伤亡人数、严重程度分布
        """
        score = 0
        
        # 事故数量得分（最高40分）
        accident_count = len(df)
        count_score = min(accident_count / 10 * 40, 40)
        score += count_score
        
        # 伤亡人数得分（最高30分）
        if 'casualties' in df.columns:
            total_casualties = df['casualties'].sum()
            casualty_score = min(total_casualties / 50 * 30, 30)
            score += casualty_score
        
        # 严重程度得分（最高30分）
        if 'severity' in df.columns:
            severity_weights = {
                '轻微': 1,
                '一般': 2,
                '严重': 3,
                '特别重大': 4
            }
            severity_score = 0
            for severity, count in df['severity'].value_counts().items():
                weight = severity_weights.get(severity, 1)
                severity_score += weight * count
            
            severity_score = min(severity_score / len(df) / 4 * 30, 30)
            score += severity_score
        
        return round(score, 2)
    
    @staticmethod
    def _generate_suggestions(analysis):
        """生成治理建议"""
        suggestions = []
        
        # 根据事故数量
        if analysis['accident_count'] > 20:
            suggestions.append('该区域为高频事故热点，建议加强交通管制和巡逻力度')
        elif analysis['accident_count'] > 10:
            suggestions.append('该区域事故频率较高，建议增设警示标志')
        
        # 根据主要事故类型
        main_type = analysis.get('accident_types', {}).get('main_type', '')
        if '追尾' in main_type:
            suggestions.append('追尾事故高发，建议增加车距监控和警示系统')
        elif '侧翻' in main_type:
            suggestions.append('侧翻事故多发，建议检查路面状况和限速标准')
        elif '人车' in main_type:
            suggestions.append('人车事故频发，建议增设人行天桥或地下通道')
        
        # 根据时段
        time_period = analysis.get('time_distribution', {}).get('main_period', '')
        if '高峰' in time_period:
            suggestions.append(f'{time_period}期间事故多发，建议增派交警疏导交通')
        elif '夜间' in time_period:
            suggestions.append('夜间事故频发，建议加强照明设施')
        
        # 根据天气
        main_weather = analysis.get('weather_impact', {}).get('main_weather', '')
        if '雨' in main_weather or '雪' in main_weather:
            suggestions.append('恶劣天气事故多发，建议改善排水系统和路面防滑')
        
        # 根据严重程度
        if analysis.get('severity_score', 0) > 70:
            suggestions.append('严重程度评分较高，建议实施综合治理措施')
        
        return ' | '.join(suggestions) if suggestions else '建议定期监测和评估'

