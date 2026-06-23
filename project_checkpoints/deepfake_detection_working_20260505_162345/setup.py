"""
Quick setup script for the Deepfake Detection project.

This installs dependencies, verifies the dataset/model files, and prints the
commands needed to run the app.
"""

import os
import subprocess
import sys


IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp')
DATASET_PATH = os.path.join('datasets', 'Dataset')
MODEL_PATH = 'deepfake_model.h5'


def print_step(step, message):
    print(f"\n{'=' * 60}")
    print(f"Step {step}: {message}")
    print('=' * 60)


def count_images(path):
    return len([
        name for name in os.listdir(path)
        if name.lower().endswith(IMAGE_EXTENSIONS)
    ])


def main():
    print("\n" + "=" * 60)
    print("  Deepfake Detection - Quick Setup")
    print("=" * 60)

    print_step(1, "Installing Python Dependencies")
    print("Running: pip install -r requirements.txt")

    try:
        subprocess.check_call([
            sys.executable,
            "-m",
            "pip",
            "install",
            "-r",
            "requirements.txt",
        ])
        print("[OK] Dependencies installed successfully.")
    except subprocess.CalledProcessError:
        print("[ERROR] Could not install dependencies.")
        print("Please run manually: pip install -r requirements.txt")
        return 1

    print_step(2, "Verifying Dataset")
    missing_paths = []

    for split in ['Train', 'Test', 'Validation']:
        for label in ['Fake', 'Real']:
            path = os.path.join(DATASET_PATH, split, label)
            if os.path.exists(path):
                print(f"  {split}/{label}: {count_images(path)} images")
            else:
                missing_paths.append(path)
                print(f"  {split}/{label}: Not found")

    if missing_paths:
        print("\n[WARN] Some dataset folders are missing:")
        for path in missing_paths:
            print(f"  - {path}")
    else:
        print("[OK] Dataset folders found.")

    print_step(3, "Verifying Trained Model")
    if os.path.exists(MODEL_PATH):
        size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
        print(f"[OK] Found {MODEL_PATH} ({size_mb:.1f} MB).")
    else:
        print(f"[WARN] {MODEL_PATH} not found. Train the model before predictions.")

    print_step(4, "Run Commands")
    print(r"""
To train the model:
    venv\Scripts\python.exe backend/model/trainer.py

To run the backend:
    venv\Scripts\python.exe backend/app.py

Then open http://localhost:5000 in your browser.
""")

    print("Setup complete.")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
