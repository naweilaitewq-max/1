"""
统计分析路由
"""
from flask import Blueprint, jsonify
from database import DatabaseManager

statistics_bp = Blueprint('statistics', __name__)

@statistics_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """
    获取统计信息
    
    Response:
        {
            "success": true,
            "data": {
                "total_accidents": 100,
                "total_hotspots": 5,
                "type_stats": [...],
                "severity_stats": [...],
                "hour_stats": [...]
            }
        }
    """
    try:
        # 获取事故统计
        stats = DatabaseManager.get_accident_statistics()
        
        # 获取热点数量
        clusters = DatabaseManager.get_all_clusters()
        stats['total_hotspots'] = len(clusters)
        
        # 热点严重程度分布
        if clusters:
            severity_scores = [c.severity_score for c in clusters if c.severity_score]
            if severity_scores:
                stats['avg_severity_score'] = sum(severity_scores) / len(severity_scores)
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }), 500

