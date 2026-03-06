"""
K-Means聚类算法模块
"""
import numpy as np
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.preprocessing import StandardScaler
import joblib
import os

class KMeansCluster:
    """K-Means聚类类"""
    
    def __init__(self, n_clusters=5, random_state=42):
        """
        初始化聚类器
        
        Args:
            n_clusters: 聚类数量
            random_state: 随机种子
        """
        self.n_clusters = n_clusters
        self.random_state = random_state
        self.model = None
        self.scaler = StandardScaler()
        self.labels_ = None
        self.cluster_centers_ = None
    
    def fit(self, X):
        """
        训练聚类模型
        
        Args:
            X: 特征矩阵 (n_samples, 2) - [latitude, longitude]
            
        Returns:
            self
        """
        if len(X) < self.n_clusters:
            raise ValueError(f"样本数量({len(X)})少于聚类数量({self.n_clusters})")
        
        # 标准化数据
        X_scaled = self.scaler.fit_transform(X)
        
        # 训练K-Means模型
        self.model = KMeans(
            n_clusters=self.n_clusters,
            random_state=self.random_state,
            n_init=10,
            max_iter=300
        )
        
        self.labels_ = self.model.fit_predict(X_scaled)
        
        # 反标准化聚类中心
        self.cluster_centers_ = self.scaler.inverse_transform(self.model.cluster_centers_)
        
        return self
    
    def partial_fit(self, X):
        """
        增量训练（用于大数据集或在线更新）
        
        Args:
            X: 新增特征矩阵
            
        Returns:
            self
        """
        if self.model is None:
            # 首次训练
            X_scaled = self.scaler.fit_transform(X)
            self.model = MiniBatchKMeans(
                n_clusters=self.n_clusters,
                random_state=self.random_state,
                batch_size=1000
            )
            self.model.partial_fit(X_scaled)
        else:
            # 增量更新
            X_scaled = self.scaler.transform(X)
            self.model.partial_fit(X_scaled)
        
        # 更新聚类中心
        self.cluster_centers_ = self.scaler.inverse_transform(self.model.cluster_centers_)
        
        return self
    
    def predict(self, X):
        """
        预测新数据的聚类标签
        
        Args:
            X: 特征矩阵
            
        Returns:
            聚类标签数组
        """
        if self.model is None:
            raise ValueError("模型未训练，请先调用fit或partial_fit方法")
        
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def get_cluster_info(self):
        """
        获取聚类信息
        
        Returns:
            包含聚类中心和标签的字典
        """
        if self.cluster_centers_ is None:
            return None
        
        return {
            'n_clusters': self.n_clusters,
            'cluster_centers': self.cluster_centers_.tolist(),
            'labels': self.labels_.tolist() if self.labels_ is not None else None
        }
    
    def calculate_inertia(self):
        """
        计算模型惯性（用于评估聚类质量）
        
        Returns:
            惯性值
        """
        if self.model is None:
            return None
        return self.model.inertia_
    
    def save_model(self, file_path):
        """
        保存模型到文件
        
        Args:
            file_path: 保存路径
        """
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'n_clusters': self.n_clusters,
            'cluster_centers': self.cluster_centers_
        }
        joblib.dump(model_data, file_path)
    
    def load_model(self, file_path):
        """
        从文件加载模型
        
        Args:
            file_path: 模型文件路径
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"模型文件不存在: {file_path}")
        
        model_data = joblib.load(file_path)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.n_clusters = model_data['n_clusters']
        self.cluster_centers_ = model_data['cluster_centers']
    
    @staticmethod
    def find_optimal_k(X, k_range=(2, 10)):
        """
        使用肘部法找到最优K值
        
        Args:
            X: 特征矩阵
            k_range: K值范围 (min_k, max_k)
            
        Returns:
            (最优K值, 惯性值列表)
        """
        inertias = []
        k_values = range(k_range[0], k_range[1] + 1)
        
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        for k in k_values:
            if len(X) < k:
                continue
            
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(X_scaled)
            inertias.append(kmeans.inertia_)
        
        # 使用肘部法则找到最优K（简单实现：找拐点）
        if len(inertias) >= 2:
            # 计算惯性变化率
            changes = [inertias[i-1] - inertias[i] for i in range(1, len(inertias))]
            # 找到变化率最大下降的点
            optimal_idx = changes.index(max(changes)) + 1 if changes else 0
            optimal_k = list(k_values)[optimal_idx]
        else:
            optimal_k = k_range[0]
        
        return optimal_k, list(zip(k_values, inertias))

