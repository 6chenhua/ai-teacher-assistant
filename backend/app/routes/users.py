from flask import Blueprint, request, jsonify
from app.services.data_service import DataService

bp = Blueprint('users', __name__, url_prefix='/api/users')
data_service = DataService()

@bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    user_data = data_service.create_user(username, password)
    
    if not user_data:
        return jsonify({'error': 'Username already exists'}), 422
    
    return jsonify({
        'message': 'User created successfully',
        'user': {
            'id': user_data['id'],
            'username': user_data['username']
        }
    })

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    user_data = data_service.authenticate_user(username, password)
    
    if not user_data:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    return jsonify({
        'message': 'Login successful',
        'user': {
            'id': user_data['id'],
            'username': user_data['username'],
            'course_progress': user_data.get('course_progress', {}),
            'quiz_history': user_data.get('quiz_history', {})
        }
    })

@bp.route('/me', methods=['GET'])
def get_current_user():
    user_id = request.args.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    
    user_data = data_service.get_user(user_id)
    
    if not user_data:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'user': {
            'id': user_data['id'],
            'username': user_data['username'],
            'course_progress': user_data.get('course_progress', {}),
            'quiz_history': user_data.get('quiz_history', {})
        }
    })