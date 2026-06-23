# filepath: backend/model/trainer.py
import argparse
import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.applications.resnet50 import preprocess_input
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
import sys
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LOCAL_DATASET_PATH = os.path.join(PROJECT_ROOT, 'datasets', 'Dataset')
DEFAULT_MODEL_PATH = os.path.join(PROJECT_ROOT, 'deepfake_model.h5')
KAGGLE_DATASET = "manjilkarki/deepfake-and-real-images"
KAGGLE_CACHE_PATH = os.path.join(
    os.path.expanduser("~"),
    ".cache",
    "kagglehub",
    "datasets",
    "manjilkarki",
    "deepfake-and-real-images",
)


def ensure_scipy_available():
    """Keras image affine augmentation requires SciPy at training time."""
    try:
        import scipy  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "SciPy is required for the ImageDataGenerator augmentation settings "
            "(rotation, shift, shear, and zoom). Run this script with the project "
            "virtual environment, or install dependencies with: "
            "python -m pip install -r requirements.txt"
        ) from exc


def download_kaggle_dataset():
    """Download the Kaggle dataset through KaggleHub and return its local path."""
    try:
        import kagglehub
    except ImportError as exc:
        raise RuntimeError(
            "kagglehub is required to download the dataset automatically. "
            "Install dependencies with: python -m pip install -r requirements.txt"
        ) from exc

    path = kagglehub.dataset_download(KAGGLE_DATASET)
    print("Path to dataset files:", path)
    return path


def find_dataset_root(dataset_path):
    """Find the folder that contains Train, Validation, and Test directories."""
    required_dirs = ("Train", "Validation", "Test")

    if all(os.path.isdir(os.path.join(dataset_path, name)) for name in required_dirs):
        return dataset_path

    for root, dirs, _ in os.walk(dataset_path):
        if all(name in dirs for name in required_dirs):
            return root

    raise FileNotFoundError(
        "Could not find dataset folders named Train, Validation, and Test under: "
        f"{dataset_path}"
    )


def find_cached_kaggle_dataset():
    """Return the newest extracted KaggleHub dataset cache, if present."""
    versions_path = os.path.join(KAGGLE_CACHE_PATH, "versions")
    if not os.path.isdir(versions_path):
        return None

    version_dirs = [
        os.path.join(versions_path, name)
        for name in os.listdir(versions_path)
        if os.path.isdir(os.path.join(versions_path, name))
    ]

    for path in sorted(version_dirs, reverse=True):
        try:
            return find_dataset_root(path)
        except FileNotFoundError:
            continue

    return None


