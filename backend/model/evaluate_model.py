import argparse
import os
import sys

import numpy as np
from tensorflow.keras.applications.resnet50 import preprocess_input
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from tensorflow.keras.preprocessing.image import ImageDataGenerator

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEFAULT_DATASET_PATH = os.path.join(PROJECT_ROOT, 'datasets', 'Dataset')
DEFAULT_MODEL_PATH = os.path.join(PROJECT_ROOT, 'deepfake_model.h5')
IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp')


def parse_args():
    parser = argparse.ArgumentParser(
        description="Evaluate a trained deepfake detector on the test dataset."
    )
    parser.add_argument(
        "--model-path",
        default=DEFAULT_MODEL_PATH,
        help="Path to the .h5 model file to evaluate.",
    )
    parser.add_argument(
        "--dataset-path",
        default=DEFAULT_DATASET_PATH,
        help="Dataset root containing a Test folder.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size for evaluation. Default: 32.",
    )
    parser.add_argument(
        "--max-batches",
        type=int,
        default=None,
        help="Optional limit for faster evaluation.",
    )
    parser.add_argument(
        "--samples-per-class",
        type=int,
        default=None,
        help="Evaluate a balanced quick sample from each class without Keras directory workers.",
    )
    return parser.parse_args()


def safe_divide(numerator, denominator):
    return numerator / denominator if denominator else 0.0


def print_metrics(y_true, y_pred, class_names):
    fake_index = 0
    real_index = 1

    true_fake = y_true == fake_index
    true_real = y_true == real_index
    pred_fake = y_pred == fake_index
    pred_real = y_pred == real_index

    fake_as_fake = int(np.sum(true_fake & pred_fake))
    fake_as_real = int(np.sum(true_fake & pred_real))
    real_as_fake = int(np.sum(true_real & pred_fake))
    real_as_real = int(np.sum(true_real & pred_real))

    accuracy = safe_divide(int(np.sum(y_true == y_pred)), len(y_true))
    fake_precision = safe_divide(fake_as_fake, fake_as_fake + real_as_fake)
    fake_recall = safe_divide(fake_as_fake, fake_as_fake + fake_as_real)
    real_precision = safe_divide(real_as_real, real_as_real + fake_as_real)
    real_recall = safe_divide(real_as_real, real_as_real + real_as_fake)
    fake_f1 = safe_divide(2 * fake_precision * fake_recall, fake_precision + fake_recall)
    real_f1 = safe_divide(2 * real_precision * real_recall, real_precision + real_recall)
    macro_f1 = (fake_f1 + real_f1) / 2

    print("\nEvaluation Report")
    print("=" * 50)
    print(f"Samples evaluated: {len(y_true)}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro F1: {macro_f1:.4f}")
    print()
    print("Class metrics")
    print(f"{class_names[fake_index]} precision: {fake_precision:.4f}")
    print(f"{class_names[fake_index]} recall:    {fake_recall:.4f}")
    print(f"{class_names[fake_index]} F1:        {fake_f1:.4f}")
    print(f"{class_names[real_index]} precision: {real_precision:.4f}")
    print(f"{class_names[real_index]} recall:    {real_recall:.4f}")
    print(f"{class_names[real_index]} F1:        {real_f1:.4f}")
    print()
    print("Confusion matrix")
    print("Rows = actual, columns = predicted")
    print(f"             pred {class_names[fake_index]:<5} pred {class_names[real_index]:<5}")
    print(f"actual {class_names[fake_index]:<5} {fake_as_fake:<9} {fake_as_real:<9}")
    print(f"actual {class_names[real_index]:<5} {real_as_fake:<9} {real_as_real:<9}")


def list_class_images(class_path, limit):
    image_paths = [
        os.path.join(class_path, name)
        for name in sorted(os.listdir(class_path))
        if name.lower().endswith(IMAGE_EXTENSIONS)
    ]
    return image_paths[:limit] if limit else image_paths


def evaluate_balanced_sample(model, test_path, samples_per_class, batch_size):
    class_names = {0: 'Fake', 1: 'Real'}
    image_paths = []
    labels = []

    for label_index, label_name in class_names.items():
        class_path = os.path.join(test_path, label_name)
        if not os.path.isdir(class_path):
            raise FileNotFoundError(f"Class folder not found: {class_path}")

        selected_paths = list_class_images(class_path, samples_per_class)
        image_paths.extend(selected_paths)
        labels.extend([label_index] * len(selected_paths))

    predictions = []
    for start in range(0, len(image_paths), batch_size):
        batch_paths = image_paths[start:start + batch_size]
        batch = []
        for image_path in batch_paths:
            img = load_img(image_path, target_size=(224, 224))
            batch.append(img_to_array(img))
        batch_array = preprocess_input(np.asarray(batch))
        predictions.append(model.predict(batch_array, verbose=0))

    y_pred = np.argmax(np.vstack(predictions), axis=1)
    y_true = np.asarray(labels)
    print_metrics(y_true, y_pred, class_names)


def main():
    args = parse_args()
    model_path = os.path.abspath(args.model_path)
    test_path = os.path.join(os.path.abspath(args.dataset_path), 'Test')

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")
    if not os.path.isdir(test_path):
        raise FileNotFoundError(f"Test dataset folder not found: {test_path}")

    print(f"Loading model: {model_path}")
    model = load_model(model_path)

    if args.samples_per_class:
        evaluate_balanced_sample(
            model=model,
            test_path=test_path,
            samples_per_class=args.samples_per_class,
            batch_size=args.batch_size,
        )
        return

    datagen = ImageDataGenerator(preprocessing_function=preprocess_input)
    generator = datagen.flow_from_directory(
        test_path,
        target_size=(224, 224),
        batch_size=args.batch_size,
        class_mode='categorical',
        shuffle=False,
    )

    class_names = {value: key for key, value in generator.class_indices.items()}
    batches = args.max_batches or int(np.ceil(generator.samples / args.batch_size))
    predictions = model.predict(generator, steps=batches, verbose=1)

    evaluated_samples = min(len(predictions), generator.samples)
    y_pred = np.argmax(predictions, axis=1)
    y_true = generator.classes[:evaluated_samples]

    print_metrics(y_true, y_pred, class_names)


if __name__ == '__main__':
    main()
