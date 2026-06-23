# Deepfake Detection Project

## Project Structure
```
deepfake-detection/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── model/
│   │   ├── __init__.py
│   │   ├── detector.py     # Detection model
│   │   └── trainer.py      # Training script
│   ├── routes/
│   │   ├── __init__.py
│   │   └── api.py          # API routes
│   └── utils/
│       ├── __init__.py
│       └── helpers.py      # Utility functions
├── frontend/
│   ├── index.html          # Main HTML page
│   ├── css/
│   │   └── style.css       # Styles
│   └── js/
│       └── app.js          # Frontend logic
├── datasets/
│   └── Dataset/
│       ├── Test/
│       │   ├── Fake/
│       │   └── Real/
│       ├── Train/
│       │   ├── Fake/
│       │   └── Real/
│       └── Validation/
│           ├── Fake/
│           └── Real/
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

## Setup Instructions

1. Install dependencies:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Train the model:
```bash
venv\Scripts\python.exe backend/model/trainer.py
```
The trainer uses the downloaded dataset at `datasets/Dataset` by default:
`Train/Fake`, `Train/Real`, `Validation/Fake`, `Validation/Real`,
`Test/Fake`, and `Test/Real`. If that folder is missing, it falls back to the
cached/downloaded Kaggle dataset.

For a CPU-friendly experiment, train a versioned model instead of overwriting
the app model:
```bash
venv\Scripts\python.exe backend/model/trainer.py --epochs 5 --steps-per-epoch 1000 --validation-steps 300 --model-path models\deepfake_model_v3.h5 --skip-test
```

Evaluate a saved model on a balanced quick sample:
```bash
venv\Scripts\python.exe backend/model/evaluate_model.py --model-path models\deepfake_model_v3.h5 --samples-per-class 100
```

3. Run the backend:
```bash
venv\Scripts\python.exe backend/app.py
```

4. Run the Streamlit frontend:
```bash
venv\Scripts\streamlit.exe run app.py
```

5. Open Flask frontend:
```bash
# Open frontend/index.html in browser
```

## API Endpoints

- `POST /api/predict` - Predict if image is real or fake
- `GET /api/status` - Check model status
- `POST /api/train` - Trigger model training

## Tech Stack

- Backend: Flask
- Frontend: HTML5, CSS3, JavaScript
- ML: TensorFlow/Keras, OpenCV
- Model: Custom CNN with transfer learning
