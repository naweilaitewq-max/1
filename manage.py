"""
数据管理路由
"""
from flask import Blueprint, request, jsonify
from database import DatabaseManager, Accident, db
from datetime import datetime

manage_bp = Blueprint('manage', __name__)

@manage_bp.route('/accidents', methods=['GET'])
def get_accidents():
    """
    获取所有事故数据（支持分页）
    
    Query Parameters:
        page: 页码（默认1）
        per_page: 每页数量（默认20）
        
    Response:
        {
            "success": true,
            "data": {
                "total": 100,
                "page": 1,
                "per_page": 20,
                "accidents": [...]
            }
        }
    """
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # 查询数据（分页）
        pagination = Accident.query.order_by(Accident.accident_time.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        accidents = [acc.to_dict() for acc in pagination.items]
        
        return jsonify({
            'success': True,
            'data': {
                'total': pagination.total,
                'page': page,
                'per_page': per_page,
                'total_pages': pagination.pages,
                'accidents': accidents
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }), 500

@manage_bp.route('/accidents/<int:accident_id>', methods=['GET'])
def get_accident(accident_id):
    """
    获取单个事故详情
    
    Response:
        {
            "success": true,
            "data": {...}
        }
    """
    try:
        accident = Accident.query.get(accident_id)
        
        if not accident:
            return jsonify({
                'success': False,
                'message': '事故记录不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'data': accident.to_dict()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }), 500

@manage_bp.route('/accidents/<int:accident_id>', methods=['PUT'])
def update_accident(accident_id):
    """
    更新事故记录
    
    Request Body:
        {
            "accident_time": "2024-01-01 08:30:00",
            "latitude": 39.9042,
            "longitude": 116.4074,
            "accident_type": "追尾事故",
            "severity": "一般",
            "casualties": 0,
            "weather_condition": "晴天",
            "road_condition": "良好",
            "location_desc": "某某路口"
        }
    
    Response:
        {
            "success": true,
            "message": "更新成功",
            "data": {...}
        }
    """
    try:
        accident = Accident.query.get(accident_id)
        
        if not accident:
            return jsonify({
                'success': False,
                'message': '事故记录不存在'
            }), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'accident_time' in data:
            accident.accident_time = datetime.strptime(data['accident_time'], '%Y-%m-%d %H:%M:%S')
        if 'latitude' in data:
            accident.latitude = float(data['latitude'])
        if 'longitude' in data:
            accident.longitude = float(data['longitude'])
        if 'accident_type' in data:
            accident.accident_type = data['accident_type']
        if 'severity' in data:
            accident.severity = data['severity']
        if 'casualties' in data:
            accident.casualties = int(data['casualties'])
        if 'weather_condition' in data:
            accident.weather_condition = data['weather_condition']
        if 'road_condition' in data:
            accident.road_condition = data['road_condition']
        if 'location_desc' in data:
            accident.location_desc = data['location_desc']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '更新成功',
            'data': accident.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'更新失败: {str(e)}'
        }), 500

@manage_bp.route('/accidents/<int:accident_id>', methods=['DELETE'])
def delete_accident(accident_id):
    """
    删除事故记录
    
    Response:
        {
            "success": true,
            "message": "删除成功"
        }
    """
    try:
        accident = Accident.query.get(accident_id)
        
        if not accident:
            return jsonify({
                'success': False,
                'message': '事故记录不存在'
            }), 404
        
        db.session.delete(accident)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '删除成功'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'删除失败: {str(e)}'
        }), 500

@manage_bp.route('/accidents/batch-delete', methods=['POST'])
def batch_delete_accidents():
    """
    批量删除事故记录
    
    Request Body:
        {
            "ids": [1, 2, 3, 4, 5]
        }
    
    Response:
        {
            "success": true,
            "message": "删除成功",
            "count": 5
        }
    """
    try:
        data = request.get_json()
        ids = data.get('ids', [])
        
        if not ids:
            return jsonify({
                'success': False,
                'message': '请选择要删除的记录'
            }), 400
        
        # 批量删除
        count = Accident.query.filter(Accident.id.in_(ids)).delete(synchronize_session=False)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'成功删除 {count} 条记录',
            'count': count
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'删除失败: {str(e)}'
        }), 500

@manage_bp.route('/accidents/clear', methods=['POST'])
def clear_all_accidents():
    """
    清空所有事故数据
    
    Response:
        {
            "success": true,
            "message": "清空成功",
            "count": 100
        }
    """
    try:
        # 先清空聚类关联
        DatabaseManager.clear_clusters()
        
        # 删除所有事故记录
        count = Accident.query.delete()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'成功清空 {count} 条记录',
            'count': count
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'清空失败: {str(e)}'
        }), 500

@manage_bp.route('/clusters/clear', methods=['POST'])
def clear_clusters():
    """
    清空聚类数据
    
    Response:
        {
            "success": true,
            "message": "清空成功"
        }
    """
    try:
        DatabaseManager.clear_clusters()
        
        return jsonify({
            'success': True,
            'message': '聚类数据已清空'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'清空失败: {str(e)}'
        }), 500

