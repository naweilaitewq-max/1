"""
模型训练路由
"""
from flask import Blueprint, request, jsonify
from database import DatabaseManager
from ml_clustering import KMeansCluster, ClusterAnalyzer
from data_preprocessing import DataCleaner
import pandas as pd

train_bp = Blueprint('train', __name__)

@train_bp.route('/train', methods=['POST'])
def train_model():
    """
    训练聚类模型
    
    Request Body:
        {
            "n_clusters": 5,  // 可选，聚类数量
            "auto_k": true    // 可选，自动确定K值
        }
    
    Response:
        {
            "success": true,
            "message": "训练完成",
            "data": {
                "n_clusters": 5,
                "total_accidents": 100,
                "clusters": [...]
            }
        }
    """
    try:
        data = request.get_json() or {}
        auto_k = data.get('auto_k', False)
        n_clusters = data.get('n_clusters', 5)
        
        # 获取所有事故数据
        accidents = DatabaseManager.get_all_accidents()
        
        if len(accidents) < 3:
            return jsonify({
                'success': False,
                'message': '事故数据不足，至少需要3条记录'
            }), 400
        
        # 转换为DataFrame
        accidents_data = [acc.to_dict() for acc in accidents]
        df = pd.DataFrame(accidents_data)
        
        # 准备聚类数据
        X, df_clean = DataCleaner.prepare_for_clustering(df)
        
        # 确定K值
        if auto_k:
            optimal_k, k_scores = KMeansCluster.find_optimal_k(X, k_range=(2, min(10, len(X)//2)))
            n_clusters = optimal_k
        
        # 训练模型
        clusterer = KMeansCluster(n_clusters=n_clusters)
        clusterer.fit(X)
        
        # 获取聚类标签
        labels = clusterer.labels_
        df_clean['cluster_id'] = labels
        
        # 清空旧的聚类数据
        DatabaseManager.clear_clusters()
        
        # 保存聚类结果
        cluster_results = []
        for i in range(n_clusters):
            cluster_mask = labels == i
            cluster_points = X[cluster_mask]
            
            if len(cluster_points) == 0:
                continue
            
            # 计算聚类中心
            center_lat = clusterer.cluster_centers_[i][0]
            center_lon = clusterer.cluster_centers_[i][1]
            
            # 创建聚类记录
            cluster = DatabaseManager.add_cluster({
                'center_latitude': float(center_lat),
                'center_longitude': float(center_lon),
                'accident_count': int(cluster_mask.sum())
            })
            
            # 更新事故的聚类关联
            cluster_accident_ids = df_clean[cluster_mask].index.tolist()
            for acc_id in cluster_accident_ids:
                accident = accidents[acc_id]
                accident.cluster_id = cluster.id
            
            # 获取该聚类的事故数据，并设置正确的cluster_id用于分析
            cluster_df = df_clean[cluster_mask].copy()
            cluster_df['cluster_id'] = cluster.id  # 设置为数据库ID而不是聚类标签
            
            # 分析聚类特征
            analysis = ClusterAnalyzer.analyze_cluster(
                cluster.to_dict(),
                cluster_df
            )
            
            # 更新聚类信息
            if analysis:
                DatabaseManager.update_cluster(cluster.id, {
                    'radius': analysis.get('radius', 0),
                    'severity_score': analysis.get('severity_score', 0),
                    'main_accident_type': analysis.get('accident_types', {}).get('main_type', '未知'),
                    'main_time_period': analysis.get('time_distribution', {}).get('main_period', '未知'),
                    'suggestions': analysis.get('suggestions', '')
                })
            
            # 获取更新后的聚类信息
            updated_cluster = DatabaseManager.get_cluster_by_id(cluster.id)
            cluster_results.append(updated_cluster.to_dict() if updated_cluster else cluster.to_dict())
        
        # 提交数据库更新
        from database import db
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '训练完成',
            'data': {
                'n_clusters': n_clusters,
                'total_accidents': len(accidents),
                'clusters': cluster_results
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'训练失败: {str(e)}'
        }), 500

@train_bp.route('/optimal-k', methods=['GET'])
def find_optimal_k():
    """
    查找最优K值
    
    Response:
        {
            "success": true,
            "data": {
                "optimal_k": 5,
                "k_scores": [[2, 100], [3, 80], ...]
            }
        }
    """
    try:
        # 获取所有事故数据
        accidents = DatabaseManager.get_all_accidents()
        
        if len(accidents) < 3:
            return jsonify({
                'success': False,
                'message': '事故数据不足'
            }), 400
        
        # 转换为DataFrame
        accidents_data = [acc.to_dict() for acc in accidents]
        df = pd.DataFrame(accidents_data)
        
        # 准备聚类数据
        X, _ = DataCleaner.prepare_for_clustering(df)
        
        # 查找最优K
        optimal_k, k_scores = KMeansCluster.find_optimal_k(X, k_range=(2, min(10, len(X)//2)))
        
        return jsonify({
            'success': True,
            'data': {
                'optimal_k': optimal_k,
                'k_scores': k_scores
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'计算失败: {str(e)}'
        }), 500