class ModelTrainer:
    def __init__(self, dataset_path=None, img_size=(224, 224)):
        self.dataset_path = self.resolve_dataset_path(dataset_path)
        self.img_size = img_size
        self.batch_size = 32
        self.epochs = 20
        self.model = None

    def resolve_dataset_path(self, dataset_path):
        """Use explicit/local/cached data first, otherwise download from KaggleHub."""
        if dataset_path and os.path.isdir(dataset_path):
            return find_dataset_root(dataset_path)

        if os.path.isdir(LOCAL_DATASET_PATH):
            print("Using local dataset:", LOCAL_DATASET_PATH)
            return find_dataset_root(LOCAL_DATASET_PATH)

        cached_dataset_path = find_cached_kaggle_dataset()
        if cached_dataset_path:
            print("Using cached Kaggle dataset:", cached_dataset_path)
            return cached_dataset_path

        return find_dataset_root(download_kaggle_dataset())
        
    def create_data_generators(self, validation_shuffle=False):
        """Create training and validation data generators"""
        ensure_scipy_available()
        print(f"Using dataset path: {self.dataset_path}")
        
        # Training data with augmentation
        train_datagen = ImageDataGenerator(
            preprocessing_function=preprocess_input,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest'
        )
        
        # Validation data without augmentation
        val_datagen = ImageDataGenerator(preprocessing_function=preprocess_input)
        
        # Training generator
        train_generator = train_datagen.flow_from_directory(
            os.path.join(self.dataset_path, 'Train'),
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            shuffle=True
        )
        
        # Validation generator
        validation_generator = val_datagen.flow_from_directory(
            os.path.join(self.dataset_path, 'Validation'),
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            shuffle=validation_shuffle
        )
        
        print(f"Training classes: {train_generator.class_indices}")
        print(f"Training samples: {train_generator.samples}")
        print(f"Validation samples: {validation_generator.samples}")
        
        return train_generator, validation_generator
    
    def build_model(self):
        """Build the CNN model using transfer learning"""
        print("Building model...")
        
        # Load pre-trained ResNet50
        base_model = ResNet50(
            weights='imagenet',
            include_top=False,
            input_shape=(224, 224, 3)
        )
        
        # Freeze base model layers initially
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
        
        print("Model built successfully!")
        return self.model
    
    def train(self, model_save_path=None, steps_per_epoch=None, validation_steps=None):
        """Train the model"""
        model_save_path = os.path.abspath(model_save_path or DEFAULT_MODEL_PATH)
        print("=" * 50)
        print("Starting Deepfake Detection Model Training")
        print("=" * 50)
        
        # Create data generators
        validation_shuffle = validation_steps is not None
        if validation_steps is not None:
            print(
                "Using shuffled validation batches because validation_steps is "
                "limited. Full evaluation still uses shuffle=False."
            )

        train_generator, validation_generator = self.create_data_generators(
            validation_shuffle=validation_shuffle
        )
        
        # Build model
        self.build_model()
        
        # Callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_accuracy',
                patience=5,
                restore_best_weights=True,
                verbose=1
            ),
            ModelCheckpoint(
                model_save_path,
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=3,
                verbose=1
            )
        ]
        
        # Train the model
        print("\nTraining started...")
        history = self.model.fit(
            train_generator,
            steps_per_epoch=steps_per_epoch,
            epochs=self.epochs,
            validation_data=validation_generator,
            validation_steps=validation_steps,
            callbacks=callbacks,
            verbose=1
        )
        
        # Print final results
        print("\n" + "=" * 50)
        print("Training Complete!")
        print("=" * 50)
        print(f"Best validation accuracy: {max(history.history['val_accuracy']):.4f}")
        print(f"Model saved to: {model_save_path}")
        
        return history
    
    def evaluate_test_data(self, model_path=None):
        """Evaluate model on test data"""
        from tensorflow.keras.models import load_model

        model_path = os.path.abspath(model_path or DEFAULT_MODEL_PATH)
        print("\nEvaluating on test data...")
        
        # Load trained model
        self.model = load_model(model_path)
        
        # Test data generator
        test_datagen = ImageDataGenerator(preprocessing_function=preprocess_input)
        test_generator = test_datagen.flow_from_directory(
            os.path.join(self.dataset_path, 'Test'),
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            shuffle=False
        )
        
        # Evaluate
        results = self.model.evaluate(test_generator, verbose=1)
        
        print(f"\nTest Loss: {results[0]:.4f}")
        print(f"Test Accuracy: {results[1]:.4f}")
        
        return results


def parse_args():
    parser = argparse.ArgumentParser(
        description="Train the deepfake detection model."
    )
    parser.add_argument(
        "--dataset-path",
        default=None,
        help="Dataset root containing Train, Validation, and Test folders.",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=20,
        help="Number of training epochs. Default: 20.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size for data generators. Default: 32.",
    )
    parser.add_argument(
        "--model-path",
        default=DEFAULT_MODEL_PATH,
        help="Where to save the best trained model.",
    )
    parser.add_argument(
        "--steps-per-epoch",
        type=int,
        default=None,
        help="Limit training batches per epoch. Useful for quick CPU smoke tests.",
    )
    parser.add_argument(
        "--validation-steps",
        type=int,
        default=None,
        help="Limit validation batches per epoch. Useful for quick CPU smoke tests.",
    )
    parser.add_argument(
        "--skip-test",
        action="store_true",
        help="Skip final test-set evaluation.",
    )
    return parser.parse_args()


def main():
    """Main training function"""
    args = parse_args()

    trainer = ModelTrainer(
        dataset_path=args.dataset_path,
        img_size=(224, 224)
    )
    trainer.epochs = args.epochs
    trainer.batch_size = args.batch_size
    
    # Train the model
    history = trainer.train(
        model_save_path=args.model_path,
        steps_per_epoch=args.steps_per_epoch,
        validation_steps=args.validation_steps,
    )
    
    # Evaluate on test data
    if not args.skip_test:
        try:
            trainer.evaluate_test_data(model_path=args.model_path)
        except Exception as e:
            print(f"Could not evaluate test data: {e}")


if __name__ == '__main__':
    main()
