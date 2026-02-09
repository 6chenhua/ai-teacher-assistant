from flask import Blueprint, request, jsonify, Response, stream_with_context
from app.services.chat_service import get_chat_service

bp = Blueprint('chat', __name__, url_prefix='/api/chat')

@bp.route('/<course_id>', methods=['POST'])
def chat_with_course(course_id):
    data = request.get_json()
    message = data.get('message')

    if not message:
        return jsonify({'error': 'Message is required'}), 400

    try:
        chat_service = get_chat_service()
        response = chat_service.chat(course_id, message)
        return jsonify({
            'response': response
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<course_id>/stream', methods=['POST'])
def chat_stream(course_id):
    data = request.get_json()
    message = data.get('message')

    if not message:
        return jsonify({'error': 'Message is required'}), 400

    try:
        chat_service = get_chat_service()

        def generate():
            for chunk in chat_service.chat_stream(course_id, message):
                # 将换行符替换为占位符，避免与SSE协议的\n\n冲突
                processed_chunk = chunk.replace('\n', '<|newline|>')
                yield f"data: {processed_chunk}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'X-Accel-Buffering': 'no',
                'Connection': 'keep-alive'
            }
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500