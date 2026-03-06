"""
报表生成器
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from datetime import datetime
import os
from config import Config

class ReportGenerator:
    """报表生成器"""
    
    def __init__(self):
        self.report_folder = Config.REPORT_FOLDER
        os.makedirs(self.report_folder, exist_ok=True)
        self._register_fonts()
    
    def _register_fonts(self):
        """注册中文字体"""
        try:
            # Windows系统字体路径
            font_paths = [
                'C:/Windows/Fonts/simhei.ttf',  # 黑体
                'C:/Windows/Fonts/simsun.ttc',  # 宋体
                'C:/Windows/Fonts/msyh.ttf',    # 微软雅黑
                '/System/Library/Fonts/PingFang.ttc',  # Mac
                '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',  # Linux
            ]
            
            # 尝试注册字体
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('Chinese', font_path))
                        return
                    except:
                        continue
            
            # 如果没有找到字体，使用内置字体（不支持中文）
            print("警告: 未找到中文字体，PDF可能无法正确显示中文")
        except Exception as e:
            print(f"注册字体失败: {str(e)}")
    
    def generate_pdf_report(self, clusters, statistics):
        """
        生成PDF报告
        
        Args:
            clusters: 聚类列表
            statistics: 统计信息
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'traffic_report_{timestamp}.pdf'
        filepath = os.path.join(self.report_folder, filename)
        
        # 创建PDF文档
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        
        # 创建中文样式
        styles = getSampleStyleSheet()
        
        # 标题样式
        title_style = ParagraphStyle(
            'ChineseTitle',
            parent=styles['Title'],
            fontName='Chinese',
            fontSize=24,
            alignment=TA_CENTER,
            spaceAfter=20
        )
        
        # 标题1样式
        heading_style = ParagraphStyle(
            'ChineseHeading',
            parent=styles['Heading1'],
            fontName='Chinese',
            fontSize=16,
            spaceAfter=12
        )
        
        # 正文样式
        normal_style = ParagraphStyle(
            'ChineseNormal',
            parent=styles['Normal'],
            fontName='Chinese',
            fontSize=12,
            leading=20
        )
        
        # 标题
        title = Paragraph('交通事故热点分析报告', title_style)
        story.append(title)
        story.append(Spacer(1, 0.3*inch))
        
        # 报告时间
        report_time = Paragraph(
            f'报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            normal_style
        )
        story.append(report_time)
        story.append(Spacer(1, 0.2*inch))
        
        # 概览统计
        story.append(Paragraph('一、数据概览', heading_style))
        story.append(Spacer(1, 0.1*inch))
        
        overview_data = [
            ['统计项', '数值'],
            ['事故总数', str(statistics.get('total_count', 0))],
            ['热点区域数', str(len(clusters))],
            ['平均严重程度评分', f"{statistics.get('avg_severity_score', 0):.2f}"]
        ]
        
        overview_table = Table(overview_data, colWidths=[3*inch, 2*inch])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Chinese'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
        ]))
        
        story.append(overview_table)
        story.append(Spacer(1, 0.3*inch))
        
        # 热点详情
        story.append(Paragraph('二、热点区域详情', heading_style))
        story.append(Spacer(1, 0.1*inch))
        
        # 子标题样式
        heading2_style = ParagraphStyle(
            'ChineseHeading2',
            parent=styles['Heading2'],
            fontName='Chinese',
            fontSize=14,
            spaceAfter=10
        )
        
        for idx, cluster in enumerate(clusters[:10], 1):  # 最多显示10个
            story.append(Paragraph(f'热点 {idx}', heading2_style))
            
            cluster_data = [
                ['项目', '内容'],
                ['中心坐标', f"({cluster.center_latitude:.6f}, {cluster.center_longitude:.6f})"],
                ['事故数量', str(cluster.accident_count)],
                ['半径', f"{cluster.radius} km" if cluster.radius else '未知'],
                ['严重程度评分', f"{cluster.severity_score:.2f}" if cluster.severity_score else '未评分'],
                ['主要事故类型', cluster.main_accident_type or '未知'],
                ['主要时段', cluster.main_time_period or '未知']
            ]
            
            cluster_table = Table(cluster_data, colWidths=[2*inch, 3.5*inch])
            cluster_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Chinese'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6)
            ]))
            
            story.append(cluster_table)
            
            # 治理建议
            if cluster.suggestions:
                story.append(Spacer(1, 0.1*inch))
                suggestions = Paragraph(f'<b>治理建议:</b> {cluster.suggestions}', normal_style)
                story.append(suggestions)
            
            story.append(Spacer(1, 0.2*inch))
        
        # 生成PDF
        doc.build(story)
        
        return filepath
    
    def generate_word_report(self, clusters, statistics):
        """
        生成Word报告
        
        Args:
            clusters: 聚类列表
            statistics: 统计信息
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'traffic_report_{timestamp}.docx'
        filepath = os.path.join(self.report_folder, filename)
        
        # 创建文档
        doc = Document()
        
        # 标题
        title = doc.add_heading('交通事故热点分析报告', 0)
        title.alignment = 1  # 居中
        
        # 报告时间
        doc.add_paragraph(f'报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        doc.add_paragraph('')
        
        # 一、数据概览
        doc.add_heading('一、数据概览', 1)
        
        table = doc.add_table(rows=4, cols=2)
        table.style = 'Light Grid Accent 1'
        
        table.cell(0, 0).text = '统计项'
        table.cell(0, 1).text = '数值'
        table.cell(1, 0).text = '事故总数'
        table.cell(1, 1).text = str(statistics.get('total_count', 0))
        table.cell(2, 0).text = '热点区域数'
        table.cell(2, 1).text = str(len(clusters))
        table.cell(3, 0).text = '平均严重程度评分'
        table.cell(3, 1).text = f"{statistics.get('avg_severity_score', 0):.2f}"
        
        doc.add_paragraph('')
        
        # 二、热点区域详情
        doc.add_heading('二、热点区域详情', 1)
        
        for idx, cluster in enumerate(clusters[:10], 1):
            doc.add_heading(f'热点 {idx}', 2)
            
            # 基本信息表格
            cluster_table = doc.add_table(rows=7, cols=2)
            cluster_table.style = 'Light Shading Accent 1'
            
            cluster_table.cell(0, 0).text = '项目'
            cluster_table.cell(0, 1).text = '内容'
            cluster_table.cell(1, 0).text = '中心坐标'
            cluster_table.cell(1, 1).text = f"({cluster.center_latitude:.6f}, {cluster.center_longitude:.6f})"
            cluster_table.cell(2, 0).text = '事故数量'
            cluster_table.cell(2, 1).text = str(cluster.accident_count)
            cluster_table.cell(3, 0).text = '半径'
            cluster_table.cell(3, 1).text = f"{cluster.radius} km" if cluster.radius else '未知'
            cluster_table.cell(4, 0).text = '严重程度评分'
            cluster_table.cell(4, 1).text = f"{cluster.severity_score:.2f}" if cluster.severity_score else '未评分'
            cluster_table.cell(5, 0).text = '主要事故类型'
            cluster_table.cell(5, 1).text = cluster.main_accident_type or '未知'
            cluster_table.cell(6, 0).text = '主要时段'
            cluster_table.cell(6, 1).text = cluster.main_time_period or '未知'
            
            # 治理建议
            if cluster.suggestions:
                doc.add_paragraph(f'治理建议: {cluster.suggestions}', style='Intense Quote')
            
            doc.add_paragraph('')
        
        # 三、总结与建议
        doc.add_heading('三、总结与建议', 1)
        doc.add_paragraph('1. 加强重点热点区域的交通管理和安全设施建设')
        doc.add_paragraph('2. 针对高峰时段增派警力，加强交通疏导')
        doc.add_paragraph('3. 完善道路标识和警示系统')
        doc.add_paragraph('4. 定期开展交通安全教育和宣传')
        doc.add_paragraph('5. 建立长效监测机制，持续跟踪热点变化')
        
        # 保存文档
        doc.save(filepath)
        
        return filepath

