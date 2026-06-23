# filepath: backend/routes/api.py
import os
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from model.detector import DeepfakeDetector

api_bp = Blueprint('api', __name__, url_prefix='/api')

# Initialize detector
detector = DeepfakeDetector()

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@api_bp.route('/status', methods=['GET'])
def get_status():
    """Check if model is loaded"""
    if detector.model is None:
        try:
            detector.load_trained_model()
        except:
            pass
    
    return jsonify({
        'status': 'ready' if detector.model else 'model_not_loaded',
        'message': 'Deepfake detection API is running'
    })


@api_bp.route('/predict', methods=['POST'])
def predict():
    """Predict if an image is real or fake"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        # Save the uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            # Make prediction
            result = detector.predict(filepath)
            
            # Clean up
            os.remove(filepath)
            
            return jsonify(result)
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400


@api_bp.route('/train', methods=['POST'])
def train_model():
    """Trigger model training"""
    try:
        from model.trainer import ModelTrainer
        
        trainer = ModelTrainer()
        history = trainer.train()
        
        # Reload the detector with new model
        detector.load_trained_model()
        
        return jsonify({
            'status': 'success',
            'message': 'Model trained successfully',
            'final_accuracy': float(history.history['accuracy'][-1])
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/classes', methods=['GET'])
def get_classes():
    """Get available classes"""
    return jsonify({
        'classes': detector.classes
    })
