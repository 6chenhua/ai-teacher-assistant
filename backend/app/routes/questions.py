from flask import Blueprint, request, jsonify, Response, stream_with_context
from app.services.data_service import DataService
from app.services.chat_service import get_chat_service
from config import Config
import random

bp = Blueprint('questions', __name__, url_prefix='/api/questions')
data_service = DataService()
_chat_service = None

def get_chat_service_for_requests():
    global _chat_service
    if _chat_service is None:
        _chat_service = get_chat_service()
    return _chat_service

@bp.route('/<course_id>', methods=['GET', 'POST'])
def get_questions(course_id):
    data = request.get_json() if request.method == 'POST' else {}
    user_id = data.get('user_id') or request.args.get('user_id')

    existing_questions = data_service.get_questions_for_course(course_id)
    num_existing = len(existing_questions)

    total_questions = 10
    num_auto_gen = min(int(total_questions * Config.AUTO_GEN_QUESTION_RATIO), total_questions - num_existing)
    num_from_file = total_questions - num_auto_gen

    questions = []
    if num_from_file > 0:
        questions.extend(existing_questions[:num_from_file])

    if num_auto_gen > 0:
        try:
            chat_svc = get_chat_service_for_requests()
            generated = chat_svc.generate_questions(course_id, num_auto_gen)
            questions.extend(generated)
        except Exception as e:
            print(f"Error generating questions: {e}")

    random.shuffle(questions)

    return jsonify({
        'questions': questions[:total_questions]
    })

@bp.route('/<course_id>/submit', methods=['POST'])
def submit_answers(course_id):
    data = request.get_json()
    user_id = data.get('user_id')
    answers = data.get('answers', {})

    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400

    course_questions = data_service.get_questions_for_course(course_id)

    correct_count = 0
    wrong_questions = []

    for q in course_questions:
        q_id = q.get('id')
        user_answer = answers.get(q_id)
        correct_answer = q.get('correct_answer')

        if user_answer == correct_answer:
            correct_count += 1
        else:
            if user_answer is not None:
                wrong_questions.append(q)

    total = len([q_id for q_id in answers.keys()])
    score = (correct_count / total * 100) if total > 0 else 0
    passed = score >= Config.PASSING_SCORE

    quiz_result = {
        'total': total,
        'correct': correct_count,
        'wrong': total - correct_count,
        'score': round(score, 2),
        'passed': passed
    }

    data_service.save_quiz_result(user_id, course_id, quiz_result)
    data_service.save_wrong_questions(user_id, course_id, wrong_questions)

    data_service.update_user_progress(user_id, course_id, {
        'completed': passed,
        'score': score,
        'last_attempt': quiz_result
    })

    return jsonify({
        'result': quiz_result,
        'wrong_questions': wrong_questions
    })

@bp.route('/<course_id>/recommendations', methods=['GET', 'POST'])
def get_recommendations(course_id):
    data = request.get_json() if request.method == 'POST' else {}
    user_id = data.get('user_id') or request.args.get('user_id')

    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400

    user_data = data_service.get_user(user_id)

    if not user_data:
        return jsonify({'error': 'User not found'}), 404

    wrong_questions = user_data.get('wrong_questions', {}).get(course_id, [])

    try:
        chat_svc = get_chat_service_for_requests()
        if wrong_questions:
            recommendations = chat_svc.recommend_study_points(course_id, wrong_questions)
        else:
            recommendations = "恭喜您！您答对了所有题目，掌握情况非常好。建议您继续保持，并尝试挑战更高难度的内容。"
        return jsonify({'recommendations': recommendations})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<course_id>/recommendations/stream', methods=['POST'])
def get_recommendations_stream(course_id):
    data = request.get_json()
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400

    user_data = data_service.get_user(user_id)

    if not user_data:
        return jsonify({'error': 'User not found'}), 404

    wrong_questions = user_data.get('wrong_questions', {}).get(course_id, [])

    try:
        chat_svc = get_chat_service_for_requests()

        def generate():
            if wrong_questions:
                for chunk in chat_svc.recommend_study_points_stream(course_id, wrong_questions):
                    # 将换行符替换为占位符，避免与SSE协议的\n\n冲突
                    processed_chunk = chunk.replace('\n', '<|newline|>')
                    yield f"data: {processed_chunk}\n\n"
            else:
                message = "恭喜您！您答对了所有题目，掌握情况非常好。建议您继续保持，并尝试挑战更高难度的内容。"
                for char in message:
                    processed_char = char.replace('\n', '<|newline|>')
                    yield f"data: {processed_char}\n\n"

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