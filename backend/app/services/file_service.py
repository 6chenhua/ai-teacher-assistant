"""
文件服务类
处理文件上传、复制、验证等操作
"""
import os
import shutil
from typing import Optional, Dict
from config import Config

class FileService:
    """文件服务类"""

    def __init__(self):
        self.supported_lecture_extensions = ['.pdf', '.txt', '.md']
        self.supported_question_extensions = ['.pdf', '.txt', '.md']

    def save_lecture_file(self, source_path: str, course_id: str) -> Dict:
        """
        保存讲义文件到src/lectures/

        Args:
            source_path: 源文件路径
            course_id: 课程ID

        Returns:
            文件信息字典
        """
        filename = os.path.basename(source_path)
        ext = os.path.splitext(filename)[1].lower()

        if ext not in self.supported_lecture_extensions:
            raise ValueError(f"不支持的讲义文件格式: {ext}")

        dest_path = os.path.join(Config.SRC_LECTURES_DIR, filename)

        info = {
            'filename': filename,
            'source_path': source_path,
            'dest_path': dest_path,
            'size': 0,
            'type': self.get_file_type(ext)
        }

        try:
            shutil.copy2(source_path, dest_path)
            info['size'] = os.path.getsize(dest_path)
            return {'success': True, 'file': info}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def save_question_file(self, source_path: str, course_id: str) -> Dict:
        """
        保存题目文件到src/questions/

        Args:
            source_path: 源文件路径
            course_id: 课程ID

        Returns:
            文件信息字典
        """
        filename = os.path.basename(source_path)
        ext = os.path.splitext(filename)[1].lower()

        if ext not in self.supported_question_extensions:
            raise ValueError(f"不支持的题目文件格式: {ext}")

        dest_path = os.path.join(Config.SRC_QUESTIONS_DIR, filename)

        info = {
            'filename': filename,
            'source_path': source_path,
            'dest_path': dest_path,
            'size': 0,
            'type': self.get_file_type(ext)
        }

        try:
            shutil.copy2(source_path, dest_path)
            info['size'] = os.path.getsize(dest_path)
            return {'success': True, 'file': info}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_file_path(self, file_type: str, filename: str) -> str:
        """
        获取文件的完整路径

        Args:
            file_type: 'lecture' 或 'question'
            filename: 文件名

        Returns:
            文件完整路径
        """
        if file_type == 'lecture':
            return os.path.join(Config.SRC_LECTURES_DIR, filename)
        elif file_type == 'question':
            return os.path.join(Config.SRC_QUESTIONS_DIR, filename)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")

    def file_exists(self, file_type: str, filename: str) -> bool:
        """检查文件是否存在"""
        file_path = self.get_file_path(file_type, filename)
        return os.path.exists(file_path)

    def get_file_type(self, extension: str) -> str:
        """根据扩展名返回文件类型"""
        mapping = {
            '.pdf': 'pdf',
            '.txt': 'text',
            '.md': 'text'
        }
        return mapping.get(extension.lower(), 'unknown')

    def delete_file(self, file_type: str, filename: str) -> bool:
        """
        删除文件

        Args:
            file_type: 'lecture' 或 'question'
            filename: 文件名

        Returns:
            是否成功
        """
        file_path = self.get_file_path(file_type, filename)

        if not os.path.exists(file_path):
            return False

        try:
            os.remove(file_path)
            return True
        except Exception:
            return False

    def list_files(self, file_type: str) -> list:
        """列出所有文件"""
        if file_type == 'lecture':
            dir_path = Config.SRC_LECTURES_DIR
        elif file_type == 'question':
            dir_path = Config.SRC_QUESTIONS_DIR
        else:
            return []

        if not os.path.exists(dir_path):
            return []

        files = []
        for filename in os.listdir(dir_path):
            file_path = os.path.join(dir_path, filename)
            if os.path.isfile(file_path):
                files.append({
                    'filename': filename,
                    'size': os.path.getsize(file_path),
                    'type': self.get_file_type(os.path.splitext(filename)[1])
                })

        return files