"""
数据库模型定义
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Accident(db.Model):
    """事故记录表"""
    __tablename__ = 'accidents'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    accident_time = db.Column(db.DateTime, nullable=False, index=True, comment='事故时间')
    latitude = db.Column(db.Float, nullable=False, comment='纬度')
    longitude = db.Column(db.Float, nullable=False, comment='经度')
    accident_type = db.Column(db.String(50), comment='事故类型')
    severity = db.Column(db.String(20), comment='严重程度')
    casualties = db.Column(db.Integer, default=0, comment='伤亡人数')
    weather_condition = db.Column(db.String(50), comment='天气状况')
    road_condition = db.Column(db.String(50), comment='路况')
    location_desc = db.Column(db.String(200), comment='地点描述')
    cluster_id = db.Column(db.Integer, db.ForeignKey('clusters.id'), comment='所属聚类ID')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'accident_time': self.accident_time.strftime('%Y-%m-%d %H:%M:%S') if self.accident_time else None,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'accident_type': self.accident_type,
            'severity': self.severity,
            'casualties': self.casualties,
            'weather_condition': self.weather_condition,
            'road_condition': self.road_condition,
            'location_desc': self.location_desc,
            'cluster_id': self.cluster_id
        }


class Cluster(db.Model):
    """聚类结果表"""
    __tablename__ = 'clusters'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    center_latitude = db.Column(db.Float, nullable=False, comment='中心纬度')
    center_longitude = db.Column(db.Float, nullable=False, comment='中心经度')
    accident_count = db.Column(db.Integer, default=0, comment='事故数量')
    radius = db.Column(db.Float, comment='热点半径(km)')
    severity_score = db.Column(db.Float, comment='严重程度评分')
    main_accident_type = db.Column(db.String(50), comment='主要事故类型')
    main_time_period = db.Column(db.String(50), comment='主要时段')
    suggestions = db.Column(db.Text, comment='治理建议')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    accidents = db.relationship('Accident', backref='cluster', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'center_latitude': self.center_latitude,
            'center_longitude': self.center_longitude,
            'accident_count': self.accident_count,
            'radius': self.radius,
            'severity_score': self.severity_score,
            'main_accident_type': self.main_accident_type,
            'main_time_period': self.main_time_period,
            'suggestions': self.suggestions,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }


class Weather(db.Model):
    """天气信息表"""
    __tablename__ = 'weather'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    record_time = db.Column(db.DateTime, nullable=False, index=True, comment='记录时间')
    temperature = db.Column(db.Float, comment='温度(℃)')
    humidity = db.Column(db.Float, comment='湿度(%)')
    rainfall = db.Column(db.Float, comment='降雨量(mm)')
    wind_speed = db.Column(db.Float, comment='风速(m/s)')
    visibility = db.Column(db.Float, comment='能见度(km)')
    weather_type = db.Column(db.String(50), comment='天气类型')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'record_time': self.record_time.strftime('%Y-%m-%d %H:%M:%S') if self.record_time else None,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'rainfall': self.rainfall,
            'wind_speed': self.wind_speed,
            'visibility': self.visibility,
            'weather_type': self.weather_type
        }

