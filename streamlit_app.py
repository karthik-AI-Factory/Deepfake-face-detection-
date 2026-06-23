import os
import shutil
import tempfile
from datetime import datetime

import numpy as np
import streamlit as st
import streamlit.components.v1 as components
from tensorflow.keras.optimizers import Adam

from backend.model.detector import DeepfakeDetector


PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
MODEL_PATH = os.path.join(PROJECT_ROOT, "deepfake_model.h5")
CONFIDENCE_THRESHOLD = 60.0
CLASS_TO_INDEX = {"Fake": 0, "Real": 1}


st.set_page_config(
    page_title="Deepfake Detection",
    page_icon="AI",
    layout="wide",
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


def save_image_bytes(image_bytes, suffix=".jpg"):
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(image_bytes)
        return temp_file.name


def remember_prediction(image_input, result):
    suffix = os.path.splitext(image_input.name)[1] or ".jpg"
    st.session_state["last_image_bytes"] = image_input.getvalue()
    st.session_state["last_image_suffix"] = suffix
    st.session_state["last_result"] = result
    st.session_state["feedback_saved"] = False


def train_single_image(image_bytes, true_label, epochs=5, suffix=".jpg"):
    detector = load_detector()
    temp_path = save_image_bytes(image_bytes, suffix=suffix)
    backup_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{MODEL_PATH}.{backup_stamp}.backup"

    try:
        x_train = detector.preprocess_image(temp_path)
        y_train = np.zeros((1, 2), dtype=np.float32)
        y_train[0, CLASS_TO_INDEX[true_label]] = 1.0

        if os.path.exists(MODEL_PATH):
            shutil.copy2(MODEL_PATH, backup_path)

        detector.model.compile(
            optimizer=Adam(learning_rate=0.00001),
            loss="categorical_crossentropy",
            metrics=["accuracy"],
        )
        history = detector.model.fit(
            x_train,
            y_train,
            epochs=epochs,
            verbose=0,
        )
        detector.save_model(MODEL_PATH)
        load_detector.clear()

        final_loss = float(history.history["loss"][-1])
        final_accuracy = float(history.history["accuracy"][-1])
        return {
            "backup_path": backup_path,
            "loss": final_loss,
            "accuracy": final_accuracy,
        }
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def inject_css():
    st.markdown(
        """
        <style>
        :root {
            --bg: #05070b;
            --panel: rgba(10, 16, 24, 0.88);
            --panel-strong: rgba(14, 22, 31, 0.96);
            --line: rgba(178, 228, 255, 0.18);
            --text: #f6fbff;
            --muted: #9fb1c6;
            --cyan: #67e8f9;
            --green: #a3e635;
            --orange: #f5b45a;
            --red: #ff6b6b;
        }

        .stApp {
            color: var(--text);
            background:
                linear-gradient(rgba(103, 232, 249, 0.035) 1px, transparent 1px),
                linear-gradient(90deg, rgba(103, 232, 249, 0.035) 1px, transparent 1px),
                linear-gradient(155deg, #020408 0%, #07111b 45%, #0a1411 100%);
            background-size: 58px 58px, 58px 58px, auto;
        }

        .main .block-container {
            max-width: 1180px;
            padding-top: 1.35rem;
            padding-bottom: 3rem;
        }

        .galaxy-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding: 0.9rem 0 1.35rem;
            border-bottom: 1px solid var(--line);
            margin-bottom: 2rem;
        }

        .brand-lockup {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            font-weight: 850;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }

        .brand-mark {
            width: 38px;
            height: 38px;
            border: 1px solid rgba(103, 232, 249, 0.65);
            border-radius: 50%;
            display: grid;
            place-items: center;
            color: var(--cyan);
            box-shadow: inset 0 0 18px rgba(103, 232, 249, 0.22);
        }

        .nav-links {
            display: flex;
            gap: 1.2rem;
            color: var(--muted);
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }

        .hero {
            min-height: 360px;
            display: grid;
            align-items: end;
            border-bottom: 1px solid var(--line);
            padding: 2rem 0 2.3rem;
            margin-bottom: 1.6rem;
            position: relative;
        }

        .hero:before {
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(120deg, rgba(103, 232, 249, 0.08), transparent 38%),
                linear-gradient(300deg, rgba(163, 230, 53, 0.08), transparent 35%);
            pointer-events: none;
        }

        .hero-inner {
            position: relative;
            max-width: 860px;
        }

        .eyebrow {
            color: var(--cyan);
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            margin-bottom: 0.75rem;
        }

        .hero-title {
            font-size: clamp(3.2rem, 8vw, 7.4rem);
            line-height: 0.9;
            letter-spacing: 0;
            color: #ffffff;
            font-weight: 900;
            margin: 0;
        }

        .hero-copy {
            max-width: 680px;
            color: #dbeafe;
            font-size: 1.1rem;
            margin-top: 1.1rem;
        }

        .status-strip {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1px;
            border: 1px solid var(--line);
            background: var(--line);
            margin: 1.2rem 0 2rem;
        }

        .status-cell {
            background: rgba(4, 8, 13, 0.92);
            padding: 1.05rem;
        }

        .status-cell span {
            display: block;
            color: var(--muted);
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.14em;
        }

        .status-cell strong {
            display: block;
            color: #ffffff;
            font-size: 1.1rem;
            margin-top: 0.25rem;
        }

        .mission-panel {
            background: var(--panel);
            border: 1px solid var(--line);
            padding: 1.3rem;
            min-height: 100%;
        }

        .mission-panel h3 {
            color: #ffffff;
            margin-top: 0;
            font-size: 1.25rem;
        }

        .mission-panel p, .stMarkdown p, .stCaption {
            color: var(--muted);
        }

        .stRadio > label, .stFileUploader label, .stCameraInput label, .stSlider label {
            color: #eaf6ff !important;
            font-weight: 700;
        }

        .stButton > button {
            width: 100%;
            border: 1px solid rgba(103, 232, 249, 0.55);
            border-radius: 0;
            background: #e8fbff;
            color: #031016;
            padding: 0.82rem 1.1rem;
            font-weight: 850;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            box-shadow: none;
        }

        .stButton > button:hover {
            border-color: #ffffff;
            background: var(--cyan);
            color: #031016;
        }

        .stAlert {
            background: rgba(9, 18, 29, 0.92);
            border: 1px solid var(--line);
            border-radius: 0;
            color: #eef8ff;
        }

        .result-panel {
            border: 1px solid var(--line);
            padding: 1.35rem;
            margin-top: 1rem;
            background: var(--panel-strong);
        }

        .result-real {
            border-color: rgba(163, 230, 53, 0.62);
            box-shadow: inset 4px 0 0 var(--green);
        }

        .result-fake {
            border-color: rgba(255, 107, 107, 0.62);
            box-shadow: inset 4px 0 0 var(--red);
        }

        .result-uncertain {
            border-color: rgba(245, 180, 90, 0.72);
            box-shadow: inset 4px 0 0 var(--orange);
        }

        .result-title {
            font-size: 3.2rem;
            line-height: 0.95;
            color: #ffffff;
            font-weight: 900;
        }

        .result-copy {
            color: var(--muted);
            margin-top: 0.45rem;
        }

        .confidence-row {
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            color: var(--muted);
            border-top: 1px solid var(--line);
            margin-top: 1rem;
            padding-top: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            font-size: 0.74rem;
        }

        .confidence-row strong {
            color: #ffffff;
            font-size: 1rem;
        }

        .telemetry-card {
            border: 1px solid var(--line);
            background: rgba(3, 7, 12, 0.82);
            padding: 1rem;
            margin-bottom: 0.6rem;
        }

        .telemetry-card span {
            color: var(--muted);
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }

        .telemetry-card strong {
            display: block;
            color: #ffffff;
            font-size: 2rem;
            margin-top: 0.25rem;
        }

        .section-divider {
            height: 1px;
            background: var(--line);
            margin: 2rem 0 1.4rem;
        }

        .workflow-stage {
            min-height: 720px;
            padding: 1.2rem 0 0;
            text-align: center;
            background:
                radial-gradient(circle at 50% 0%, rgba(103, 232, 249, 0.1), transparent 34%),
                linear-gradient(180deg, rgba(1, 3, 20, 0.2), rgba(1, 3, 20, 0.68));
            border-top: 1px solid var(--line);
        }

        .orbit-source {
            width: 310px;
            height: 132px;
            margin: 0 auto 0.4rem;
            position: relative;
        }

        .orbit-source:before {
            content: "";
            position: absolute;
            left: 50%;
            top: -116px;
            width: 420px;
            height: 210px;
            transform: translateX(-50%);
            border: 1px solid rgba(178, 228, 255, 0.28);
            border-bottom: 0;
            border-radius: 420px 420px 0 0;
        }

        .satellite-body {
            position: absolute;
            left: 50%;
            top: 34px;
            width: 54px;
            height: 62px;
            transform: translateX(-50%);
            background: linear-gradient(135deg, #f0c45c, #a97425);
            border: 1px solid rgba(255, 255, 255, 0.36);
            box-shadow: 0 18px 48px rgba(0, 0, 0, 0.45);
        }

        .satellite-body:after {
            content: "";
            position: absolute;
            left: 19px;
            bottom: -22px;
            width: 16px;
            height: 34px;
            background: #0d1420;
            border: 1px solid rgba(255, 255, 255, 0.22);
        }

        .satellite-panel {
            position: absolute;
            top: 54px;
            width: 118px;
            height: 22px;
            background:
                repeating-linear-gradient(90deg, rgba(255,255,255,0.18) 0 1px, transparent 1px 20px),
                linear-gradient(180deg, #29364f, #111827);
            border: 1px solid rgba(178, 228, 255, 0.35);
        }

        .satellite-panel.left {
            right: 181px;
            transform: skewY(-8deg);
        }

        .satellite-panel.right {
            left: 181px;
            transform: skewY(8deg);
        }

        .flow-chevrons {
            display: grid;
            gap: 0.35rem;
            justify-content: center;
            margin: 0.7rem 0 1.4rem;
        }

        .flow-chevrons span {
            display: block;
            width: 48px;
            height: 20px;
            border-right: 10px solid rgba(255, 255, 255, 0.55);
            border-bottom: 10px solid rgba(255, 255, 255, 0.55);
            transform: rotate(45deg);
        }

        .flow-card {
            width: min(440px, 92%);
            margin: 0 auto 2.2rem;
            border: 1px solid rgba(178, 228, 255, 0.44);
            background: rgba(2, 4, 22, 0.86);
            padding: 1.55rem;
            text-align: left;
        }

        .flow-visual {
            height: 215px;
            border: 1px solid rgba(178, 228, 255, 0.52);
            display: grid;
            place-items: center;
            margin-bottom: 1.45rem;
            position: relative;
            overflow: hidden;
            background:
                linear-gradient(135deg, rgba(103, 232, 249, 0.08), transparent 45%),
                rgba(3, 7, 18, 0.9);
        }

        .flow-visual:before {
            content: "";
            position: absolute;
            inset: 26px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .image-chip {
            width: 238px;
            height: 142px;
            border: 1px solid rgba(255, 255, 255, 0.45);
            background:
                radial-gradient(circle at 48% 32%, #d8b48d 0 10%, transparent 11%),
                radial-gradient(circle at 42% 30%, #1f2937 0 3%, transparent 4%),
                radial-gradient(circle at 54% 30%, #1f2937 0 3%, transparent 4%),
                linear-gradient(180deg, #223049 0 34%, #c9a184 35% 72%, #111827 73%);
            box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
            position: relative;
            z-index: 1;
        }

        .resize-grid {
            width: 230px;
            height: 150px;
            display: grid;
            grid-template-columns: repeat(7, 1fr);
            grid-template-rows: repeat(5, 1fr);
            gap: 3px;
            position: relative;
            z-index: 1;
        }

        .resize-grid span {
            background: rgba(103, 232, 249, 0.16);
            border: 1px solid rgba(103, 232, 249, 0.25);
        }

        .feature-stack {
            position: relative;
            width: 260px;
            height: 152px;
            z-index: 1;
        }

        .feature-layer {
            position: absolute;
            width: 205px;
            height: 112px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            background:
                linear-gradient(135deg, rgba(255,255,255,0.2), transparent),
                repeating-linear-gradient(35deg, rgba(103,232,249,0.14) 0 4px, rgba(0,0,0,0.08) 4px 9px);
        }

        .feature-layer.one { left: 28px; top: 8px; opacity: 0.58; }
        .feature-layer.two { left: 46px; top: 25px; opacity: 0.74; }
        .feature-layer.three { left: 16px; top: 44px; opacity: 0.95; }

        .neural-grid {
            width: 270px;
            height: 160px;
            position: relative;
            z-index: 1;
        }

        .neural-grid:before {
            content: "";
            position: absolute;
            inset: 22px 34px;
            background:
                linear-gradient(32deg, transparent 48%, rgba(103,232,249,0.34) 49% 51%, transparent 52%),
                linear-gradient(148deg, transparent 48%, rgba(163,230,53,0.26) 49% 51%, transparent 52%);
        }

        .neural-dot {
            position: absolute;
            width: 18px;
            height: 18px;
            border-radius: 50%;
            background: var(--cyan);
            box-shadow: 0 0 18px rgba(103,232,249,0.72);
        }

        .neural-dot:nth-child(1) { left: 24px; top: 26px; }
        .neural-dot:nth-child(2) { left: 24px; top: 72px; }
        .neural-dot:nth-child(3) { left: 24px; top: 118px; }
        .neural-dot:nth-child(4) { left: 124px; top: 46px; background: #ffffff; }
        .neural-dot:nth-child(5) { left: 124px; top: 100px; background: #ffffff; }
        .neural-dot:nth-child(6) { right: 24px; top: 48px; background: var(--green); }
        .neural-dot:nth-child(7) { right: 24px; top: 102px; background: var(--red); }

        .decision-meter {
            width: 270px;
            z-index: 1;
        }

        .decision-row {
            margin: 1rem 0;
        }

        .decision-row span {
            display: flex;
            justify-content: space-between;
            color: #ffffff;
            font-weight: 800;
            margin-bottom: 0.35rem;
        }

        .decision-bar {
            height: 18px;
            border: 1px solid rgba(255,255,255,0.2);
            background: rgba(255,255,255,0.06);
        }

        .decision-fill {
            height: 100%;
            background: var(--cyan);
        }

        .decision-fill.real {
            background: var(--green);
        }

        .decision-fill.fake {
            background: var(--red);
        }

        .flow-card h4 {
            margin: 0;
            color: #ffffff;
            font-size: 1.35rem;
        }

        .flow-card p {
            color: var(--muted);
            margin: 0.45rem 0 0;
        }

        .workflow-note {
            border: 1px solid var(--line);
            background: rgba(3, 7, 12, 0.78);
            padding: 1rem;
            margin: 0 auto 1.2rem;
            width: min(620px, 92%);
            color: var(--muted);
            text-align: left;
        }

        img {
            border: 1px solid var(--line);
        }

        h1, h2, h3, h4, h5, h6 {
            color: #ffffff !important;
            letter-spacing: 0;
        }

        @media (max-width: 760px) {
            .nav-links {
                display: none;
            }
            .status-strip {
                grid-template-columns: 1fr;
            }
            .hero {
                min-height: 300px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header():
    st.markdown(
        """
        <div class="galaxy-nav">
            <div class="brand-lockup">
                <div class="brand-mark">AI</div>
                <div>Deepfake Mission Control</div>
            </div>
            <div class="nav-links">
                <span>Predict</span>
                <span>Review</span>
                <span>Retrain</span>
            </div>
        </div>
        <section class="hero">
            <div class="hero-inner">
                <div class="eyebrow">media intelligence platform</div>
                <h1 class="hero-title">Detect synthetic faces with mission clarity.</h1>
                <p class="hero-copy">
                    Upload or capture an image, inspect model confidence, validate the answer,
                    and fine tune the detector with the current sample.
                </p>
            </div>
        </section>
        <div class="status-strip">
            <div class="status-cell"><span>Model</span><strong>ResNet50 detector</strong></div>
            <div class="status-cell"><span>Input</span><strong>Image or camera</strong></div>
            <div class="status-cell"><span>Loop</span><strong>Predict, review, retrain</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_panel(eyebrow, title, body):
    st.markdown(
        f"""
        <div class="mission-panel">
            <div class="eyebrow">{eyebrow}</div>
            <h3>{title}</h3>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_project_points():
    st.markdown(
        """
        <div class="section-divider"></div>
        <div class="eyebrow">project purpose</div>
        <h3>Why this project is useful</h3>
        <div class="status-strip">
            <div class="status-cell">
                <span>Trust</span>
                <strong>Helps check if a face image may be real or fake.</strong>
            </div>
            <div class="status-cell">
                <span>Awareness</span>
                <strong>Shows how AI can detect deepfake images.</strong>
            </div>
            <div class="status-cell">
                <span>Learning</span>
                <strong>Useful for understanding image classification models.</strong>
            </div>
        </div>
        <div class="status-strip">
            <div class="status-cell">
                <span>Feedback</span>
                <strong>Users can tell whether the prediction is correct or wrong.</strong>
            </div>
            <div class="status-cell">
                <span>Improvement</span>
                <strong>The model can retrain using the image given by the user.</strong>
            </div>
            <div class="status-cell">
                <span>Safety</span>
                <strong>Can support safer media checking before sharing images.</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_workflow_visualization():
    result = st.session_state.get("last_result")
    final_label = result["prediction"] if result else "Real / Fake"
    confidence = f"{result['confidence']:.1f}%" if result else "Confidence score"
    fake_probability = result["fake_probability"] if result else 50.0
    real_probability = result["real_probability"] if result else 50.0

    with st.expander("View 3D workflow: how the image is classified"):
        workflow_css = """
        <style>
        body {
            margin: 0;
            color: #f6fbff;
            font-family: Arial, Helvetica, sans-serif;
            background: #010314;
        }
        .workflow-stage {
            min-height: 2140px;
            padding: 1.2rem 0 0;
            text-align: center;
            background:
                radial-gradient(circle at 50% 0%, rgba(103, 232, 249, 0.1), transparent 34%),
                linear-gradient(180deg, rgba(1, 3, 20, 0.2), rgba(1, 3, 20, 0.68));
            border-top: 1px solid rgba(178, 228, 255, 0.18);
        }
        .orbit-source {
            width: 310px;
            height: 132px;
            margin: 0 auto 0.4rem;
            position: relative;
        }
        .orbit-source:before {
            content: "";
            position: absolute;
            left: 50%;
            top: -116px;
            width: 420px;
            height: 210px;
            transform: translateX(-50%);
            border: 1px solid rgba(178, 228, 255, 0.28);
            border-bottom: 0;
            border-radius: 420px 420px 0 0;
        }
        .satellite-body {
            position: absolute;
            left: 50%;
            top: 34px;
            width: 54px;
            height: 62px;
            transform: translateX(-50%);
            background: linear-gradient(135deg, #f0c45c, #a97425);
            border: 1px solid rgba(255, 255, 255, 0.36);
            box-shadow: 0 18px 48px rgba(0, 0, 0, 0.45);
        }
        .satellite-body:after {
            content: "";
            position: absolute;
            left: 19px;
            bottom: -22px;
            width: 16px;
            height: 34px;
            background: #0d1420;
            border: 1px solid rgba(255, 255, 255, 0.22);
        }
        .satellite-panel {
            position: absolute;
            top: 54px;
            width: 118px;
            height: 22px;
            background:
                repeating-linear-gradient(90deg, rgba(255,255,255,0.18) 0 1px, transparent 1px 20px),
                linear-gradient(180deg, #29364f, #111827);
            border: 1px solid rgba(178, 228, 255, 0.35);
        }
        .satellite-panel.left {
            right: 181px;
            transform: skewY(-8deg);
        }
        .satellite-panel.right {
            left: 181px;
            transform: skewY(8deg);
        }
        .flow-chevrons {
            display: grid;
            gap: 0.35rem;
            justify-content: center;
            margin: 0.7rem 0 1.4rem;
        }
        .flow-chevrons span {
            display: block;
            width: 48px;
            height: 20px;
            border-right: 10px solid rgba(255, 255, 255, 0.55);
            border-bottom: 10px solid rgba(255, 255, 255, 0.55);
            transform: rotate(45deg);
        }
        .flow-card {
            width: min(440px, 92%);
            margin: 0 auto 2.2rem;
            border: 1px solid rgba(178, 228, 255, 0.44);
            background: rgba(2, 4, 22, 0.86);
            padding: 1.55rem;
            text-align: left;
        }
        .flow-visual {
            height: 215px;
            border: 1px solid rgba(178, 228, 255, 0.52);
            display: grid;
            place-items: center;
            margin-bottom: 1.45rem;
            position: relative;
            overflow: hidden;
            background:
                linear-gradient(135deg, rgba(103, 232, 249, 0.08), transparent 45%),
                rgba(3, 7, 18, 0.9);
        }
        .flow-visual:before {
            content: "";
            position: absolute;
            inset: 26px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .image-chip {
            width: 238px;
            height: 142px;
            border: 1px solid rgba(255, 255, 255, 0.45);
            background:
                radial-gradient(circle at 48% 32%, #d8b48d 0 10%, transparent 11%),
                radial-gradient(circle at 42% 30%, #1f2937 0 3%, transparent 4%),
                radial-gradient(circle at 54% 30%, #1f2937 0 3%, transparent 4%),
                linear-gradient(180deg, #223049 0 34%, #c9a184 35% 72%, #111827 73%);
            box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
            position: relative;
            z-index: 1;
        }
        .resize-grid {
            width: 230px;
            height: 150px;
            display: grid;
            grid-template-columns: repeat(7, 1fr);
            grid-template-rows: repeat(5, 1fr);
            gap: 3px;
            position: relative;
            z-index: 1;
        }
        .resize-grid span {
            background: rgba(103, 232, 249, 0.16);
            border: 1px solid rgba(103, 232, 249, 0.25);
        }
        .feature-stack {
            position: relative;
            width: 260px;
            height: 152px;
            z-index: 1;
        }
        .feature-layer {
            position: absolute;
            width: 205px;
            height: 112px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            background:
                linear-gradient(135deg, rgba(255,255,255,0.2), transparent),
                repeating-linear-gradient(35deg, rgba(103,232,249,0.14) 0 4px, rgba(0,0,0,0.08) 4px 9px);
        }
        .feature-layer.one { left: 28px; top: 8px; opacity: 0.58; }
        .feature-layer.two { left: 46px; top: 25px; opacity: 0.74; }
        .feature-layer.three { left: 16px; top: 44px; opacity: 0.95; }
        .neural-grid {
            width: 270px;
            height: 160px;
            position: relative;
            z-index: 1;
        }
        .neural-grid:before {
            content: "";
            position: absolute;
            inset: 22px 34px;
            background:
                linear-gradient(32deg, transparent 48%, rgba(103,232,249,0.34) 49% 51%, transparent 52%),
                linear-gradient(148deg, transparent 48%, rgba(163,230,53,0.26) 49% 51%, transparent 52%);
        }
        .neural-dot {
            position: absolute;
            width: 18px;
            height: 18px;
            border-radius: 50%;
            background: #67e8f9;
            box-shadow: 0 0 18px rgba(103,232,249,0.72);
        }
        .neural-dot:nth-child(1) { left: 24px; top: 26px; }
        .neural-dot:nth-child(2) { left: 24px; top: 72px; }
        .neural-dot:nth-child(3) { left: 24px; top: 118px; }
        .neural-dot:nth-child(4) { left: 124px; top: 46px; background: #ffffff; }
        .neural-dot:nth-child(5) { left: 124px; top: 100px; background: #ffffff; }
        .neural-dot:nth-child(6) { right: 24px; top: 48px; background: #a3e635; }
        .neural-dot:nth-child(7) { right: 24px; top: 102px; background: #ff6b6b; }
        .decision-meter {
            width: 270px;
            z-index: 1;
        }
        .decision-row {
            margin: 1rem 0;
        }
        .decision-row span {
            display: flex;
            justify-content: space-between;
            color: #ffffff;
            font-weight: 800;
            margin-bottom: 0.35rem;
        }
        .decision-bar {
            height: 18px;
            border: 1px solid rgba(255,255,255,0.2);
            background: rgba(255,255,255,0.06);
        }
        .decision-fill {
            height: 100%;
            background: #67e8f9;
        }
        .decision-fill.real { background: #a3e635; }
        .decision-fill.fake { background: #ff6b6b; }
        .flow-card h4 {
            margin: 0;
            color: #ffffff;
            font-size: 1.35rem;
        }
        .flow-card p {
            color: #9fb1c6;
            margin: 0.45rem 0 0;
        }
        .workflow-note {
            border: 1px solid rgba(178, 228, 255, 0.18);
            background: rgba(3, 7, 12, 0.78);
            padding: 1rem;
            margin: 0 auto 1.2rem;
            width: min(620px, 92%);
            color: #9fb1c6;
            text-align: left;
        }
        </style>
        """
        workflow_body = f"""
            <div class="workflow-stage">
                <div class="orbit-source">
                    <div class="satellite-panel left"></div>
                    <div class="satellite-body"></div>
                    <div class="satellite-panel right"></div>
                </div>
                <div class="flow-chevrons"><span></span><span></span><span></span></div>

                <div class="flow-card">
                    <div class="flow-visual">
                        <div class="image-chip"></div>
                    </div>
                    <h4>Image Input</h4>
                    <p>The user uploads or captures one face image for checking.</p>
                </div>

                <div class="flow-chevrons"><span></span><span></span><span></span></div>
                <div class="flow-card">
                    <div class="flow-visual">
                        <div class="resize-grid">
                            <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
                            <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
                            <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
                            <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
                            <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
                        </div>
                    </div>
                    <h4>Resize and Preprocess</h4>
                    <p>The image is resized to 224 x 224 and converted into model-ready pixel values.</p>
                </div>

                <div class="flow-chevrons"><span></span><span></span><span></span></div>
                <div class="flow-card">
                    <div class="flow-visual">
                        <div class="feature-stack">
                            <div class="feature-layer one"></div>
                            <div class="feature-layer two"></div>
                            <div class="feature-layer three"></div>
                        </div>
                    </div>
                    <h4>Feature Extraction</h4>
                    <p>The detector studies face texture, edges, color patterns, and hidden image signals.</p>
                </div>

                <div class="flow-chevrons"><span></span><span></span><span></span></div>
                <div class="flow-card">
                    <div class="flow-visual">
                        <div class="neural-grid">
                            <div class="neural-dot"></div>
                            <div class="neural-dot"></div>
                            <div class="neural-dot"></div>
                            <div class="neural-dot"></div>
                            <div class="neural-dot"></div>
                            <div class="neural-dot"></div>
                            <div class="neural-dot"></div>
                        </div>
                    </div>
                    <h4>Model Prediction</h4>
                    <p>The neural network compares learned Real and Fake patterns and calculates both probabilities.</p>
                </div>

                <div class="flow-chevrons"><span></span><span></span><span></span></div>
                <div class="flow-card">
                    <div class="flow-visual">
                        <div class="decision-meter">
                            <div class="decision-row">
                                <span><b>Real</b><b>{real_probability:.1f}%</b></span>
                                <div class="decision-bar"><div class="decision-fill real" style="width:{real_probability:.1f}%"></div></div>
                            </div>
                            <div class="decision-row">
                                <span><b>Fake</b><b>{fake_probability:.1f}%</b></span>
                                <div class="decision-bar"><div class="decision-fill fake" style="width:{fake_probability:.1f}%"></div></div>
                            </div>
                        </div>
                    </div>
                    <h4>Final Classification: {final_label}</h4>
                    <p>The class with the higher probability becomes the output. Current confidence: {confidence}.</p>
                </div>

                <div class="workflow-note">
                    Simple workflow: image comes in, the app prepares it, the model reads important visual
                    patterns, then the highest probability is shown as Real or Fake.
                </div>
            </div>
        """
        components.html(workflow_css + workflow_body, height=2250, scrolling=False)


def show_result(result):
    prediction = result["prediction"]
    confidence = result["confidence"]
    card_class = "result-fake" if prediction == "Fake" else "result-real"
    status = prediction.upper()
    result_note = (
        "Synthetic manipulation signals detected."
        if prediction == "Fake"
        else "Image patterns align with genuine media."
    )

    if confidence < CONFIDENCE_THRESHOLD:
        card_class = "result-uncertain"
        status = "UNCERTAIN"
        result_note = "Confidence is below the review threshold. Use feedback before retraining."

    st.markdown(
        f"""
        <div class="result-panel {card_class}">
            <div class="eyebrow">analysis output</div>
            <div class="result-title">{status}</div>
            <div class="result-copy">{result_note}</div>
            <div class="confidence-row">
                <span>confidence</span>
                <strong>{confidence:.1f}%</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Probability telemetry")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="telemetry-card">
                <span>Fake probability</span>
                <strong>{result['fake_probability']:.1f}%</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(result["fake_probability"] / 100)
    with col2:
        st.markdown(
            f"""
            <div class="telemetry-card">
                <span>Real probability</span>
                <strong>{result['real_probability']:.1f}%</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(result["real_probability"] / 100)


def show_feedback_training(current_image_bytes):
    result = st.session_state.get("last_result")
    image_bytes = st.session_state.get("last_image_bytes")
    suffix = st.session_state.get("last_image_suffix", ".jpg")

    if not result or not image_bytes or image_bytes != current_image_bytes:
        return

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown("### Human review")
    st.caption("Confirm the model judgement, then optionally tune the model with this exact image.")

    feedback = st.radio(
        "Was the prediction correct?",
        ["Yes", "No"],
        key="prediction_feedback",
    )

    predicted_label = result["prediction"]
    if feedback == "Yes":
        true_label = predicted_label
        st.info(f"The image will be used as a **{true_label}** example if you retrain.")
    else:
        true_label = st.selectbox(
            "What is the correct label for this image?",
            ["Real", "Fake"] if predicted_label == "Fake" else ["Fake", "Real"],
            key="correct_label",
        )
        st.warning(f"This image will be used as a **{true_label}** correction.")

    epochs = st.slider(
        "Single-image training strength",
        min_value=1,
        max_value=10,
        value=5,
        help="Higher values push the model harder toward this one image.",
    )

    st.caption(
        "This performs a small fine tune on only the current image. It can help with a demo correction, "
        "but many labeled images are safer for real model improvement."
    )

    if st.button("Retrain model with this image", type="primary"):
        try:
            with st.spinner("Training on the current image and saving the updated model..."):
                training_result = train_single_image(
                    image_bytes,
                    true_label,
                    epochs=epochs,
                    suffix=suffix,
                )
            st.session_state["feedback_saved"] = True
            st.success(
                "Model updated from this image. "
                f"Backup saved as {os.path.basename(training_result['backup_path'])}. "
                f"Final accuracy: {training_result['accuracy']:.2f}"
            )
        except Exception as exc:
            st.error(f"Could not retrain on this image: {exc}")


def main():
    inject_css()
    render_header()

    if not os.path.exists(MODEL_PATH):
        st.error("Model file not found. Please make sure deepfake_model.h5 exists.")
        return

    left_col, right_col = st.columns([1.08, 0.92], gap="large")

    with left_col:
        render_panel(
            "acquisition console",
            "Select an input source",
            "Use a clear face image for the most stable signal.",
        )
        input_option = st.radio(
            "Choose input method",
            ["Upload image", "Capture live photo"],
            horizontal=True,
        )

        image_input = None
        if input_option == "Upload image":
            image_input = st.file_uploader(
                "Upload an image file",
                type=["jpg", "jpeg", "png", "bmp", "webp"],
            )
        else:
            image_input = st.camera_input("Use your camera to capture a photo")

        if image_input is None:
            st.info("Choose an image or take a live photo to start.")
            return

        st.image(image_input, caption="Selected image", use_column_width=True)
        analyze_button = st.button("Analyze image")

    with right_col:
        render_panel(
            "mission status",
            "Model review loop",
            "Prediction results and feedback controls appear here after analysis.",
        )

        if analyze_button:
            temp_path = save_uploaded_file(image_input)
            try:
                with st.spinner("Analyzing image... this may take a few seconds"):
                    detector = load_detector()
                    result = detector.predict(temp_path)
                remember_prediction(image_input, result)
                show_result(result)
            except Exception as exc:
                st.error(f"Could not analyze image: {exc}")
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        show_feedback_training(image_input.getvalue())

    render_project_points()
    render_workflow_visualization()


if __name__ == "__main__":
    main()
