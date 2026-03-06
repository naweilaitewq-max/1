"""
Flask 应用主文件
"""
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database import db, DatabaseManager
from api_server.routes import register_routes
import os

def create_app(config_class=Config):
    """创建Flask应用"""
    # 获取项目根目录
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 创建Flask应用，指定模板和静态文件目录
    app = Flask(__name__,
                template_folder=os.path.join(base_dir, 'templates'),
                static_folder=os.path.join(base_dir, 'static'))
    app.config.from_object(config_class)
    
    # 初始化配置
    config_class.init_app(app)
    
    # 初始化CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # 初始化数据库
    DatabaseManager.init_db(app)
    
    # 注册路由
    register_routes(app)
    
    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': '接口不存在'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': '服务器内部错误'}), 500
    
    # 健康检查
    @app.route('/health')
    def health_check():
        return jsonify({'status': 'ok', 'message': '系统运行正常'})
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("=" * 60)
    print("🚦 交通事故热点分析系统")
    print("=" * 60)
    print(f"📍 服务地址: http://localhost:5000")
    print(f"📊 API文档: http://localhost:5000/api/docs")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)

