
import hashlib
from datetime import datetime

import streamlit as st
import pandas as pd
import plotly.express as px

from PIL import Image, ImageOps

from visual_engine import (
    MODEL_ID,
    VISUAL_PROMPTS,
    analyze_image,
    get_visual_status,
    release_visual_model
)

from voice_engine import (
    announce,
    transcribe_audio,
    get_announcer
)


def initialize_visual_state():

    defaults = {
        "visual_history": [],
        "visual_result": None,
        "visual_question": "",
        "visual_image_id": None,
        "visual_conversation": [],
        "visual_auto_speak": True,
        "visual_save_history": False
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


def read_visual_image(uploaded):

    if uploaded.size > 15 * 1024 * 1024:
        raise ValueError("Maximum image size is 15 MB.")

    uploaded.seek(0)

    image = Image.open(uploaded)

    if image.width * image.height > 40000000:
        raise ValueError("Image resolution is too large.")

    image = ImageOps.exif_transpose(image).convert("RGB")

    image.thumbnail((1920, 1920))

    return image


def speak_visual_answer(answer):

    queued = announce(
        answer,
        rate=st.session_state.get("voice_rate", 165),
        volume=st.session_state.get("voice_volume", 1.0),
        cooldown=0
    )

    if not queued:
        st.warning("Speech queue is busy. Try again.")


def select_visual_prompt(prompt):

    st.session_state.visual_question = prompt


def run_visual_analysis(
    image,
    question,
    device,
    max_tokens
):

    st.session_state.visual_result = None

    with st.spinner("OmniVision AI is analyzing your image..."):

        result = analyze_image(
            image,
            question,
            device_preference=device,
            max_tokens=max_tokens
        )

    st.session_state.visual_result = result

    event = {
        "timestamp": datetime.now().isoformat(
            sep=" ",
            timespec="seconds"
        ),
        "question": result["question"],
        "answer": result["answer"],
        "device": result["device"],
        "processing_time": result["processing_time"]
    }

    if st.session_state.visual_save_history:

        st.session_state.visual_history.append(event)

        st.session_state.visual_history = (
            st.session_state.visual_history[-200:]
        )

    st.session_state.visual_conversation.append(event)

    st.session_state.visual_conversation = (
        st.session_state.visual_conversation[-20:]
    )

    if st.session_state.visual_auto_speak:

        speak_visual_answer(result["answer"])


# =====================================
# VISUAL AI ASSISTANT
# =====================================

def render_visual_assistant():

    initialize_visual_state()

    st.title("🧠 Local AI Visual Assistant")

    st.caption(
        "Advanced multimodal intelligence powered by SmolVLM."
    )

    status = get_visual_status()

    a, b, c, d = st.columns(4)

    a.metric("AI Model", "SmolVLM 500M")

    b.metric(
        "GPU Available",
        "Yes" if status["cuda_available"] else "No"
    )

    c.metric(
        "Model Status",
        "Loaded" if status["loaded"] else "Ready"
    )

    d.metric(
        "Saved Analyses",
        len(st.session_state.visual_history)
    )

    st.info(
        "Local image analysis without paid APIs. "
        "AI answers may contain mistakes."
    )

    # =====================================
    # SETTINGS
    # =====================================

    with st.expander("⚙️ Visual AI Settings", expanded=True):

        device = st.selectbox(
            "Processing Device",
            ["Auto", "CPU"]
        )

        response_length = st.selectbox(
            "Response Length",
            ["Short", "Balanced", "Detailed"],
            index=1
        )

        max_tokens = {
            "Short": 64,
            "Balanced": 128,
            "Detailed": 256
        }[response_length]

        st.checkbox(
            "Automatically speak AI answers",
            key="visual_auto_speak"
        )

        st.checkbox(
            "Save questions and answers to visual history",
            key="visual_save_history"
        )

        st.caption(
            "History is session-based. Images are not "
            "saved to the history."
        )

        if st.button("Release Visual AI Model Memory"):

            release_visual_model()

            st.success("Visual model memory released.")

    # =====================================
    # IMAGE INPUT
    # =====================================

    st.subheader("📷 Image Input")

    source = st.radio(
        "Select Image Source",
        ["Upload Image", "Capture Using Camera"],
        horizontal=True
    )

    if source == "Upload Image":

        uploaded = st.file_uploader(
            "Upload an image",
            type=["jpg", "jpeg", "png"],
            key="visual_upload"
        )

    else:

        uploaded = st.camera_input(
            "Capture an image using your camera",
            key="visual_camera"
        )

    if uploaded is None:

        st.info("Upload or capture an image to continue.")

        return

    try:

        image = read_visual_image(uploaded)

    except Exception as error:

        st.error(str(error))

        return

    image_id = hashlib.sha256(
        uploaded.getvalue()
    ).hexdigest()

    if st.session_state.visual_image_id != image_id:

        st.session_state.visual_image_id = image_id

        st.session_state.visual_result = None

        st.session_state.visual_conversation = []

        st.session_state.visual_question = ""

    st.image(
        image,
        caption="Selected image",
        use_container_width=True
    )

    # =====================================
    # QUICK ANALYSIS TOOLS
    # =====================================

    st.subheader("⚡ Quick AI Analysis Tools")

    columns = st.columns(3)

    for index, (name, prompt) in enumerate(
        VISUAL_PROMPTS.items()
    ):

        with columns[index % 3]:

            st.button(
                name,
                key=f"visual_tool_{index}",
                use_container_width=True,
                on_click=select_visual_prompt,
                args=(prompt,)
            )

    # =====================================
    # VOICE QUESTION
    # =====================================

    with st.expander("🎙️ Ask Using Your Voice"):

        audio = st.audio_input(
            "Record your visual question",
            sample_rate=16000,
            key="visual_audio"
        )

        if audio is not None:

            st.audio(audio)

            if st.button("Transcribe Visual Question"):

                try:

                    if audio.size > 20 * 1024 * 1024:
                        raise ValueError("Audio is too large.")

                    with st.spinner("Recognizing your question..."):

                        transcription = transcribe_audio(
                            audio.getvalue(),
                            language="en"
                        )

                    if transcription["text"]:

                        st.session_state.visual_question = (
                            transcription["text"]
                        )

                        st.success("Question recognized.")

                    else:

                        st.warning("No speech recognized.")

                except Exception as error:

                    st.error(str(error))

    # =====================================
    # CUSTOM QUESTIONS
    # =====================================

    st.subheader("💬 Ask OmniVision AI")

    question = st.text_area(
        "Enter your question",
        key="visual_question",
        height=100,
        max_chars=1000,
        placeholder="What can you see in this image?"
    )

    a, b = st.columns(2)

    with a:

        analyze = st.button(
            "🧠 Analyze Image",
            type="primary",
            use_container_width=True,
            disabled=not question.strip()
        )

    with b:

        describe = st.button(
            "✨ Auto Describe Scene",
            use_container_width=True
        )

    if analyze or describe:

        selected_question = (
            VISUAL_PROMPTS["Describe Scene"]
            if describe else question
        )

        try:

            run_visual_analysis(
                image,
                selected_question,
                device,
                max_tokens
            )

        except Exception as error:

            st.error(f"Visual AI error: {error}")

    # =====================================
    # AI RESPONSE
    # =====================================

    result = st.session_state.visual_result

    if result:

        st.divider()

        st.subheader("🤖 OmniVision AI Response")

        st.caption("Question: " + result["question"])

        st.success(result["answer"])

        a, b, c = st.columns(3)

        a.metric(
            "Processing Time",
            f"{result['processing_time']} sec"
        )

        b.metric("Device", result["device"])

        c.metric(
            "AI Resolution",
            f"{result['image_width']} x "
            f"{result['image_height']}"
        )

        if result["cpu_fallback"]:

            st.warning(
                "GPU inference failed. CPU fallback was used."
            )

        a, b = st.columns(2)

        with a:

            if st.button(
                "🔊 Speak AI Answer",
                use_container_width=True
            ):

                speak_visual_answer(result["answer"])

        with b:

            report = (
                "OMNIVISION AI VISUAL REPORT\n\n"
                f"Model: {MODEL_ID}\n"
                f"Question: {result['question']}\n\n"
                f"Answer: {result['answer']}\n\n"
                f"Device: {result['device']}\n"
                f"Processing time: "
                f"{result['processing_time']} seconds\n\n"
                "AI-generated answers may be inaccurate."
            )

            st.download_button(
                "Download AI Report",
                report,
                file_name="visual_ai_report.txt",
                mime="text/plain",
                use_container_width=True
            )

    # =====================================
    # CURRENT IMAGE CONVERSATION
    # =====================================

    conversation = st.session_state.visual_conversation

    if conversation:

        st.subheader("💬 Current Image Conversation")

        for event in conversation:

            with st.chat_message("user"):

                st.write(event["question"])

            with st.chat_message("assistant"):

                st.write(event["answer"])

        if st.button("Clear Current Conversation"):

            st.session_state.visual_conversation = []

            st.session_state.visual_result = None

            st.rerun()

        st.caption(
            "Each question is processed independently "
            "using the current image."
        )

    if get_announcer().error:

        st.warning(
            "Speech engine: " + get_announcer().error
        )


# =====================================
# VISUAL HISTORY AND ANALYTICS
# =====================================

def render_visual_history():

    initialize_visual_state()

    st.title("📊 Visual AI History and Analytics")

    history = st.session_state.visual_history

    if not history:

        st.info(
            "Enable visual history in Visual AI Settings "
            "and analyze an image first."
        )

        return

    df = pd.DataFrame(history)

    a, b, c, d = st.columns(4)

    a.metric("Total Analyses", len(df))

    b.metric(
        "Average Processing Time",
        f"{df['processing_time'].mean():.2f}s"
    )

    c.metric(
        "GPU Analyses",
        int((df["device"] == "CUDA").sum())
    )

    d.metric(
        "CPU Analyses",
        int((df["device"] == "CPU").sum())
    )

    st.subheader("Processing Performance")

    chart_df = df.copy()

    chart_df["Analysis"] = range(1, len(df) + 1)

    fig = px.line(
        chart_df,
        x="Analysis",
        y="processing_time",
        color="device",
        markers=True,
        template="plotly_dark",
        title="Visual AI Processing Time"
    )

    st.plotly_chart(fig, use_container_width=True)

    counts = df["device"].value_counts().reset_index()

    counts.columns = ["Device", "Count"]

    fig = px.pie(
        counts,
        names="Device",
        values="Count",
        hole=0.4,
        template="plotly_dark",
        title="GPU vs CPU Usage"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Complete Analysis History")

    st.dataframe(
        df.iloc[::-1],
        use_container_width=True
    )

    st.download_button(
        "Download Visual History CSV",
        df.to_csv(index=False),
        file_name="visual_ai_history.csv",
        mime="text/csv"
    )

    confirm = st.checkbox("Confirm clearing visual history")

    if st.button(
        "Clear Visual History",
        disabled=not confirm
    ):

        st.session_state.visual_history = []

        st.session_state.visual_conversation = []

        st.session_state.visual_result = None

        st.rerun()

    st.caption(
        "History is stored only in the current session."
    )
