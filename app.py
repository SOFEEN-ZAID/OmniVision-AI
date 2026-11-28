
import cv2
import torch
import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

from PIL import Image, ImageOps

from streamlit_webrtc import (
    webrtc_streamer,
    WebRtcMode
)

from camera import CameraProcessor

from object_detector import (
    detect_objects,
    get_device
)

from voice_engine import (
    announce,
    clear_announcements
)

from voice_assistant import (
    process_command,
    GESTURES,
    COMMAND_GROUPS
)

from voice_dashboard import (
    render_voice_assistant,
    render_voice_history,
    initialize_voice_state
)

from visual_dashboard import (
    render_visual_assistant,
    render_visual_history,
    initialize_visual_state
)


# =========================
# PAGE CONFIGURATION
# =========================

st.set_page_config(
    page_title="OmniVision AI",
    page_icon="👁️",
    layout="wide"
)


# =========================
# CUSTOM DESIGN
# =========================

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #f8fafc;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stMetric"] {
    background-color: #172033;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #334155;
}

.hero {
    padding: 35px;
    border-radius: 20px;
    background: linear-gradient(
        120deg, #312e81, #0e7490
    );
    color: white;
    margin-bottom: 25px;
}

.feature-card {
    background-color: #172033;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #334155;
    margin-bottom: 15px;
    min-height: 130px;
}

