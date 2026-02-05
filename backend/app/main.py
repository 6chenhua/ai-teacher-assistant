from app import create_app
from init_index import initialize_course_indices

app = create_app()

if __name__ == '__main__':
    initialize_course_indices()
    app.run(debug=True, host='0.0.0.0', port=5050)