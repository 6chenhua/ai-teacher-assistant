from app import create_app
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../scripts'))
from init_index import initialize_course_indices

app = create_app()

if __name__ == '__main__':
    initialize_course_indices()
    app.run(debug=True, host='0.0.0.0', port=5050)