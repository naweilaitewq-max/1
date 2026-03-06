"""
文件上传路由
"""
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from config import Config
from data_preprocessing import FileParser, DataCleaner
from database import DatabaseManager

upload_bp = Blueprint('upload', __name__)

def allowed_file(filename):
    """检查文件扩展名"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@upload_bp.route('/upload', methods=['POST'])
def upload_file():
    """
    上传事故数据文件
    
    Request:
        - file: 文件对象（CSV或Excel格式）
    
    Response:
        {
            "success": true,
            "message": "上传成功",
            "data": {
                "total_count": 100,
                "valid_count": 95,
                "invalid_count": 5
            }
        }
    """
    try:
        # 检查文件是否存在
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'message': '未找到上传文件'
            }), 400
        
        file = request.files['file']
        
        # 检查文件名
        if file.filename == '':
            return jsonify({
                'success': False,
                'message': '文件名为空'
            }), 400
        
        # 检查文件类型
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'message': f'不支持的文件格式，仅支持: {", ".join(Config.ALLOWED_EXTENSIONS)}'
            }), 400
        
        # 保存文件
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # 解析文件
        df = FileParser.parse_file(filepath)
        
        # 验证必需列
        is_valid, missing_columns = FileParser.validate_required_columns(df)
        if not is_valid:
            return jsonify({
                'success': False,
                'message': f'文件缺少必需列: {", ".join(missing_columns)}'
            }), 400
        
        total_count = len(df)
        
        # 清洗数据
        df_cleaned = DataCleaner.clean_accident_data(df)
        valid_count = len(df_cleaned)
        invalid_count = total_count - valid_count
        
        # 保存到数据库
        data_list = DataCleaner.export_to_dict_list(df_cleaned)
        DatabaseManager.add_accidents_batch(data_list)
        
        return jsonify({
            'success': True,
            'message': '上传成功',
            'data': {
                'total_count': total_count,
                'valid_count': valid_count,
                'invalid_count': invalid_count,
                'filename': filename
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'上传失败: {str(e)}'
        }), 500

@upload_bp.route('/template', methods=['GET'])
def download_template():
    """
    下载数据模板
    
    Response:
        CSV模板文件
    """
    from flask import send_file
    import pandas as pd
    from io import BytesIO
    
    # 创建模板DataFrame
    template_data = {
        'accident_time': ['2024-01-01 08:30:00'],
        'latitude': [39.9042],
        'longitude': [116.4074],
        'accident_type': ['追尾事故'],
        'severity': ['一般'],
        'casualties': [0],
        'weather_condition': ['晴天'],
        'road_condition': ['良好'],
        'location_desc': ['某某路口']
    }
    
    df = pd.DataFrame(template_data)
    
    # 转换为CSV
    output = BytesIO()
    df.to_csv(output, index=False, encoding='utf-8-sig')
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/csv',
        as_attachment=True,
        download_name='accident_template.csv'
    )

