"""
数据库管理类
"""
from .models import db, Accident, Cluster, Weather
from sqlalchemy import func

class DatabaseManager:
    """数据库管理器"""
    
    @staticmethod
    def init_db(app):
        """初始化数据库"""
        db.init_app(app)
        with app.app_context():
            db.create_all()
    
    @staticmethod
    def add_accident(data):
        """添加事故记录"""
        accident = Accident(**data)
        db.session.add(accident)
        db.session.commit()
        return accident
    
    @staticmethod
    def add_accidents_batch(data_list):
        """批量添加事故记录"""
        accidents = [Accident(**data) for data in data_list]
        db.session.bulk_save_objects(accidents)
        db.session.commit()
        return len(accidents)
    
    @staticmethod
    def get_all_accidents():
        """获取所有事故记录"""
        return Accident.query.all()
    
    @staticmethod
    def get_accidents_by_time_range(start_time, end_time):
        """按时间范围查询事故"""
        return Accident.query.filter(
            Accident.accident_time >= start_time,
            Accident.accident_time <= end_time
        ).all()
    
    @staticmethod
    def add_cluster(data):
        """添加聚类结果"""
        cluster = Cluster(**data)
        db.session.add(cluster)
        db.session.commit()
        return cluster
    
    @staticmethod
    def update_cluster(cluster_id, data):
        """更新聚类信息"""
        cluster = Cluster.query.get(cluster_id)
        if cluster:
            for key, value in data.items():
                setattr(cluster, key, value)
            db.session.commit()
        return cluster
    
    @staticmethod
    def get_all_clusters():
        """获取所有聚类"""
        return Cluster.query.order_by(Cluster.accident_count.desc()).all()
    
    @staticmethod
    def get_cluster_by_id(cluster_id):
        """根据ID获取聚类"""
        return Cluster.query.get(cluster_id)
    
    @staticmethod
    def clear_clusters():
        """清空聚类数据"""
        # 先清除事故记录中的聚类关联
        Accident.query.update({'cluster_id': None})
        db.session.commit()
        # 再删除聚类数据
        Cluster.query.delete()
        db.session.commit()
    
    @staticmethod
    def get_accident_statistics():
        """获取事故统计信息"""
        total_count = Accident.query.count()
        
        # 按类型统计
        type_stats = db.session.query(
            Accident.accident_type,
            func.count(Accident.id).label('count')
        ).group_by(Accident.accident_type).all()
        
        # 按严重程度统计
        severity_stats = db.session.query(
            Accident.severity,
            func.count(Accident.id).label('count')
        ).group_by(Accident.severity).all()
        
        # 按时段统计（小时）
        hour_stats = db.session.query(
            func.hour(Accident.accident_time).label('hour'),
            func.count(Accident.id).label('count')
        ).group_by(func.hour(Accident.accident_time)).all()
        
        return {
            'total_count': total_count,
            'type_stats': [{'type': t[0], 'count': t[1]} for t in type_stats],
            'severity_stats': [{'severity': s[0], 'count': s[1]} for s in severity_stats],
            'hour_stats': [{'hour': h[0], 'count': h[1]} for h in hour_stats]
        }
    
    @staticmethod
    def add_weather(data):
        """添加天气记录"""
        weather = Weather(**data)
        db.session.add(weather)
        db.session.commit()
        return weather
    
    @staticmethod
    def get_weather_by_time(record_time):
        """根据时间获取天气"""
        return Weather.query.filter_by(record_time=record_time).first()

