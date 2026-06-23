# Deepfake Detection System

A deepfake face detection project that predicts whether a face image is Real or Fake. The project includes a trained TensorFlow/Keras model, Flask backend API, classic HTML frontend, and a modern Streamlit app with image upload and webcam capture.

## Current Status

- Project setup is complete.
- Final app model is available as `deepfake_model.h5`.
- Streamlit frontend is working.
- Flask backend is working.
- Model evaluation completed on a balanced test sample.
- Word project report is available as `Deepfake_Detection_Project_Report.docx`.

## Model Result

The selected v3 model was evaluated on 200 balanced test images.

| Metric | Result |
| --- | --- |
| Accuracy | 83.50% |
| Macro F1-score | 83.41% |
| Fake F1-score | 84.65% |
| Real F1-score | 82.16% |

## Features

- Upload image and predict Real/Fake.
- Live webcam capture using Streamlit.
- Face detection preview using OpenCV Haarcascade.
- Confidence score with Fake and Real probabilities.
- Clean Streamlit interface with tabs, sidebar, result cards, and reset button.
- Flask API support for prediction.
- Training and evaluation scripts included.

## Project Structure

```text
deepfake-detection/
|-- app.py                              # Main Streamlit app
|-- streamlit_app.py                    # Simple Streamlit prototype
|-- deepfake_model.h5                   # Final selected app model
|-- Deepfake_Detection_Project_Report.docx
|-- requirements.txt
|-- README.md
|-- setup.py
|-- backend/
|   |-- app.py                          # Flask backend application
|   |-- model/
|   |   |-- detector.py                  # Model loading and prediction logic
|   |   |-- trainer.py                   # Training script
|   |   |-- evaluate_model.py            # Evaluation script
|   |-- routes/
|   |   |-- api.py                       # Flask API routes
|   |-- utils/
|-- frontend/
|   |-- index.html                      # Flask-served HTML frontend
|   |-- css/style.css
|   |-- js/app.js
|-- datasets/Dataset/
|   |-- Train/Fake
|   |-- Train/Real
|   |-- Validation/Fake
|   |-- Validation/Real
|   |-- Test/Fake
|   |-- Test/Real
|-- models/
|   |-- deepfake_model_v3.h5
|-- project_checkpoints/
```

## Setup

Create and activate the virtual environment:

```powershell
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run Streamlit App

Use this for the final user interface:

```powershell
venv\Scripts\streamlit.exe run app.py
```

Then open:

```text
http://localhost:8501
```

## Run Flask Backend

Use this if you want to run the Flask backend and classic frontend:

```powershell
venv\Scripts\python.exe backend/app.py
```

Then open:

```text
http://localhost:5000
```

## API Endpoints

| Endpoint | Method | Description |
| --- | --- | --- |
| `/api/status` | GET | Check API and model status |
| `/api/predict` | POST | Upload image and get Real/Fake prediction |
| `/api/classes` | GET | Get class labels |
| `/api/train` | POST | Trigger model training |

## Train Model

Train a model using the dataset:

```powershell
venv\Scripts\python.exe backend/model/trainer.py
```

CPU-friendly versioned training command:

```powershell
venv\Scripts\python.exe backend/model/trainer.py --epochs 5 --steps-per-epoch 1000 --validation-steps 300 --model-path models\deepfake_model_v3.h5 --skip-test
```

## Evaluate Model

Evaluate a saved model on a balanced sample:

```powershell
venv\Scripts\python.exe backend/model/evaluate_model.py --model-path models\deepfake_model_v3.h5 --samples-per-class 100
```

## How Prediction Works

1. User uploads or captures a face image.
2. The app detects a face for preview.
3. The image is resized to 224 x 224.
4. The trained model predicts Fake and Real probabilities.
5. The app displays Real, Fake, or Uncertain with confidence score.

## Tech Stack

- Python
- TensorFlow / Keras
- ResNet50 transfer learning
- OpenCV
- Streamlit
- Flask
- HTML, CSS, JavaScript

## Notes

- `deepfake_model.h5` is the model used by the app.
- `models/deepfake_model_v3.h5` is the selected trained version.
- Full training is slow on CPU because no GPU was detected during development.
- The model is suitable for project demonstration, but deepfake detection is not perfect and should not be used as final evidence in high-stakes cases.

## Project Backup

A working checkpoint was saved in:

```text
project_checkpoints/
```
