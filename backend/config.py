import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',')
    
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    LECTURES_DIR = os.path.join(DATA_DIR, 'lectures')
    QUESTIONS_DIR = os.path.join(DATA_DIR, 'questions')
    USERS_DIR = os.path.join(DATA_DIR, 'users')
    
    SRC_DIR = os.path.join(DATA_DIR, 'src')
    SRC_LECTURES_DIR = os.path.join(SRC_DIR, 'lectures')
    SRC_QUESTIONS_DIR = os.path.join(SRC_DIR, 'questions')
    
    PASSING_SCORE = 90
    AUTO_GEN_QUESTION_RATIO = 0.3