"""
报表生成路由
"""
from flask import Blueprint, jsonify, send_file
from database import DatabaseManager
from report_engine import ReportGenerator
import os
from config import Config

report_bp = Blueprint('report', __name__)

@report_bp.route('/report', methods=['GET'])
def generate_report():
    """
    生成分析报告
    
    Response:
        PDF文件下载
    """
    try:
        # 获取数据
        clusters = DatabaseManager.get_all_clusters()
        stats = DatabaseManager.get_accident_statistics()
        
        if not clusters:
            return jsonify({
                'success': False,
                'message': '暂无热点数据，请先训练模型'
            }), 400
        
        # 生成报告
        generator = ReportGenerator()
        report_path = generator.generate_pdf_report(clusters, stats)
        
        return send_file(
            report_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='traffic_analysis_report.pdf'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'生成报告失败: {str(e)}'
        }), 500

@report_bp.route('/report/word', methods=['GET'])
def generate_word_report():
    """
    生成Word格式报告
    
    Response:
        DOCX文件下载
    """
    try:
        # 获取数据
        clusters = DatabaseManager.get_all_clusters()
        stats = DatabaseManager.get_accident_statistics()
        
        if not clusters:
            return jsonify({
                'success': False,
                'message': '暂无热点数据，请先训练模型'
            }), 400
        
        # 生成报告
        generator = ReportGenerator()
        report_path = generator.generate_word_report(clusters, stats)
        
        return send_file(
            report_path,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            download_name='traffic_analysis_report.docx'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'生成报告失败: {str(e)}'
        }), 500

