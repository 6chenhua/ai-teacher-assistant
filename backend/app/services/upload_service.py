"""
课程文件上传处理服务
"""
import os
import json
import sys
from werkzeug.utils import secure_filename
from app.services.file_service import FileService
from config import Config
import requests
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../utils'))
from file_converter import FileConverter

class UploadService:
    """上传服务"""

    def __init__(self):
        self.file_service = FileService()
        self.converter = FileConverter()
        self.allowed_extensions = {'pdf', 'txt', 'md', 'json'}
        self.client = OpenAI(
            api_key=Config.OPENAI_API_KEY,
            base_url=Config.OPENAI_BASE_URL
        )

    def upload_course(self, lecture_file, question_file=None, course_info=None):
        """上传课程文件"""

        if not lecture_file:
            return {'success': False, 'error': '讲义文件不能为空'}

        # 验证文件类型
        lecture_ext = self._get_file_extension(lecture_file.filename)
        if lecture_ext not in self.allowed_extensions:
            return {'success': False, 'error': f'不支持的讲义文件格式: .{lecture_ext}'}

        # 生成课程ID
        course_id = course_info.get('id') if course_info else None
        if not course_id:
            # 优先使用course_name生成ID
            if course_info and course_info.get('name'):
                course_id = self._generate_id_from_name(course_info['name'])
            else:
                # 否则从文件名生成ID
                course_id = self._generate_course_id(lecture_file.filename)

        # 处理讲义文件
        lecture_result = self._process_lecture(lecture_file, course_id, course_info)
        if not lecture_result['success']:
            return lecture_result

        # 处理题目文件（可选）
        question_result = None
        if question_file:
            question_ext = self._get_file_extension(question_file.filename)
            if question_ext == 'json':
                question_result = self._process_question_json(question_file, course_id)
            elif question_ext in self.allowed_extensions:
                question_result = self._process_question_file(question_file, course_id)
            else:
                return {'success': False, 'error': f'不支持的题目文件格式: .{question_ext}'}

        # 自动生成缺失的课程信息（描述、标签）
        course_json_path = os.path.join(Config.LECTURES_DIR, f'{course_id}.json')
        if os.path.exists(course_json_path):
            enhanced = self._enhance_course_info(course_json_path)
            if enhanced:
                print(f"课程 {course_id} 信息已增强（AI生成描述/标签）")

        # 自动索引课程
        indexed = self._auto_index_course(course_id, course_json_path)
        if not indexed:
            print(f"警告：课程 {course_id} 自动索引失败")

        return {
            'success': True,
            'course_id': course_id,
            'lecture_result': lecture_result,
            'question_result': question_result
        }

    def _process_lecture(self, file, course_id, course_info=None):
        """处理讲义文件"""
        ext = self._get_file_extension(file.filename)

        if ext == 'json':
            return self._process_lecture_json(file, course_id)
        else:
            try:
                # 保存文件
                filename = secure_filename(file.filename)
                file_path = os.path.join(Config.SRC_LECTURES_DIR, filename)
                file.save(file_path)

                # 生成课程信息
                if not course_info:
                    info = self._generate_course_info(filename, ext)
                else:
                    info = {
                        'id': course_id,
                        'name': course_info.get('name', filename),
                        'description': course_info.get('description', f'课程: {filename}'),
                        'tags': course_info.get('tags', [])
                    }

                # 转换为JSON（不重复保存到src，因为已经保存了）
                json_data, extracted_text, source_info = self.converter.convert_lecture_to_json(
                    file_path,
                    info,
                    save_to_src=False  # 不重复保存
                )

                # 手动设置source_file
                json_data['source_file'] = filename

                # 保存课程JSON
                output_path = os.path.join(Config.LECTURES_DIR, f'{course_id}.json')
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, ensure_ascii=False, indent=2)

                return {
                    'success': True,
                    'file_path': output_path,
                    'content_length': len(extracted_text),
                    'type': ext
                }

            except Exception as e:
                return {'success': False, 'error': str(e)}

    def _process_question_file(self, file, course_id):
        """处理题目文件（非JSON）"""
        try:
            filename = secure_filename(file.filename)
            file_path = os.path.join(Config.SRC_QUESTIONS_DIR, filename)
            file.save(file_path)

            # 使用LLM解析题目
            questions = self._parse_questions_with_llm(file_path)

            # 保存题目JSON
            questions_json = {'questions': questions}
            output_path = os.path.join(Config.QUESTIONS_DIR, f'{course_id}.json')
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(questions_json, f, ensure_ascii=False, indent=2)

            return {
                'success': True,
                'file_path': output_path,
                'question_count': len(questions)
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _process_question_json(self, file, course_id):
        """处理JSON题目文件"""
        try:
            data = json.load(file)

            # 验证格式
            if 'questions' not in data:
                return {'success': False, 'error': 'JSON格式错误：缺少questions字段'}

            # 保存到目标位置
            output_path = os.path.join(Config.QUESTIONS_DIR, f'{course_id}.json')
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            return {
                'success': True,
                'file_path': output_path,
                'question_count': len(data['questions'])
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _process_lecture_json(self, file, course_id):
        """处理JSON讲义文件"""
        try:
            data = json.load(file)

            # 验证格式
            required_fields = ['id', 'name', 'description', 'content']
            for field in required_fields:
                if field not in data:
                    return {'success': False, 'error': f'JSON格式错误：缺少{field}字段'}

            # 保存到目标位置
            output_path = os.path.join(Config.LECTURES_DIR, f'{course_id}.json')
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            return {
                'success': True,
                'file_path': output_path,
                'content_length': len(data.get('content', ''))
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _parse_questions_with_llm(self, file_path: str) -> list:
        """使用LLM解析题目文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        prompt = f"""请从以下题目文件中提取所有单选题，并转换为JSON格式。

题目文件内容：
{content}

 要求：
1. 只提取单选题，忽略所有判断题
2. 每道题必须包含：题目、选项（2-4个有效选项）、正确答案
3. 不要添加"无此选项"、"以上都不对"、"不确定"等无效选项，只保留实际的有效选项
4. 正确答案返回选项字母（A/B/C/D）
5. 答案解析如果有，请提取到explanation字段
6. 输出格式必须是纯JSON数组，不要有任何其他文字

JSON格式示例：
[
  {{
    "id": "q1",
    "question": "题目内容",
    "options": ["选项A", "选项B", "选项C", "选项D"],
    "correct_answer": 0,
    "explanation": "解析说明"
  }}
]

注意：
- correct_answer: 0=A, 1=B, 2=C, 3=D
- 题目序号保持原样
- 只返回JSON数组，不要有任何解释文字或markdown代码块标记
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是专业的数据解析助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )

            result = response.choices[0].message.content.strip()

            # 清理markdown代码块标记
            if result.startswith('```'):
                result = result.split('\n', 1)[1]
            if result.endswith('```'):
                result = result.rsplit('\n', 1)[0]
            result = result.strip()

            questions = json.loads(result)
            return questions

        except Exception as e:
            print(f"LLM解析失败: {e}")
            return []

    def _generate_course_id(self, filename: str) -> str:
        """从文件名生成课程ID"""
        import re
        import time

        name = os.path.splitext(filename)[0]

        # 提取可能的英文字符串
        english_match = re.search(r'[a-zA-Z0-9_-]+', name)
        if english_match:
            # 使用提取的英文字符串
            base_id = english_match.group().lower()
        else:
            # 使用时间戳作为ID
            base_id = f'course_{int(time.time())}'

        # 移除特殊字符，只保留字母数字下划线连字符
        clean_id = re.sub(r'[^a-zA-Z0-9_-]', '_', base_id)
        clean_id = re.sub(r'_+', '_', clean_id).strip('_')

        # 如果清理后为空，使用时间戳
        if not clean_id:
            clean_id = f'course_{int(time.time())}'

        return clean_id

    def _generate_id_from_name(self, course_name: str) -> str:
        """从课程名称生成ID"""
        import re
        import time
        import hashlib

        # 中文转拼音或使用哈希
        try:
            # 尝试导入pypinyin（可选）
            from pypinyin import lazy_pinyin
            pinyin_list = lazy_pinyin(course_name)
            base_id = '_'.join(pinyin_list).lower()
        except ImportError:
            # 如果没有pypinyin，使用MD5哈希
            base_id = 'course_' + hashlib.md5(course_name.encode('utf-8')).hexdigest()[:8]

        # 清理ID
        clean_id = re.sub(r'[^a-zA-Z0-9_-]', '_', base_id)
        clean_id = re.sub(r'_+', '_', clean_id).strip('_')

        # 如果清理后为空，使用时间戳
        if not clean_id:
            clean_id = f'course_{int(time.time())}'

        return clean_id

    def _generate_course_info(self, filename: str, ext: str) -> dict:
        """生成课程信息"""
        import re

        name = os.path.splitext(filename)[0]

        # 尝试提取中文名称
        # 移除版本号、日期等后缀
        clean_name = re.sub(r'\s*\(?[\d.]+\)?\s*$', '', name)  # 移除版本号如 (1), 2.0等
        clean_name = re.sub(r'\s*[\d.]+\s*$', '', clean_name)    # 移除数字后缀

        # 清理文件名，保留中英文
        clean_name = clean_name.replace('_', ' ').strip()

        if not clean_name:
            clean_name = os.path.splitext(filename)[0]

        return {
            'id': self._generate_course_id(filename),
            'name': clean_name,
            'description': f'课程: {clean_name}',
            'tags': []
        }

    def _get_file_extension(self, filename: str) -> str:
        """获取文件扩展名"""
        return os.path.splitext(filename)[1].lower().lstrip('.')

    def _enhance_course_info(self, course_json_path: str) -> bool:
        """用LLM增强课程信息（生成缺失的描述和标签）"""
        try:
            import json

            # 读取课程JSON
            with open(course_json_path, 'r', encoding='utf-8') as f:
                course = json.load(f)

            # 检查是否需要生成
            needs_enhancement = (
                not course.get('description') or
                course.get('description') == f'课程: {course.get("name", "")}' or
                not course.get('tags') or
                len(course.get('tags', [])) == 0
            )

            if not needs_enhancement:
                return False

            # 获取课程名称和内容
            course_name = course.get('name', '')
            lecture_content = course.get('content', '')

            # 对于PDF，如果content为空但source_file存在，尝试提取文本
            if course.get('type') == 'pdf' and (not lecture_content or len(lecture_content) < 100):
                import os
                import fitz  # pymupdf

                source_file = course.get('source_file')
                if source_file:
                    # 尝试从lectures目录提取
                    lecture_path = os.path.join(Config.LECTURES_DIR, source_file)
                    if not os.path.exists(lecture_path):
                        # 尝试从src/lectures目录提取
                        lecture_path = os.path.join(Config.SRC_LECTURES_DIR, source_file)

                    if os.path.exists(lecture_path):
                        try:
                            print(f"从PDF提取文本: {source_file}")
                            doc = fitz.open(lecture_path)
                            text_list = []
                            for page in doc:
                                page_text = page.get_text()
                                text_list.append(page_text)
                            doc.close()

                            lecture_content = "\n\n".join(text_list)
                            print(f"  提取了 {len(lecture_content)} 字符")

                            # 更新content到JSON
                            course['content'] = lecture_content
                            with open(course_json_path, 'w', encoding='utf-8') as f:
                                json.dump(course, f, ensure_ascii=False, indent=2)
                        except Exception as e:
                            print(f"  PDF提取失败: {e}")

            # 检查是否有足够的内容
            if not lecture_content or len(lecture_content) < 100:
                print(f"课程内容不足，无法生成描述和标签")
                return False

            # 使用LLM生成信息
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../utils'))
            from llm_generate_course_info import generate_course_info
            print(f"为课程 '{course_name}' 生成描述和标签...")
            generated_info = generate_course_info(course_name, lecture_content, num_tags=3)

            # 更新课程信息
            if generated_info.get('description') and (
                not course.get('description') or
                course.get('description') == f'课程: {course_name}'
            ):
                course['description'] = generated_info['description']

            if generated_info.get('tags') and len(generated_info.get('tags', [])) > 0:
                course['tags'] = generated_info['tags']

            # 保存回JSON
            with open(course_json_path, 'w', encoding='utf-8') as f:
                json.dump(course, f, ensure_ascii=False, indent=2)

            print(f"  生成描述: {course.get('description', '')[:60]}...")
            print(f"  生成标签: {course.get('tags', [])}")

            return True

        except Exception as e:
            print(f"增强课程信息失败: {e}")
            import traceback
            traceback.print_exc()
            return False

            # 获取课程名称和内容
            course_name = course.get('name', '')
            lecture_content = course.get('content', '')

            if not lecture_content or len(lecture_content) < 100:
                return False

            # 使用LLM生成信息
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../utils'))
            from llm_generate_course_info import generate_course_info
            generated_info = generate_course_info(course_name, lecture_content, num_tags=3)

            # 更新课程信息
            if generated_info.get('description') and (
                not course.get('description') or 
                course.get('description') == f'课程: {course_name}'
            ):
                course['description'] = generated_info['description']

            if generated_info.get('tags') and len(generated_info.get('tags', [])) > 0:
                course['tags'] = generated_info['tags']

            # 保存回JSON
            with open(course_json_path, 'w', encoding='utf-8') as f:
                json.dump(course, f, ensure_ascii=False, indent=2)

            return True

        except Exception as e:
            print(f"增强课程信息失败: {e}")
            return False

    def _auto_index_course(self, course_id: str, course_json_path: str) -> bool:
        """自动索引课程"""
        try:
            from app.services.chat_service import get_chat_service
            from app.services.data_service import DataService

            chat = get_chat_service()
            data_service = DataService()

            # 读取课程信息
            with open(course_json_path, 'r', encoding='utf-8') as f:
                course = json.load(f)

            # 检查是否需要从source_file提取内容
            content = course.get('content', '')
            if course.get('type') == 'pdf' and (not content or len(content) < 100):
                import os
                import fitz  # pymupdf

                source_file = course.get('source_file')
                if source_file:
                    # 尝试从lectures目录提取
                    lecture_path = os.path.join(Config.LECTURES_DIR, source_file)
                    if not os.path.exists(lecture_path):
                        lecture_path = os.path.join(Config.SRC_LECTURES_DIR, source_file)

                    if os.path.exists(lecture_path):
                        try:
                            print(f"为索引提取PDF文本: {source_file}")
                            doc = fitz.open(lecture_path)
                            text_list = []
                            for page in doc:
                                page_text = page.get_text()
                                text_list.append(page_text)
                            doc.close()

                            content = "\n\n".join(text_list)
                            print(f"  提取了 {len(content)} 字符")

                            # 更新content到JSON
                            course['content'] = content
                            with open(course_json_path, 'w', encoding='utf-8') as f:
                                json.dump(course, f, ensure_ascii=False, indent=2)
                        except Exception as e:
                            print(f"  PDF提取失败: {e}")

            # 检查是否已索引
            if course.get('indexed', False) and course_id in chat.course_contents:
                print(f"课程 {course_id} 已索引，跳过")
                return True

            # 尝试索引
            print(f"正在索引课程 {course_id}...")
            success = chat.index_course_from_sources(
                course_id=course_id,
                course_type=course.get('type', ''),
                text_content=content,
                source_file=course.get('source_file')
            )

            if success:
                # 更新indexed状态
                course['indexed'] = True
                with open(course_json_path, 'w', encoding='utf-8') as f:
                    json.dump(course, f, ensure_ascii=False, indent=2)

                content_length = len(chat.course_contents.get(course_id, ''))
                print(f"课程 {course_id} 已成功索引，内容长度: {content_length}")
                return True
            else:
                print(f"课程 {course_id} 索引失败")
                return False

        except Exception as e:
            print(f"自动索引课程失败: {e}")
            import traceback
            traceback.print_exc()
            return False
