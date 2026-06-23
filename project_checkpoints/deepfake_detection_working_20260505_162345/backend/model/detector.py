# filepath: backend/model/detector.py
import os
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.applications.resnet50 import preprocess_input
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEFAULT_MODEL_PATH = os.path.join(PROJECT_ROOT, 'deepfake_model.h5')


class DeepfakeDetector:
    def __init__(self, model_path=None, img_size=(224, 224)):
        self.img_size = img_size
        self.model = None
        self.model_path = os.path.abspath(model_path or DEFAULT_MODEL_PATH)
        self.classes = ['Fake', 'Real']
        
    def build_model(self):
        """Build a CNN model using transfer learning from ResNet50"""
        # Load pre-trained ResNet50
        base_model = ResNet50(
            weights='imagenet',
            include_top=False,
            input_shape=(224, 224, 3)
        )
        
        # Freeze base model layers
        for layer in base_model.layers:
            layer.trainable = False
        
        # Add custom classification layers
        x = base_model.output
        x = GlobalAveragePooling2D()(x)
        x = Dense(512, activation='relu')(x)
        x = Dropout(0.5)(x)
        x = Dense(256, activation='relu')(x)
        x = Dropout(0.3)(x)
        predictions = Dense(2, activation='softmax')(x)
        
        self.model = Model(inputs=base_model.input, outputs=predictions)
        self.model.compile(
            optimizer=Adam(learning_rate=0.0001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return self.model
    
    def load_trained_model(self, model_path=None):
        """Load a pre-trained model"""
        path = model_path or self.model_path
        if os.path.exists(path):
            self.model = load_model(path)
            print(f"Model loaded from {path}")
        else:
            print("No pre-trained model found. Building new model...")
            self.build_model()
    
    def preprocess_image(self, image_path):
        """Preprocess image for prediction"""
        img = load_img(image_path, target_size=self.img_size)
        img_array = img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        return preprocess_input(img_array)
    
    def predict(self, image_path):
        """Predict if image is real or fake"""
        if self.model is None:
            self.load_trained_model()
        
        img_array = self.preprocess_image(image_path)
        predictions = self.model.predict(img_array, verbose=0)
        
        fake_prob = float(predictions[0][0])
        real_prob = float(predictions[0][1])
        
        result = {
            'prediction': 'Fake' if fake_prob > real_prob else 'Real',
            'confidence': max(fake_prob, real_prob) * 100,
            'fake_probability': fake_prob * 100,
            'real_probability': real_prob * 100
        }
        
        return result
    
    def save_model(self, model_path=None):
        """Save the trained model"""
        path = model_path or self.model_path
        if self.model:
            self.model.save(path)
            print(f"Model saved to {path}")
    
    def get_model_summary(self):
        """Get model summary"""
        if self.model:
            return str(self.model.summary())
        return "No model loaded"
