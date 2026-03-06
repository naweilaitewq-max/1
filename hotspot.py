"""
热点查询路由
"""
from flask import Blueprint, jsonify
from database import DatabaseManager

hotspot_bp = Blueprint('hotspot', __name__)

@hotspot_bp.route('/hotspots', methods=['GET'])
def get_all_hotspots():
    """
    获取所有热点
    
    Response:
        {
            "success": true,
            "data": {
                "total": 5,
                "hotspots": [...]
            }
        }
    """
    try:
        clusters = DatabaseManager.get_all_clusters()
        
        hotspots = []
        for cluster in clusters:
            hotspot = cluster.to_dict()
            # 获取该聚类的事故列表
            accidents = cluster.accidents.all()
            hotspot['accidents'] = [acc.to_dict() for acc in accidents]
            hotspots.append(hotspot)
        
        return jsonify({
            'success': True,
            'data': {
                'total': len(hotspots),
                'hotspots': hotspots
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }), 500

@hotspot_bp.route('/hotspots/<int:hotspot_id>', methods=['GET'])
def get_hotspot_detail(hotspot_id):
    """
    获取单个热点详情
    
    Response:
        {
            "success": true,
            "data": {
                "id": 1,
                "center_latitude": 39.9042,
                "center_longitude": 116.4074,
                "accident_count": 25,
                ...
            }
        }
    """
    try:
        cluster = DatabaseManager.get_cluster_by_id(hotspot_id)
        
        if not cluster:
            return jsonify({
                'success': False,
                'message': '热点不存在'
            }), 404
        
        hotspot = cluster.to_dict()
        
        # 获取事故列表
        accidents = cluster.accidents.all()
        hotspot['accidents'] = [acc.to_dict() for acc in accidents]
        
        # 统计信息
        if accidents:
            import pandas as pd
            df = pd.DataFrame([acc.to_dict() for acc in accidents])
            
            # 事故类型分布
            if 'accident_type' in df.columns:
                hotspot['type_distribution'] = df['accident_type'].value_counts().to_dict()
            
            # 时段分布
            if 'accident_time' in df.columns:
                df['hour'] = pd.to_datetime(df['accident_time']).dt.hour
                hotspot['hour_distribution'] = df['hour'].value_counts().to_dict()
        
        return jsonify({
            'success': True,
            'data': hotspot
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }), 500

@hotspot_bp.route('/hotspots/top/<int:limit>', methods=['GET'])
def get_top_hotspots(limit):
    """
    获取事故数量最多的热点
    
    Response:
        {
            "success": true,
            "data": [...]
        }
    """
    try:
        clusters = DatabaseManager.get_all_clusters()
        
        # 按事故数量排序
        sorted_clusters = sorted(
            clusters,
            key=lambda x: x.accident_count,
            reverse=True
        )[:limit]
        
        hotspots = [cluster.to_dict() for cluster in sorted_clusters]
        
        return jsonify({
            'success': True,
            'data': hotspots
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }), 500

