"""
系统启动文件
"""
from api_server import create_app
from scheduler import TaskScheduler

# 创建应用
app = create_app()

# 创建调度器
scheduler = TaskScheduler(app)

# 添加定时任务
with app.app_context():
    # 每日凌晨1点执行自动导入
    scheduler.add_auto_import_task(hour=1, minute=0)
    
    # 每日凌晨2点执行聚类任务
    scheduler.add_daily_clustering_task(hour=2, minute=0)
    
    # 每周一早上8点生成周报
    scheduler.add_weekly_report_task(day_of_week=0, hour=8, minute=0)
    
    # 启动调度器
    scheduler.start()

if __name__ == '__main__':
    print("=" * 60)
    print("🚦 交通事故热点分析系统")
    print("=" * 60)
    print(f"📍 服务地址: http://localhost:5000")
    print(f"📊 主页: http://localhost:5000/")
    print("=" * 60)
    print("\n定时任务:")
    for job in scheduler.list_jobs():
        print(f"  - {job['name']}: 下次运行 {job['next_run']}")
    print("=" * 60)
    
    try:
        app.run(host='0.0.0.0', port=5001, debug=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n正在关闭调度器...")
        scheduler.shutdown()
        print("系统已停止")

