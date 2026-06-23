# filepath: backend/utils/helpers.py
import os
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_image_path(folder, filename):
    """Get full path for an image"""
    return os.path.join(folder, secure_filename(filename))

def get_dataset_info(dataset_path):
    """Get information about the dataset"""
    info = {}
    
    for split in ['Train', 'Test', 'Validation']:
        split_path = os.path.join(dataset_path, split)
        if os.path.exists(split_path):
            for label in ['Fake', 'Real']:
                label_path = os.path.join(split_path, label)
                if os.path.exists(label_path):
                    count = len([f for f in os.listdir(label_path) 
                                if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'))])
                    info[f'{split}_{label}'] = count
    
    return info