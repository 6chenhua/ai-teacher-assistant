import os
from flask import Blueprint, send_from_directory, jsonify, request
from app.services.file_service import FileService

bp = Blueprint('files', __name__, url_prefix='/api/files')
file_service = FileService()

@bp.route('/<file_type>/<filename>')
def download_file(file_type, filename):
    if file_type not in ['lecture', 'question']:
        return jsonify({'error': '无效的文件类型'}), 400

    file_path = file_service.get_file_path(file_type, filename)

    if not os.path.exists(file_path):
        return jsonify({'error': '文件不存在'}), 404

    return send_from_directory(
        os.path.dirname(file_path),
        os.path.basename(file_path),
        as_attachment=True
    )

@bp.route('/list/<file_type>')
def list_files(file_type):
    if file_type not in ['lecture', 'question']:
        return jsonify({'error': '无效的文件类型'}), 400

    files = file_service.list_files(file_type)
    return jsonify({'files': files})

@bp.route('/info/<file_type>/<filename>')
def get_file_info(file_type, filename):
    if file_type not in ['lecture', 'question']:
        return jsonify({'error': '无效的文件类型'}), 400

    if not file_service.file_exists(file_type, filename):
        return jsonify({'error': '文件不存在'}), 404

    file_path = file_service.get_file_path(file_type, filename)
    info = {
        'filename': filename,
        'size': os.path.getsize(file_path),
        'type': file_service.get_file_type(os.path.splitext(filename)[1]),
        'path': file_path
    }

    return jsonify({'file': info})