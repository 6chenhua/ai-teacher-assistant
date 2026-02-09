from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from app.services.upload_service import UploadService
import os

bp = Blueprint('upload', __name__, url_prefix='/api/upload')

upload_service = UploadService()

@bp.route('/course', methods=['POST'])
def upload_course():
    """上传课程文件"""

    try:
        # 获取讲义文件
        lecture_file = request.files.get('lecture_file')
        if not lecture_file:
            return jsonify({'error': '请选择讲义文件'}), 400
        
        # 获取题目文件（可选）
        question_file = request.files.get('question_file')

        # 获取课程信息（可选）
        course_name = request.form.get('course_name')
        course_description = request.form.get('course_description')
        course_tags = request.form.get('course_tags')

        course_info = None
        if course_name:
            course_info = {
                'name': course_name,
                'description': course_description or '',
                'tags': course_tags.split(',') if course_tags else []
            }

        # 上传课程
        result = upload_service.upload_course(
            lecture_file=lecture_file,
            question_file=question_file,
            course_info=course_info
        )

        if result['success']:
            return jsonify({
                'message': '课程上传成功',
                'course_id': result['course_id'],
                'lecture_file': result['lecture_result']['file_path'],
                'question_file': result.get('question_result', {}).get('file_path', None) if result.get('question_result') else None
            }), 200
        else:
            return jsonify({
                'error': result['error']
            }), 400
    except Exception as e:
        return jsonify({'error': f'上传失败：{str(e)}'}), 500

@bp.route('/validate', methods=['POST'])
def validate_file():
    """验证文件类型和大小"""

    file = request.files.get('file')
    if not file:
        return jsonify({'error': '文件不能为空'}), 400

    if not file.filename:
        return jsonify({'error': '文件名不能为空'}), 400

    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[1].lower()

    if ext not in upload_service.allowed_extensions:
        return jsonify({
            'valid': False,
            'error': f'不支持的文件格式: .{ext}'
        }), 200

    # 检查文件大小（最大50MB）
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)

    if size > 50 * 1024 * 1024:
        return jsonify({
            'valid': False,
            'error': '文件大小超过50MB'
        }), 200

    return jsonify({
        'valid': True,
        'filename': filename,
        'size': size,
        'type': ext
    }), 200
