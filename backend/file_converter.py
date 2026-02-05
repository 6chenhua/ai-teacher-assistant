"""
文件格式转换工具（改进版）
支持将PDF和TXT格式的讲义和题目转换为JSON格式
同时处理原始文件保存
"""
import os
import json
from typing import Dict, List, Optional
from config import Config

class FileConverter:
    """文件格式转换器"""

    def __init__(self):
        self.supported_lecture_formats = ['.pdf', '.txt', '.md']
        self.supported_question_formats = ['.pdf', '.txt', '.md']
        from app.services.file_service import FileService
        self.file_service = FileService()

    def convert_lecture_to_json(self, file_path: str, course_info: Dict, 
                                save_to_src: bool = True) -> tuple:
        """
        将讲义文件转换为JSON格式

        Args:
            file_path: 讲义文件路径（PDF或TXT）
            course_info: 课程信息字典
            save_to_src: 是否保存原始文件到src目录

        Returns:
            (JSON数据, 原始文件信息)
        """
        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == '.pdf':
            content = ""
            file_type = 'pdf'
            # 提取文本用于向量索引（但不存入JSON）
            extracted_text = self._extract_text_from_pdf(file_path)
        elif file_ext == '.txt' or file_ext == '.md':
            content = self._read_text_file(file_path)
            file_type = 'text'
            extracted_text = content
        else:
            raise ValueError(f"不支持的讲义文件格式: {file_ext}")

        source_file_info = None
        if save_to_src:
            result = self.file_service.save_lecture_file(file_path, course_info.get('id', ''))
            if result.get('success'):
                source_file_info = result['file']
                source_file = source_file_info['filename']
            else:
                print(f"保存原始文件失败: {result.get('error')}")

        json_data = {
            "id": course_info.get("id", self._generate_id_from_filename(file_path)),
            "name": course_info.get("name", os.path.splitext(os.path.basename(file_path))[0]),
            "description": course_info.get("description", f"课程: {os.path.basename(file_path)}"),
            "tags": course_info.get("tags", []),
            "type": file_type,
            "content": content,
            "source_file": source_file_info['filename'] if source_file_info else os.path.basename(file_path),
            "file_size": source_file_info['size'] if source_file_info else os.path.getsize(file_path) if os.path.exists(file_path) else 0,
            "upload_date": self._get_current_date(),
            "indexed": False
        }

        return json_data, extracted_text, source_file_info

    def convert_questions_to_json(self, file_path: str, 
                                  save_to_src: bool = True) -> tuple:
        """
        将题目文件转换为JSON格式

        Args:
            file_path: 题目文件路径（PDF或TXT）
            save_to_src: 是否保存原始文件到src目录

        Returns:
            (JSON数据, 原始文件信息)
        """
        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == '.pdf':
            text = self._extract_text_from_pdf(file_path)
            questions = self._parse_questions_from_text(text, source='pdf')
        elif file_ext == '.txt' or file_ext == '.md':
            text = self._read_text_file(file_path)
            questions = self._parse_questions_from_text(text, source='txt')
        else:
            raise ValueError(f"不支持的题目文件格式: {file_ext}")

        source_file_info = None
        if save_to_src:
            result = self.file_service.save_question_file(file_path, 'questions')
            if result.get('success'):
                source_file_info = result['file']

        json_data = {
            "questions": questions
        }

        return json_data, source_file_info

    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        """从PDF中提取文本"""
        try:
            import pdfplumber
            text = []
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
            return "\n\n".join(text)
        except ImportError:
            try:
                import PyPDF2
                text = []
                with open(pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        text.append(page.extract_text())
                return "\n\n".join(text)
            except ImportError:
                raise Exception(
                    "请安装PDF解析库：\n"
                    "方法1：pip install pdfplumber\n"
                    "方法2：pip install PyPDF2"
                )
        except Exception as e:
            raise Exception(f"PDF提取失败: {str(e)}")

    def _read_text_file(self, file_path: str) -> str:
        """读取文本文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _parse_questions_from_text(self, text: str, source: str = 'txt') -> List[Dict]:
        """从文本中解析题目"""
        questions = []

        lines = text.split('\n')
        current_question = None
        current_options = []
        collecting_options = False

        for line in lines:
            line = line.strip()
            if not line:
                continue

            is_question_start = (
                line.lower().startswith('q') or
                (line[0].isdigit() and '.' in line[:5]) or
                (line[0].isdigit() and ')' in line[:5])
            )

            if is_question_start and current_options == []:
                if current_question:
                    questions.append(current_question)

                question_text = self._clean_question_text(line)

                current_question = {
                    "id": f"q_{len(questions) + 1}",
                    "question": question_text,
                    "options": ["", "", "", ""],
                    "correct_answer": 0,
                    "explanation": ""
                }
                collecting_options = True

            elif collecting_options and len(current_options) < 4 and current_question:
                option_letter = self._extract_option_letter(line)

                if option_letter:
                    option_text = line.split(maxsplit=1)[1] if len(line.split()) > 1 else ""
                    current_options.append(option_letter)

                    option_index = ord(option_letter.upper()) - ord('A')
                    if 0 <= option_index < 4:
                        current_question["options"][option_index] = option_text

            elif current_question and ('答案' in line or '正确答案' in line or 'answer' in line.lower()):
                answer = self._extract_answer_letter(line)
                if answer:
                    answer_index = ord(answer.upper()) - ord('A')
                    if 0 <= answer_index < 4:
                        current_question["correct_answer"] = answer_index

            elif current_question and ('解析' in line or 'explanation' in line.lower()):
                explanation_text = line.split(':', 1)[1].strip() if ':' in line else ""
                if explanation_text:
                    current_question["explanation"] += explanation_text + " "

        if current_question:
            questions.append(current_question)

        if len(questions) == 0:
            questions = self._parse_questions_alternative_format(text)

        return questions

    def _parse_questions_alternative_format(self, text: str) -> List[Dict]:
        """尝试其他题目解析格式"""
        import re

        questions = []
        patterns = [
            r'Q(\d+):\s*(.+?)\s*A\.\s*(.+?)\s*B\.\s*(.+?)\s*C\.\s*(.+?)\s*D\.\s*(.+?)\s*答案[：:]\s*([ABCD])\s*(?:解析[：:]\s*(.+))?',
            r'(\d+)\.\s*(.+?)\s*A\.\s*(.+?)\s*B\.\s*(.+?)\s*C\.\s*(.+?)\s*D\.\s*(.+?)\s*答案[：:]\s*([ABCD])',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)

            for match in matches:
                match_len = len(match)
                if match_len >= 7:
                    q_num = match[0]
                    q_text = match[1]
                    opt_a = match[2]
                    opt_b = match[3]
                    opt_c = match[4]
                    opt_d = match[5]
                    answer = match[6]
                    explanation = match[7] if match_len > 7 else ""

                    questions.append({
                        "id": f"q_{q_num or len(questions) + 1}",
                        "question": q_text.strip(),
                        "options": [opt_a.strip(), opt_b.strip(), opt_c.strip(), opt_d.strip()],
                        "correct_answer": ord(answer.upper()) - ord('A') if answer else 0,
                        "explanation": explanation.strip()
                    })

            if questions:
                break

        return questions

    def _clean_question_text(self, line: str) -> str:
        """清理题目文本"""
        import re
        return re.sub(r'^\d+[.)、]|\s*[Qq]?\d*[.)、]\s*', '', line).strip()

    def _extract_option_letter(self, line: str) -> Optional[str]:
        """从行中提取选项字母"""
        import re
        patterns = [
            r'^([A-D])[.)、)]\s*',
            r'^\(?([A-D])\)\s*',
        ]

        for pattern in patterns:
            match = re.match(pattern, line)
            if match:
                return match.group(1).upper()

        return None

    def _extract_answer_letter(self, line: str) -> Optional[str]:
        """从行中提取答案字母"""
        import re
        patterns = [
            r'[答案正确答案Answernswer][：:]\s*([A-D])',
            r'[答案|Answer]\s*[:：]\s*([A-D])',
        ]

        for pattern in patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                return match.group(1).upper()

        return None

    def _generate_id_from_filename(self, file_path: str) -> str:
        """从文件名生成课程ID"""
        import re
        import hashlib
        import time

        filename = os.path.splitext(os.path.basename(file_path))[0]

        # 提取可能的英文字符串
        english_match = re.search(r'[a-zA-Z0-9_-]+', filename)
        if english_match:
            # 使用提取的英文字符串
            base_id = english_match.group().lower()
        else:
            # 如果没有英文字符，使用MD5哈希生成ID
            base_id = 'course_' + hashlib.md5(filename.encode('utf-8')).hexdigest()[:8]

        # 移除特殊字符，只保留字母数字下划线连字符
        clean_id = re.sub(r'[^a-zA-Z0-9_-]', '_', base_id)
        clean_id = re.sub(r'_+', '_', clean_id).strip('_')

        # 如果清理后为空，使用时间戳
        if not clean_id:
            clean_id = f'course_{int(time.time())}'

        return clean_id

    def _get_current_date(self) -> str:
        """获取当前日期"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d')