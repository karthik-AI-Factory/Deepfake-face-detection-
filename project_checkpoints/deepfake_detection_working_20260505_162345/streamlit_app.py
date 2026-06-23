import os
import tempfile

import streamlit as st

from backend.model.detector import DeepfakeDetector


PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
MODEL_PATH = os.path.join(PROJECT_ROOT, "deepfake_model.h5")
CONFIDENCE_THRESHOLD = 60.0


st.set_page_config(
    page_title="Deepfake Detection",
    page_icon="DF",
    layout="centered",
)


@st.cache_resource
def load_detector():
    detector = DeepfakeDetector(MODEL_PATH)
    detector.load_trained_model()
    return detector


def save_uploaded_file(uploaded_file):
    suffix = os.path.splitext(uploaded_file.name)[1] or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(uploaded_file.getbuffer())
        return temp_file.name


def show_result(result):
    prediction = result["prediction"]
    confidence = result["confidence"]

    if confidence < CONFIDENCE_THRESHOLD:
        st.warning(
            f"Prediction is uncertain. Confidence is only {confidence:.1f}%."
        )
    elif prediction == "Fake":
        st.error(f"Prediction: Fake ({confidence:.1f}% confidence)")
    else:
        st.success(f"Prediction: Real ({confidence:.1f}% confidence)")

    st.subheader("Probability")
    st.write(f"Fake: {result['fake_probability']:.1f}%")
    st.progress(result["fake_probability"] / 100)
    st.write(f"Real: {result['real_probability']:.1f}%")
    st.progress(result["real_probability"] / 100)


def main():
    st.title("Deepfake Detection")
    st.write("Upload an image and the model will predict whether it is fake or real.")

    if not os.path.exists(MODEL_PATH):
        st.error("Model file not found. Please make sure deepfake_model.h5 exists.")
        return

    uploaded_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png", "bmp", "webp"],
    )

    if uploaded_file is None:
        st.info("Upload an image to start.")
        return

    st.image(uploaded_file, caption="Uploaded image", use_column_width=True)

    if st.button("Analyze Image", type="primary"):
        temp_path = save_uploaded_file(uploaded_file)
        try:
            with st.spinner("Analyzing image..."):
                detector = load_detector()
                result = detector.predict(temp_path)
            show_result(result)
        except Exception as exc:
            st.error(f"Could not analyze image: {exc}")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


if __name__ == "__main__":
    main()
