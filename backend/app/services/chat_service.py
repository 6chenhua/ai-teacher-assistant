import os
import json
from openai import OpenAI
from config import Config

# 全局单例
_chat_service_instance = None

def get_chat_service():
    '''
    获取ChatService单例实例
    '''
    global _chat_service_instance
    if _chat_service_instance is None:
        _chat_service_instance = ChatService()
    return _chat_service_instance

class ChatService:
    def __init__(self):
        self.client = OpenAI(
            api_key=Config.OPENAI_API_KEY,
            base_url=Config.OPENAI_BASE_URL
        )
        self.course_contents = {}
    
    def index_course_content(self, course_id: str, content: str):
        self.course_contents[course_id] = content
    
    def index_course_from_sources(self, course_id: str, course_type: str, 
                                  text_content: str = None, source_file: str = None):
        content_to_index = text_content
        
        if course_type == 'pdf' and source_file:
            try:
                file_path = os.path.join(Config.SRC_LECTURES_DIR, source_file)
                content_to_index = self._extract_text_from_pdf(file_path)
            except Exception as e:
                print(f"Error extracting text from PDF: {e}")
                content_to_index = ""
        
        if content_to_index:
            self.course_contents[course_id] = content_to_index
            return True
        return False
    
    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        import warnings
        warnings.filterwarnings('ignore')
        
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
                print("Warning: PDF parsing not available")
                return ""
        except Exception as e:
            print(f"PDF extraction failed: {e}")
            return ""
        finally:
            warnings.filterwarnings('default')
    
    def chat(self, course_id: str, question: str) -> str:
        context = self.course_contents.get(course_id, "课程内容尚未索引，暂时无法检索相关知识点。")
        
        prompt = f"""你是一个AI教学助手，负责帮助学生理解课程内容。

课程内容参考：
{context[:5000]}

学生问题：{question}

请根据课程内容回答学生的问题，如果课程内容中没有相关信息，请告知学生相关知识点不在当前课程范围内。

回答要求：
1. 准确理解问题
2. 基于课程内容提供答案
3. 解释清晰易懂
4. 如果问题涉及代码，请提供代码示例"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是一个专业的AI教学助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"抱歉，AI助手暂时不可用。错误信息：{str(e)}"
    
    def generate_questions(self, course_id: str, num_questions: int = 5) -> list:
        content = self.course_contents.get(course_id, "")
        
        prompt = f"""作为课程出题老师，请根据以下课程内容，生成{num_questions}道选择题。

课程内容：
{content[:5000]}

要求：
1. 每道题包含：题目、4个选项、正确答案、解析
2. 题目难度中等，覆盖课程重要知识点
3. 选项设计要有迷惑性
4. 解析要详细说明正确答案的理由

请以JSON格式返回，格式如下：
[
    {{
        "id": "q1",
        "question": "题目内容",
        "options": ["选项A", "选项B", "选项C", "选项D"],
        "correct_answer": 0,
        "explanation": "解析内容"
    }}
]"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是一个专业的课程出题老师。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8
            )
            result = json.loads(response.choices[0].message.content)
            return result if isinstance(result, list) else []
        except:
            return []
    
    def recommend_study_points(self, course_id: str, wrong_questions: list) -> str:
        content = self.course_contents.get(course_id, "")
        
        prompt = f"""作为教学顾问，请根据学生做错的题目，推荐需要重点复习的知识点。

错题：
{json.dumps(wrong_questions, ensure_ascii=False)}

课程相关内容：
{content[:5000]}

请以列表形式返回需要复习的知识点，每个知识点包含：
1. 知识点名称
2. 说明（为什么需要复习）
3. 建议的学习方法

格式要求清晰、条理清楚。"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是一位经验丰富的教学顾问。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"抱歉，AI_recommendations 暂时不可用"