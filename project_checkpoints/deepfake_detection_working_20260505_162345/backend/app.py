# filepath: backend/app.py
"""
Deepfake Detection Backend
Flask application for deepfake image detection
"""

import os
import sys
from flask import Flask, send_from_directory
from flask_cors import CORS

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from routes.api import api_bp

# Create Flask app
app = Flask(__name__, static_folder='../frontend')
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'deepfake-detection-secret-key-2024'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Register blueprints
app.register_blueprint(api_bp)


@app.route('/')
def index():
    """Serve the main frontend page"""
    return send_from_directory('../frontend', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    if path.startswith('api/'):
        return 404
    return send_from_directory('../frontend', path)


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return {'error': 'Not found'}, 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return {'error': 'Internal server error'}, 500


def main():
    """Run the Flask application"""
    print("=" * 60)
    print("  Deepfake Detection System - Backend")
    print("=" * 60)
    print("\nStarting server...")
    print("API endpoints:")
    print("  - POST /api/predict  : Predict if image is real or fake")
    print("  - GET  /api/status   : Check API status")
    print("  - POST /api/train    : Train the model")
    print("  - GET  /api/classes  : Get available classes")
    print("\nFrontend: http://localhost:5000")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)


if __name__ == '__main__':
    main()