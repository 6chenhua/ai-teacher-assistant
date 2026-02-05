from flask import Blueprint, request, jsonify
from app.services.data_service import DataService
from app.services.chat_service import get_chat_service

bp = Blueprint('courses', __name__, url_prefix='/api/courses')
data_service = DataService()
_cached_chat_service = None

def get_chat_service_for_requests():
    """获取ChatService单例（使用缓存避免重复初始化）"""
    global _cached_chat_service
    if _cached_chat_service is None:
        _cached_chat_service = get_chat_service()
    return _cached_chat_service

@bp.route('', methods=['GET'])
def get_courses():
    courses = data_service.get_courses()
    return jsonify({'courses': courses})

@bp.route('/<course_id>', methods=['GET'])
def get_course_detail(course_id):
    course_detail = data_service.get_course_detail(course_id)
    if not course_detail:
        return jsonify({'error': 'Course not found'}), 404

    chat = get_chat_service_for_requests()
    
    if course_id not in chat.course_contents:
        try:
            success = chat.index_course_from_sources(
                course_id=course_id,
                course_type=course_detail.get('type', ''),
                text_content=course_detail.get('content'),
                source_file=course_detail.get('source_file')
            )
            if success:
                data_service.update_course_indexed_status(course_id, True)
                print(f"课程 {course_id} 索引完成，内容长度: {len(chat.course_contents.get(course_id, ''))}")
        except Exception as e:
            print(f"课程 {course_id} 索引失败: {e}")

    return jsonify({'course': course_detail})

@bp.route('/<course_id>/progress', methods=['GET', 'POST'])
def get_course_progress(course_id):
    data = request.get_json() if request.method == 'POST' else {}
    user_id = data.get('user_id') or request.args.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    
    user_data = data_service.get_user(user_id)
    
    if not user_data:
        return jsonify({'error': 'User not found'}), 404
    
    progress = user_data.get('course_progress', {}).get(course_id, {})
    quiz_result = user_data.get('quiz_history', {}).get(course_id, {})
    
    return jsonify({
        'progress': progress,
        'quiz_result': quiz_result
    })

@bp.route('/<course_id>/index', methods=['POST'])
def index_course(course_id):
    course_detail = data_service.get_course_detail(course_id)
    if not course_detail:
        return jsonify({'error': 'Course not found'}), 404
    
    try:
        chat = get_chat_service_for_requests()
        chat.index_course_content(course_id, course_detail.get('content', ''))
        return jsonify({'message': 'Course indexed successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500