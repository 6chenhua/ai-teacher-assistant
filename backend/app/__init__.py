from flask import Flask
from flask_cors import CORS
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    from app.routes import courses, questions, users, chat, files, upload
    app.register_blueprint(courses.bp)
    app.register_blueprint(questions.bp)
    app.register_blueprint(users.bp)
    app.register_blueprint(chat.bp)
    app.register_blueprint(files.bp)
    app.register_blueprint(upload.bp)
    
    return app