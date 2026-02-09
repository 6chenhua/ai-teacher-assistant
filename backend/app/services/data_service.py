import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from app.services.file_service import FileService

class DataService:
    def __init__(self):
        self._ensure_directories()
        self._init_admin_user()
        self.file_service = FileService()
    
    def _ensure_directories(self):
        for dir_path in [Config.USERS_DIR, Config.LECTURES_DIR, Config.QUESTIONS_DIR]:
            os.makedirs(dir_path, exist_ok=True)
    
    def _init_admin_user(self):
        admin_username = '1'
        admin_password = '1'
        admin_user_file = os.path.join(Config.USERS_DIR, 'admin.json')
        
        if not os.path.exists(admin_user_file):
            user_data = {
                'id': 'admin',
                'username': admin_username,
                'password_hash': generate_password_hash(admin_password),
                'is_admin': True,
                'course_progress': {},
                'quiz_history': {},
                'wrong_questions': {}
            }
            self._write_json(admin_user_file, user_data)
    
    def _read_json(self, filepath: str) -> dict:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _write_json(self, filepath: str, data: dict):
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_courses(self) -> List[Dict]:
        courses = []
        for filename in os.listdir(Config.LECTURES_DIR):
            if filename.endswith('.json'):
                lecture_path = os.path.join(Config.LECTURES_DIR, filename)
                course_data = self._read_json(lecture_path)
                courses.append({
                    'id': course_data.get('id', filename[:-5]),
                    'name': course_data.get('name', filename[:-5]),
                    'description': course_data.get('description', ''),
                    'tags': course_data.get('tags', [])
                })
        return courses
    
    def get_course_detail(self, course_id: str) -> Optional[Dict]:
        lecture_path = os.path.join(Config.LECTURES_DIR, f'{course_id}.json')
        return self._read_json(lecture_path)
    
    def get_user_file_path(self, user_id: str) -> str:
        return os.path.join(Config.USERS_DIR, f'{user_id}.json')
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        filepath = self.get_user_file_path(user_id)
        return self._read_json(filepath) if os.path.exists(filepath) else None
    
    def create_user(self, username: str, password: str) -> Optional[Dict]:
        for filename in os.listdir(Config.USERS_DIR):
            if filename.endswith('.json'):
                filepath = os.path.join(Config.USERS_DIR, filename)
                user_data = self._read_json(filepath)
                if user_data.get('username') == username:
                    return None
        
        user_id = str(uuid.uuid4())
        user_data = {
            'id': user_id,
            'username': username,
            'password_hash': generate_password_hash(password),
            'course_progress': {},
            'quiz_history': {},
            'wrong_questions': {}
        }
        filepath = self.get_user_file_path(user_id)
        self._write_json(filepath, user_data)
        return user_data
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        for filename in os.listdir(Config.USERS_DIR):
            if filename.endswith('.json'):
                filepath = os.path.join(Config.USERS_DIR, filename)
                user_data = self._read_json(filepath)
                if user_data.get('username') == username:
                    if check_password_hash(user_data.get('password_hash', ''), password):
                        return user_data
        return None
    
    def update_user_progress(self, user_id: str, course_id: str, progress: dict):
        user_data = self.get_user(user_id)
        if user_data:
            user_data['course_progress'][course_id] = progress
            filepath = self.get_user_file_path(user_id)
            self._write_json(filepath, user_data)
    
    def save_quiz_result(self, user_id: str, course_id: str, result: dict):
        user_data = self.get_user(user_id)
        if user_data:
            if 'quiz_history' not in user_data:
                user_data['quiz_history'] = {}
            user_data['quiz_history'][course_id] = result
            filepath = self.get_user_file_path(user_id)
            self._write_json(filepath, user_data)
    
    def save_wrong_questions(self, user_id: str, course_id: str, wrong_questions: List[Dict]):
        user_data = self.get_user(user_id)
        if user_data:
            if 'wrong_questions' not in user_data:
                user_data['wrong_questions'] = {}
            user_data['wrong_questions'][course_id] = wrong_questions
            filepath = self.get_user_file_path(user_id)
            self._write_json(filepath, user_data)
    
    def get_questions_for_course(self, course_id: str) -> List[Dict]:
        question_path = os.path.join(Config.QUESTIONS_DIR, f'{course_id}.json')
        return self._read_json(question_path).get('questions', [])
    
    def create_course_with_file(self, course_id: str, course_info: Dict, 
                                 content: str, source_file: str = None,
                                 file_type: str = 'text') -> Dict:
        """
        创建课程（带文件支持）

        Args:
            course_id: 课程ID
            course_info: 课程信息
            content: 课程内容（TXT/MD才有）
            source_file: 原始文件名（PDF需要）
            file_type: 'text' 或 'pdf'
        
        Returns:
            创建的课程数据
        """
        course_data = {
            'id': course_id,
            'name': course_info.get('name', ''),
            'description': course_info.get('description', ''),
            'tags': course_info.get('tags', []),
            'type': file_type,
            'content': content if file_type == 'text' else '',
            'source_file': source_file,
            'file_size': 0,
            'upload_date': datetime.now().strftime('%Y-%m-%d'),
            'indexed': False
        }
        
        lecture_path = os.path.join(Config.LECTURES_DIR, f'{course_id}.json')
        
        info = self._write_json(lecture_path, course_data)
        return course_data
    
    def update_course_indexed_status(self, course_id: str, indexed: bool = True):
        """更新课程索引状态"""
        lecture_data = self.get_course_detail(course_id)
        if lecture_data:
            lecture_data['indexed'] = indexed
            lecture_path = os.path.join(Config.LECTURES_DIR, f'{course_id}.json')
            self._write_json(lecture_path, lecture_data)
            return True
        return False