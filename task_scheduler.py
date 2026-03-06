"""
任务调度器
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
from .auto_import import AutoImporter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, app=None):
        """
        初始化调度器
        
        Args:
            app: Flask应用实例
        """
        self.scheduler = BackgroundScheduler()
        self.app = app
    
    def init_app(self, app):
        """初始化应用"""
        self.app = app
    
    def start(self):
        """启动调度器"""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("任务调度器已启动")
    
    def shutdown(self):
        """关闭调度器"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("任务调度器已关闭")
    
    def add_daily_clustering_task(self, hour=2, minute=0):
        """
        添加每日聚类任务
        
        Args:
            hour: 执行小时（默认凌晨2点）
            minute: 执行分钟
        """
        from database import DatabaseManager
        from ml_clustering import KMeansCluster, ClusterAnalyzer
        from data_preprocessing import DataCleaner
        import pandas as pd
        
        def daily_clustering_job():
            """每日聚类任务"""
            try:
                logger.info("开始执行每日聚类任务...")
                
                with self.app.app_context():
                    # 获取所有事故数据
                    accidents = DatabaseManager.get_all_accidents()
                    
                    if len(accidents) < 3:
                        logger.warning("事故数据不足，跳过聚类")
                        return
                    
                    # 转换为DataFrame
                    accidents_data = [acc.to_dict() for acc in accidents]
                    df = pd.DataFrame(accidents_data)
                    
                    # 准备聚类数据
                    X, df_clean = DataCleaner.prepare_for_clustering(df)
                    
                    # 自动确定K值
                    optimal_k, _ = KMeansCluster.find_optimal_k(X, k_range=(2, min(10, len(X)//2)))
                    
                    # 训练模型
                    clusterer = KMeansCluster(n_clusters=optimal_k)
                    clusterer.fit(X)
                    
                    # 获取聚类标签
                    labels = clusterer.labels_
                    df_clean['cluster_id'] = labels
                    
                    # 清空旧的聚类数据
                    DatabaseManager.clear_clusters()
                    
                    # 保存聚类结果
                    for i in range(optimal_k):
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
                        
                        # 分析聚类特征
                        analysis = ClusterAnalyzer.analyze_cluster(
                            cluster.to_dict(),
                            df_clean[cluster_mask]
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
                    
                    logger.info(f"每日聚类任务完成，识别出 {optimal_k} 个热点区域")
                    
            except Exception as e:
                logger.error(f"每日聚类任务失败: {str(e)}")
        
        self.scheduler.add_job(
            daily_clustering_job,
            CronTrigger(hour=hour, minute=minute),
            id='daily_clustering',
            name='每日聚类任务',
            replace_existing=True
        )
        
        logger.info(f"已添加每日聚类任务，执行时间: {hour:02d}:{minute:02d}")
    
    def add_weekly_report_task(self, day_of_week=0, hour=8, minute=0):
        """
        添加周报生成任务
        
        Args:
            day_of_week: 星期几执行（0=周一, 6=周日）
            hour: 执行小时
            minute: 执行分钟
        """
        from database import DatabaseManager
        from report_engine import ReportGenerator
        
        def weekly_report_job():
            """周报生成任务"""
            try:
                logger.info("开始生成周报...")
                
                with self.app.app_context():
                    clusters = DatabaseManager.get_all_clusters()
                    stats = DatabaseManager.get_accident_statistics()
                    
                    if not clusters:
                        logger.warning("暂无热点数据，跳过报告生成")
                        return
                    
                    generator = ReportGenerator()
                    report_path = generator.generate_word_report(clusters, stats)
                    
                    logger.info(f"周报生成完成: {report_path}")
                    
            except Exception as e:
                logger.error(f"周报生成失败: {str(e)}")
        
        self.scheduler.add_job(
            weekly_report_job,
            CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute),
            id='weekly_report',
            name='周报生成任务',
            replace_existing=True
        )
        
        logger.info(f"已添加周报生成任务，执行时间: 每周{day_of_week} {hour:02d}:{minute:02d}")
    
    def add_auto_import_task(self, hour=1, minute=0):
        """
        添加自动导入任务
        
        Args:
            hour: 执行小时（默认凌晨1点）
            minute: 执行分钟
        """
        def auto_import_job():
            """自动导入任务"""
            try:
                logger.info("开始执行自动导入任务...")
                
                with self.app.app_context():
                    importer = AutoImporter()
                    result = importer.scan_and_import()
                    
                    logger.info(f"自动导入任务完成: 处理文件 {result['success_files']}/{result['total_files']}, "
                              f"有效记录 {result['valid_records']}/{result['total_records']}")
                    
            except Exception as e:
                logger.error(f"自动导入任务失败: {str(e)}")
        
        self.scheduler.add_job(
            auto_import_job,
            CronTrigger(hour=hour, minute=minute),
            id='auto_import',
            name='自动导入任务',
            replace_existing=True
        )
        
        logger.info(f"已添加自动导入任务，执行时间: {hour:02d}:{minute:02d}")
    
    def list_jobs(self):
        """列出所有任务"""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else None
            })
        return jobs

