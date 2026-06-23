import os
from io import BytesIO

import cv2
import numpy as np
import streamlit as st
from PIL import Image
from tensorflow.keras.applications.resnet50 import preprocess_input
from tensorflow.keras.models import load_model as keras_load_model


PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
MODEL_PATH = os.path.join(PROJECT_ROOT, "deepfake_model.h5")
IMAGE_SIZE = (224, 224)
CONFIDENCE_THRESHOLD = 60.0
CLASS_NAMES = ["FAKE", "REAL"]


st.set_page_config(
    page_title="Deepfake Detection System",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded",
)


def inject_css():
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(37, 99, 235, 0.16), transparent 36%),
                radial-gradient(circle at bottom right, rgba(20, 184, 166, 0.18), transparent 34%),
                linear-gradient(135deg, #f8fbff 0%, #edf7f5 48%, #fffaf0 100%);
        }

        .main .block-container {
            max-width: 980px;
            padding-top: 2.4rem;
            padding-bottom: 2.5rem;
        }

        .hero-card {
            padding: 2rem 2.1rem;
            border-radius: 28px;
            background: rgba(255, 255, 255, 0.82);
            border: 1px solid rgba(15, 23, 42, 0.08);
            box-shadow: 0 24px 80px rgba(15, 23, 42, 0.12);
            text-align: center;
            margin-bottom: 1.3rem;
            backdrop-filter: blur(18px);
        }

        .hero-title {
            font-size: 2.65rem;
            font-weight: 850;
            letter-spacing: -0.055em;
            color: #0f172a;
            margin-bottom: 0.35rem;
        }

        .hero-subtitle {
            color: #475569;
            font-size: 1.08rem;
            margin: 0 auto;
        }

        .soft-card {
            border-radius: 24px;
            padding: 1.25rem;
            background: rgba(255, 255, 255, 0.78);
            border: 1px solid rgba(15, 23, 42, 0.08);
            box-shadow: 0 18px 54px rgba(15, 23, 42, 0.09);
            margin: 1rem 0;
        }

        .result-card {
            border-radius: 24px;
            padding: 1.45rem;
            color: white;
            box-shadow: 0 20px 60px rgba(15, 23, 42, 0.16);
            margin-top: 1rem;
        }

        .result-real {
            background: linear-gradient(135deg, #047857, #22c55e);
        }

        .result-fake {
            background: linear-gradient(135deg, #991b1b, #ef4444);
        }

        .result-uncertain {
            background: linear-gradient(135deg, #92400e, #f59e0b);
        }

        .result-label {
            font-size: 2rem;
            font-weight: 850;
            margin-bottom: 0.25rem;
        }

        .result-confidence {
            font-size: 1.05rem;
            opacity: 0.94;
        }

        .metric-pill {
            display: inline-block;
            padding: 0.45rem 0.75rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.2);
            margin-top: 0.75rem;
            margin-right: 0.4rem;
            font-weight: 700;
        }

        div.stButton > button {
            border-radius: 999px;
            border: 0;
            padding: 0.65rem 1.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #0f172a, #2563eb);
            color: white;
            box-shadow: 0 12px 30px rgba(37, 99, 235, 0.22);
        }

        div.stButton > button:hover {
            color: white;
            border: 0;
            transform: translateY(-1px);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #12333b 100%);
        }

        [data-testid="stSidebar"] * {
            color: #f8fafc;
        }

        .footer {
            text-align: center;
            color: #64748b;
            font-weight: 700;
            margin-top: 2rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def load_model():
    """Load the trained Keras model once and cache it for fast predictions."""
    if not os.path.exists(MODEL_PATH):
        return None
    return keras_load_model(MODEL_PATH)


@st.cache_resource(show_spinner=False)
def load_face_detector():
    """Load OpenCV Haarcascade face detector."""
    cascade_path = os.path.join(
        cv2.data.haarcascades,
        "haarcascade_frontalface_default.xml",
    )
    detector = cv2.CascadeClassifier(cascade_path)
    if detector.empty():
        raise RuntimeError("Could not load OpenCV Haarcascade face detector.")
    return detector


def pil_to_rgb_array(image_file):
    """Read an uploaded/camera image and return RGB numpy array."""
    image = Image.open(BytesIO(image_file.getvalue())).convert("RGB")
    return np.array(image)


def detect_and_crop_face(rgb_image):
    """Detect the largest face and return a cropped RGB face image."""
    detector = load_face_detector()
    gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
    faces = detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60),
    )

    if len(faces) == 0:
        raise ValueError("No face detected. Please upload/capture a clearer front-facing face.")

    x, y, w, h = max(faces, key=lambda face: face[2] * face[3])

    # Add a little context around the face so the model sees natural boundaries.
    margin = int(0.18 * max(w, h))
    x1 = max(x - margin, 0)
    y1 = max(y - margin, 0)
    x2 = min(x + w + margin, rgb_image.shape[1])
    y2 = min(y + h + margin, rgb_image.shape[0])

    return rgb_image[y1:y2, x1:x2]


def preprocess_image(image_file):
    """Detect a face for preview, then prepare the full image for prediction."""
    rgb_image = pil_to_rgb_array(image_file)
    face = detect_and_crop_face(rgb_image)

    # The v3 model was trained on full dataset images resized to 224x224.
    # Cropping only the face at inference time changes the data distribution and
    # can make predictions look confidently wrong.
    resized_image = cv2.resize(rgb_image, IMAGE_SIZE)
    model_input = np.expand_dims(resized_image.astype(np.float32), axis=0)

    # This model was trained with ResNet50 preprocessing, not simple /255 scaling.
    model_input = preprocess_input(model_input)
    return model_input, face


def predict_image(image_file):
    """Run face preprocessing and return prediction details."""
    model = load_model()
    if model is None:
        raise FileNotFoundError("Model file not found: deepfake_model.h5")

    model_input, face = preprocess_image(image_file)
    prediction = model.predict(model_input, verbose=0)[0]

    fake_probability = float(prediction[0] * 100)
    real_probability = float(prediction[1] * 100)
    confidence = max(fake_probability, real_probability)
    label = CLASS_NAMES[int(np.argmax(prediction))]

    return {
        "label": label,
        "confidence": confidence,
        "fake_probability": fake_probability,
        "real_probability": real_probability,
        "face": face,
    }


def render_sidebar():
    st.sidebar.title("🧠 AI Project")
    st.sidebar.markdown("### Project overview")
    st.sidebar.write(
        "A deepfake face detection tool that analyzes uploaded or webcam-captured images."
    )
    st.sidebar.markdown("### Instructions")
    st.sidebar.write("1. Choose Upload Image or Live Capture.")
    st.sidebar.write("2. Provide a clear front-facing face.")
    st.sidebar.write("3. Click Predict to view the result.")
    st.sidebar.markdown("### Model information")
    st.sidebar.write("Architecture: ResNet50 transfer learning")
    st.sidebar.write("Input size: 224 x 224")
    st.sidebar.write("Classes: Fake, Real")
    st.sidebar.write("Model file: deepfake_model.h5")
    st.sidebar.info(
        "Prediction uses the full image resized to 224x224. The detected face is shown as a preview."
    )


def render_result(result):
    label = result["label"]
    confidence = result["confidence"]

    if confidence < CONFIDENCE_THRESHOLD:
        card_class = "result-uncertain"
        icon = "⚠️"
        display_label = "UNCERTAIN"
        message = "The model is not confident enough. Try a clearer face image."
    elif label == "REAL":
        card_class = "result-real"
        icon = "✅"
        display_label = "REAL"
        message = "The face appears real based on the model prediction."
    else:
        card_class = "result-fake"
        icon = "❌"
        display_label = "FAKE"
        message = "The face appears fake or AI-generated based on the model prediction."

    st.markdown(
        f"""
        <div class="result-card {card_class}">
            <div class="result-label">{icon} {display_label}</div>
            <div class="result-confidence">Confidence: {confidence:.2f}%</div>
            <div>{message}</div>
            <span class="metric-pill">Fake: {result['fake_probability']:.2f}%</span>
            <span class="metric-pill">Real: {result['real_probability']:.2f}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Detected face preview")
    st.image(result["face"], use_column_width=False, width=260)


def reset_app():
    st.session_state.clear()
    st.rerun()


def prediction_panel(image_file, button_key):
    if image_file is None:
        st.info("Provide an image to begin.")
        return

    st.markdown('<div class="soft-card">', unsafe_allow_html=True)
    st.image(image_file, caption="Input image", use_column_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    col_predict, col_reset = st.columns([1, 1])
    with col_predict:
        predict_clicked = st.button("🔎 Predict", type="primary", key=button_key)
    with col_reset:
        st.button("Reset", key=f"{button_key}_reset", on_click=reset_app)

    if predict_clicked:
        try:
            with st.spinner("Detecting face and analyzing deepfake signals..."):
                result = predict_image(image_file)
            render_result(result)
        except ValueError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Prediction failed: {exc}")


def main():
    inject_css()
    render_sidebar()

    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-title">🧠 Deepfake Detection System</div>
            <p class="hero-subtitle">Detect whether a face is real or AI-generated</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not os.path.exists(MODEL_PATH):
        st.error("deepfake_model.h5 was not found. Add the trained model before predicting.")
        return

    upload_tab, camera_tab = st.tabs(["📁 Upload Image", "📸 Live Capture"])

    with upload_tab:
        st.markdown("### Upload a face image")
        uploaded_image = st.file_uploader(
            "Upload JPG, JPEG, or PNG",
            type=["jpg", "jpeg", "png"],
            key="upload_image",
        )
        prediction_panel(uploaded_image, "upload_predict")

    with camera_tab:
        st.markdown("### Capture a live image")
        st.caption("If the camera does not open, check browser camera permissions.")
        captured_image = st.camera_input("Take a picture", key="camera_image")
        if captured_image is None:
            st.info("Camera preview will appear here when available.")
        prediction_panel(captured_image, "camera_predict")

    st.markdown('<div class="footer">Built with ❤️ using Streamlit</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
