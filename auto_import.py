"""
自动数据导入模块
"""
import os
import glob
from datetime import datetime
from data_preprocessing import FileParser, DataCleaner
from database import DatabaseManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AutoImporter:
    """自动数据导入器"""
    
    def __init__(self, import_folder='auto_import'):
        """
        初始化导入器
        
        Args:
            import_folder: 自动导入文件夹路径
        """
        self.import_folder = import_folder
        os.makedirs(import_folder, exist_ok=True)
        
        # 已处理文件夹
        self.processed_folder = os.path.join(import_folder, 'processed')
        os.makedirs(self.processed_folder, exist_ok=True)
        
        # 错误文件夹
        self.error_folder = os.path.join(import_folder, 'error')
        os.makedirs(self.error_folder, exist_ok=True)
    
    def scan_and_import(self):
        """
        扫描并导入新文件
        
        Returns:
            导入结果统计
        """
        result = {
            'total_files': 0,
            'success_files': 0,
            'error_files': 0,
            'total_records': 0,
            'valid_records': 0
        }
        
        # 扫描CSV和Excel文件
        file_patterns = [
            os.path.join(self.import_folder, '*.csv'),
            os.path.join(self.import_folder, '*.xlsx'),
            os.path.join(self.import_folder, '*.xls')
        ]
        
        files = []
        for pattern in file_patterns:
            files.extend(glob.glob(pattern))
        
        result['total_files'] = len(files)
        
        for file_path in files:
            try:
                logger.info(f"开始处理文件: {file_path}")
                
                # 解析文件
                df = FileParser.parse_file(file_path)
                
                # 验证必需列
                is_valid, missing_columns = FileParser.validate_required_columns(df)
                if not is_valid:
                    raise ValueError(f"文件缺少必需列: {', '.join(missing_columns)}")
                
                total_count = len(df)
                result['total_records'] += total_count
                
                # 清洗数据
                df_cleaned = DataCleaner.clean_accident_data(df)
                valid_count = len(df_cleaned)
                result['valid_records'] += valid_count
                
                # 保存到数据库
                data_list = DataCleaner.export_to_dict_list(df_cleaned)
                DatabaseManager.add_accidents_batch(data_list)
                
                # 移动到已处理文件夹
                filename = os.path.basename(file_path)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                new_filename = f"{timestamp}_{filename}"
                new_path = os.path.join(self.processed_folder, new_filename)
                os.rename(file_path, new_path)
                
                result['success_files'] += 1
                logger.info(f"文件处理成功: {filename}, 有效记录: {valid_count}/{total_count}")
                
            except Exception as e:
                logger.error(f"文件处理失败: {file_path}, 错误: {str(e)}")
                
                # 移动到错误文件夹
                filename = os.path.basename(file_path)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                new_filename = f"{timestamp}_{filename}"
                new_path = os.path.join(self.error_folder, new_filename)
                os.rename(file_path, new_path)
                
                # 记录错误日志
                error_log_path = new_path + '.error.txt'
                with open(error_log_path, 'w', encoding='utf-8') as f:
                    f.write(f"处理时间: {datetime.now()}\n")
                    f.write(f"错误信息: {str(e)}\n")
                
                result['error_files'] += 1
        
        return result
    
    def get_import_statistics(self):
        """
        获取导入统计信息
        
        Returns:
            统计信息字典
        """
        processed_files = glob.glob(os.path.join(self.processed_folder, '*'))
        error_files = glob.glob(os.path.join(self.error_folder, '*.csv')) + \
                     glob.glob(os.path.join(self.error_folder, '*.xlsx')) + \
                     glob.glob(os.path.join(self.error_folder, '*.xls'))
        
        return {
            'processed_count': len(processed_files),
            'error_count': len(error_files)
        }