.stButton > button {
    background-color: #6366f1;
    color: white;
    border-radius: 10px;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# =========================
# SESSION STATE
# =========================

defaults = {
    "image_result": None,
    "ocr_result": None,
    "ocr_text_saved": "",
    "gesture_snapshot": None,
    "gesture_history": [],
    "latest_detections": [],
    "detection_available": False,
    "detection_source": None,
    "navigation": "Home"
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


initialize_voice_state()
initialize_visual_state()


def clear_image_result():

    st.session_state.image_result = None

    if st.session_state.detection_source == "image":

        st.session_state.latest_detections = []

        st.session_state.detection_available = False

        st.session_state.detection_source = None


def clear_ocr_result():

    st.session_state.ocr_result = None

    st.session_state.ocr_text_saved = ""

    st.session_state.pop(
        "edited_ocr_text",
        None
    )


def save_ocr_text():

    st.session_state.ocr_text_saved = (
        st.session_state.edited_ocr_text
    )


def read_image(uploaded):

    image = Image.open(uploaded)

    image = ImageOps.exif_transpose(
        image
    ).convert("RGB")

    image.thumbnail((1920, 1920))

    return np.array(image)


def show_bgr(image):

    st.image(
        cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        ),
        use_container_width=True
    )


def speak_text(text):

    announce(
        text,
        rate=st.session_state.voice_rate,
        volume=st.session_state.voice_volume,
        cooldown=0
    )


def speak_objects(detections):

    result = process_command(
        "What can you see",
        {
            "detections": detections,
            "detection_available": True
        }
    )

    speak_text(
        result["response"]
    )


def store_detections(detections, source):

    st.session_state.latest_detections = detections

    st.session_state.detection_available = True

    st.session_state.detection_source = source


# =========================
# VOICE NAVIGATION
# =========================

PAGES = [
    "Home",
    "Live Camera",
    "Image Detection",
    "Document OCR",
    "Hand Gesture Recognition",
    "Gesture Analytics",
    "Voice Assistant",
    "Voice History",
    "Visual AI Assistant",
    "Visual AI History",
    "System Information"
]

pending_page = st.session_state.pop(
    "pending_page",
    None
)

if pending_page in PAGES:

    st.session_state.navigation = pending_page


# =========================
# SIDEBAR
# =========================

st.sidebar.title("👁️ OmniVision AI")

st.sidebar.caption(
    "Multimodal Intelligence Platform"
)

page = st.sidebar.radio(
    "Navigation",
    PAGES,
    key="navigation"
)

if page not in (
    "Visual AI Assistant",
    "Visual AI History"
):

    from visual_engine import (
        get_visual_status,
        release_visual_model
    )

    if get_visual_status()["loaded"]:

        release_visual_model()


st.sidebar.divider()

device = get_device()

if device.startswith("cuda"):

    st.sidebar.success(
        "NVIDIA GPU Available"
    )

else:

    st.sidebar.info(
        "CPU Processing"
    )

st.sidebar.caption("Version 4.0")

st.sidebar.progress(4 / 6)

st.sidebar.caption(
    "Development Stage 4 of 6"
)

if st.sidebar.button(
    "🔇 Clear Pending Speech"
):

    clear_announcements()

    st.sidebar.info(
        "Pending speech cleared."
    )


# =========================
# HOME
# =========================

if page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>OmniVision AI V4.0</h1>
        <h3>Real-Time Multimodal Visual Assistant</h3>
        <p>See. Understand. Listen. Speak.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c, d = st.columns(4)

    a.metric("Object Classes", 80)

    b.metric("Gesture Categories", len(GESTURES))

    c.metric("Voice Commands", 62)

    d.metric("Version", "4.0")

    st.subheader("Available AI Modules")

    features = [
        (
            "🧠 Local AI Visual Assistant",
            "Image understanding and visual question answering."
        ),
        (
            "📊 Visual AI Analytics",
            "Visual analysis history and performance reports."
        ),
        (
            "📷 Live Camera",
            "Real-time object detection with YOLO11."
        ),
        (
            "🖼️ Image Detection",
            "Detect objects and generate CSV reports."
        ),
        (
            "📄 Document OCR",
            "Extract text and read documents aloud."
        ),
        (
            "✋ Hand Gesture Recognition",
            "21 gesture categories with voice announcements."
        ),
        (
            "📊 Gesture Analytics",
            "Gesture history and frequency analysis."
        ),
        (
            "🎙️ Intelligent Voice Assistant",
            "62 voice commands and speech recognition."
        ),
        (
            "🔊 Text-to-Speech",
            "Offline voice responses using Windows voices."
        ),
        (
            "📈 Voice Analytics",
            "Command history, charts and downloadable reports."
        )
    ]

    columns = st.columns(2)

    for i, (name, description) in enumerate(features):

        with columns[i % 2]:

            st.markdown(
                f"""
                <div class="feature-card">
                    <h3>{name}</h3>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    if st.button(
        "🔊 Speak Welcome Message"
    ):

        speak_text(
            "Assalamu Alaikum. "
            "Welcome to OmniVision AI version 3."
        )

    st.subheader("Upcoming Features")

    st.write(
        "Visual question answering, scene understanding, "
        "FastAPI backend, React frontend and database integration."
    )


# =========================
# LIVE CAMERA
# =========================

elif page == "Live Camera":

    st.title("📷 Live AI Camera")

    confidence = st.slider(
        "Detection confidence",
        0.10,
        0.95,
        0.45,
        0.05
    )

    ctx = webrtc_streamer(
        key=f"omnivision-{confidence}",
        mode=WebRtcMode.SENDRECV,
        video_processor_factory=lambda: (
            CameraProcessor(confidence)
        ),
        media_stream_constraints={
            "video": {
                "width": {"ideal": 640},
                "height": {"ideal": 480}
            },
            "audio": False
        },
        async_processing=True
    )

    st.caption(
        "Select Camo Camera. Video frames are processed locally."
    )

    a, b = st.columns(2)

    with a:

        refresh = st.button(
            "Refresh Detection Statistics"
        )

    with b:

        speak = st.button(
            "🔊 Speak Detected Objects"
        )

    if refresh or speak:

        if ctx.video_processor:

            detections, fps, error = (
                ctx.video_processor.get_stats()
            )

            if error:

                st.error(error)

            else:

                store_detections(
                    detections,
                    "live"
                )

                a, b = st.columns(2)

                a.metric(
                    "Detected Objects",
                    len(detections)
                )

                b.metric(
                    "Inference FPS",
                    fps
                )

                if detections:

                    df = pd.DataFrame(detections)

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                    fig = px.bar(
                        df,
                        x="object",
                        y="confidence",
                        template="plotly_dark",
                        title="Detection Confidence"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "No supported objects detected."
                    )

                if speak:

                    speak_objects(detections)

        else:

            st.warning(
                "Start the camera first."
            )

    if (
        st.session_state.detection_available
        and st.session_state.detection_source == "live"
    ):

        st.download_button(
            "Download Live Detection Report",
            pd.DataFrame(
                st.session_state.latest_detections
            ).to_csv(index=False),
            file_name="live_detections.csv",
            mime="text/csv"
        )


# =========================
# IMAGE DETECTION
# =========================

elif page == "Image Detection":

    st.title("🖼️ AI Image Detection")

    uploaded = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png"],
        key="object_image",
        on_change=clear_image_result
    )

    confidence = st.slider(
        "Confidence threshold",
        0.10,
        0.95,
        0.45,
        0.05,
        on_change=clear_image_result
    )

    if uploaded:

        try:

            rgb = read_image(uploaded)

            bgr = cv2.cvtColor(
                rgb,
                cv2.COLOR_RGB2BGR
            )

            st.image(
                rgb,
                caption="Original Image",
                use_container_width=True
            )

            if st.button(
                "Detect Objects",
                type="primary"
            ):

                clear_image_result()

                with st.spinner(
                    "Analyzing image..."
                ):

                    result = detect_objects(
                        bgr,
                        confidence
                    )

                st.session_state.image_result = result

                store_detections(
                    result[1],
                    "image"
                )

            if st.session_state.image_result is not None:

                annotated, detections = (
                    st.session_state.image_result
                )

                st.subheader(
                    "AI Detection Result"
                )

                show_bgr(annotated)

                st.metric(
                    "Total Objects",
                    len(detections)
                )

                if st.button(
                    "🔊 Speak Image Objects"
                ):

                    speak_objects(detections)

                if detections:

                    df = pd.DataFrame(detections)

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                    fig = px.bar(
                        df,
                        x="object",
                        y="confidence",
                        template="plotly_dark",
                        title="Object Detection Confidence"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.download_button(
                        "Download Detection Report",
                        df.to_csv(index=False),
                        file_name="detections.csv",
                        mime="text/csv"
                    )

                else:

                    st.info(
                        "No supported objects detected."
                    )

        except Exception as error:

            st.error(str(error))


# =========================
# DOCUMENT OCR
# =========================

elif page == "Document OCR":

    st.title("📄 Intelligent Document OCR")

    source = st.radio(
        "Input source",
        [
            "Upload Image",
            "Capture Using Camera"
        ],
        horizontal=True,
        on_change=clear_ocr_result
    )

    if source == "Upload Image":

        document = st.file_uploader(
            "Upload document image",
            type=["jpg", "jpeg", "png"],
            key="ocr_upload",
            on_change=clear_ocr_result
        )

    else:

        document = st.camera_input(
            "Capture document",
            key="ocr_camera",
            on_change=clear_ocr_result
        )

    confidence = st.slider(
        "Minimum text confidence",
        0.10,
        0.95,
        0.30,
        0.05,
        on_change=clear_ocr_result
    )

    st.caption(
        "Use clear English text. "
        "Avoid uploading sensitive personal documents."
    )

    if document:

        try:

            rgb = read_image(document)

            bgr = cv2.cvtColor(
                rgb,
                cv2.COLOR_RGB2BGR
            )

            st.image(
                rgb,
                caption="Original Document",
                use_container_width=True
            )

            if st.button(
                "Extract Text",
                type="primary"
            ):

                clear_ocr_result()

                from ocr_engine import extract_text

                with st.spinner(
                    "AI is reading the document..."
                ):

                    result = extract_text(
                        bgr,
                        confidence
                    )

                st.session_state.ocr_result = result

                st.session_state.ocr_text_saved = result[1]

        except Exception as error:

            st.error(str(error))

    if st.session_state.ocr_result is not None:

        annotated, text, records = (
            st.session_state.ocr_result
        )

        if records:

            df = pd.DataFrame(records)

            a, b, c = st.columns(3)

            a.metric(
                "Text Regions",
                len(records)
            )

            b.metric(
                "Total Words",
                len(text.split())
            )

            c.metric(
                "Average Confidence",
                f"{df['confidence'].mean():.2f}%"
            )

            st.subheader(
                "Recognized Text Regions"
            )

            show_bgr(annotated)

            if "edited_ocr_text" not in st.session_state:

                st.session_state.edited_ocr_text = (
                    st.session_state.ocr_text_saved
                )

            edited_text = st.text_area(
                "Review or edit extracted text",
                height=250,
                key="edited_ocr_text",
                on_change=save_ocr_text
            )

            if st.button(
                "🔊 Read Document Aloud"
            ):

                speak_text(edited_text)

            st.dataframe(
                df,
                use_container_width=True
            )

            fig = px.bar(
                df,
                x="text",
                y="confidence",
                title="OCR Confidence",
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            a, b = st.columns(2)

            with a:

                st.download_button(
                    "Download Extracted Text",
                    edited_text,
                    file_name="extracted_text.txt",
                    mime="text/plain"
                )

            with b:

                st.download_button(
                    "Download OCR Report",
                    df.to_csv(index=False),
                    file_name="ocr_report.csv",
                    mime="text/csv"
                )

        else:

            st.warning(
                "No readable text detected."
            )


# =========================
# HAND GESTURE RECOGNITION
# =========================

elif page == "Hand Gesture Recognition":

    st.title(
        "✋ Advanced Hand Gesture Recognition"
    )

    a, b, c = st.columns(3)

    a.metric("Maximum Hands", 2)

    b.metric("Landmarks per Hand", 21)

    c.metric("Maximum Fingers", 10)

    st.info(
        "Select Camo Camera and show your hands clearly."
    )

    voice_enabled = st.checkbox(
        "Enable Voice Gesture Announcements",
        value=False
    )

    swap_handedness = st.checkbox(
        "Correct reversed left/right hand labels",
        value=False
    )

    try:

        from gesture_camera import (
            GestureCameraProcessor
        )

        ctx = webrtc_streamer(
            key=f"advanced-gestures-{swap_handedness}",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=lambda: (
                GestureCameraProcessor(
                    swap_handedness=swap_handedness,
                    voice_enabled=voice_enabled
                )
            ),
            media_stream_constraints={
                "video": {
                    "width": {"ideal": 640},
                    "height": {"ideal": 480}
                },
                "audio": False
            },
            async_processing=True
        )

        if ctx.video_processor:

            ctx.video_processor.set_voice_enabled(
                voice_enabled,
                rate=st.session_state.voice_rate,
                volume=st.session_state.voice_volume
            )

        a, b = st.columns(2)

        with a:

            refresh = st.button(
                "Refresh Gesture Statistics"
            )

        with b:

            clear = st.button(
                "Clear Gesture History"
            )

        if refresh:

            if ctx.video_processor:

                stats = (
                    ctx.video_processor.get_stats()
                )

                st.session_state.gesture_snapshot = stats

                st.session_state.gesture_history = (
                    stats["history"]
                )

            else:

                st.warning(
                    "Start the camera first."
                )

        if clear:

            if ctx.video_processor:

                ctx.video_processor.clear_history()

            st.session_state.gesture_history = []

            st.session_state.gesture_snapshot = None

            st.success(
                "Gesture history cleared."
            )

        stats = st.session_state.gesture_snapshot

        if stats:

            if stats["error"]:

                st.error(
                    stats["error"]
                )

            else:

                hands = stats["hands"]

                a, b, c = st.columns(3)

                a.metric(
                    "Detected Hands",
                    len(hands)
                )

                b.metric(
                    "Extended Fingers",
                    sum(
                        hand["fingers"]
                        for hand in hands
                    )
                )

                c.metric(
                    "Inference FPS",
                    stats["fps"]
                )

                if hands:

                    st.dataframe(
                        pd.DataFrame(hands),
                        use_container_width=True
                    )

                    for hand in hands:

                        st.success(
                            f"{hand['hand']} Hand: "
                            f"{hand['gesture']}"
                        )

                else:

                    st.info(
                        "No hands detected."
                    )

                if stats["combined"]:

                    st.success(
                        "Two-Hand Gesture: "
                        + stats["combined"]
                    )

                if st.button(
                    "🔊 Speak Current Gesture"
                ):

                    result = process_command(
                        "Recognize gesture",
                        {
                            "gesture_snapshot": stats
                        }
                    )

                    speak_text(
                        result["response"]
                    )

        history = st.session_state.gesture_history

        if history:

            st.subheader(
                "Recent Gesture History"
            )

            df = pd.DataFrame(history)

            st.dataframe(
                df.tail(10).iloc[::-1],
                use_container_width=True
            )

            st.download_button(
                "Download Gesture Report",
                df.to_csv(index=False),
                file_name="gesture_history.csv",
                mime="text/csv"
            )

        st.subheader(
            "Assalamu Alaikum Greeting"
        )

        st.write(
            "Raise your right hand upright, "
            "extend all five fingers and hold "
            "it still for about two to three seconds."
        )

        st.subheader("Supported Gestures")

        columns = st.columns(3)

        for i, gesture in enumerate(GESTURES):

            with columns[i % 3]:

                st.info(gesture)

        st.caption(
            "Refresh statistics before stopping the camera "
            "or changing pages. Recognition is approximate. "
            "Video is not recorded."
        )

    except Exception as error:

        st.error(str(error))


# =========================
# GESTURE ANALYTICS
# =========================

elif page == "Gesture Analytics":

    st.title("📊 Gesture Analytics")

    history = st.session_state.gesture_history

    if not history:

        st.info(
            "Perform gestures and refresh gesture statistics first."
        )

    else:

        df = pd.DataFrame(history)

        frequency = (
            df["gesture"]
            .value_counts()
            .reset_index()
        )

        frequency.columns = [
            "Gesture",
            "Count"
        ]

        a, b, c = st.columns(3)

        a.metric(
            "Recorded Events",
            len(df)
        )

        b.metric(
            "Unique Gestures",
            df["gesture"].nunique()
        )

        c.metric(
            "Most Frequent",
            frequency.iloc[0]["Gesture"]
        )

        fig = px.bar(
            frequency,
            x="Gesture",
            y="Count",
            color="Gesture",
            template="plotly_dark",
            title="Gesture Frequency Analysis"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        pie = px.pie(
            frequency,
            names="Gesture",
            values="Count",
            hole=0.4,
            template="plotly_dark",
            title="Gesture Distribution"
        )

        st.plotly_chart(
            pie,
            use_container_width=True
        )

        timeline = df.copy()

        timeline["timestamp"] = pd.to_datetime(
            timeline["timestamp"]
        )

        fig = px.scatter(
            timeline,
            x="timestamp",
            y="gesture",
            color="hand",
            hover_data=["fingers"],
            template="plotly_dark",
            title="Gesture Timeline"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader(
            "Complete Gesture History"
        )

        st.dataframe(
            df.iloc[::-1],
            use_container_width=True
        )

        a, b = st.columns(2)

        with a:

            st.download_button(
                "Download Gesture History",
                df.to_csv(index=False),
                file_name="gesture_history.csv",
                mime="text/csv"
            )

        with b:

            st.download_button(
                "Download Gesture Analytics",
                frequency.to_csv(index=False),
                file_name="gesture_analytics.csv",
                mime="text/csv"
            )

        if st.button(
            "🔊 Speak Gesture Summary"
        ):

            speak_text(
                f"There are {len(df)} recorded gesture events "
                f"and {df['gesture'].nunique()} unique gestures. "
                f"The most frequent gesture is "
                f"{frequency.iloc[0]['Gesture']}."
            )


# =========================
# VOICE ASSISTANT
# =========================

elif page == "Voice Assistant":

    render_voice_assistant()


# =========================
# VOICE HISTORY
# =========================

elif page == "Voice History":

    render_voice_history()


# =========================
# SYSTEM INFORMATION
# =========================

elif page == "Visual AI Assistant":

    render_visual_assistant()


# =========================
# VISUAL AI HISTORY
# =========================

elif page == "Visual AI History":

    render_visual_history()


# =========================
# SYSTEM INFORMATION
# =========================

elif page == "System Information":

    st.title("⚙️ System Information")

    st.write(
        "Visual AI Model: SmolVLM-500M-Instruct"
    )

    st.write(
        "Visual AI Framework: Hugging Face Transformers"
    )

    st.write(
        "Visual Processing: Local GPU with CPU fallback"
    )

    st.write(
        "Application Version: 4.0"
    )

    st.write(
        "Object Detection: YOLO11 Nano"
    )

    st.write(
        "Document OCR: EasyOCR"
    )

    st.write(
        "Hand Tracking: MediaPipe"
    )

    st.write(
        "Gesture Classification: Landmark-based rules"
    )

    st.write(
        "Speech Recognition: Faster Whisper Base"
    )

    st.write(
        "Text-to-Speech: pyttsx3"
    )

    st.write(
        "Voice Command Engine: Rule-based intent recognition"
    )

    st.write(
        "Supported Voice Commands:",
        sum(
            len(commands)
            for commands in COMMAND_GROUPS.values()
        )
    )

    st.write(
        "PyTorch Version:",
        torch.__version__
    )

    st.write(
        "OpenCV Version:",
        cv2.__version__
    )

    st.write(
        "Processing Device:",
        get_device()
    )

    st.write(
        "CUDA Available:",
        torch.cuda.is_available()
    )

    st.write(
        "CUDA Version:",
        torch.version.cuda
    )

    if torch.cuda.is_available():

        properties = (
            torch.cuda.get_device_properties(0)
        )

        st.success(
            "NVIDIA GPU is available."
        )

        st.write(
            "GPU Name:",
            torch.cuda.get_device_name(0)
        )

        st.metric(
            "GPU Memory",
            f"{properties.total_memory / 1024**3:.2f} GB"
        )

    else:

        st.warning(
            "PyTorch is using the CPU."
        )

    st.caption(
        "Whisper uses CPU INT8 processing. "
        "GPU acceleration applies to compatible PyTorch models."
    )

    if st.button(
        "🔊 Speak System Information"
    ):

        result = process_command(
            "GPU information"
        )

        speak_text(
            result["response"]
        )


# =========================
# FOOTER
# =========================

st.divider()

st.caption(
    "OmniVision AI V4.0 | YOLO11 | EasyOCR | "
    "MediaPipe | Faster Whisper | PyTorch | Streamlit"
)
