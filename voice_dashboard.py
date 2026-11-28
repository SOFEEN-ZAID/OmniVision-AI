
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime

from voice_engine import (
    transcribe_audio,
    announce,
    clear_announcements,
    get_announcer
)

from voice_assistant import (
    process_command,
    COMMAND_GROUPS
)


def initialize_voice_state():

    defaults = {
        "voice_history": [],
        "voice_transcription": None,
        "voice_response": None,
        "voice_command": "",
        "voice_rate": 165,
        "voice_volume": 1.0,
        "voice_auto_speak": True
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


def get_context():

    ocr_result = st.session_state.get(
        "ocr_result"
    )

    document = ""
    records = []

    if ocr_result is not None:

        document = st.session_state.get(
            "ocr_text_saved",
            ocr_result[1]
        )

        records = ocr_result[2]

    previous = st.session_state.get(
        "voice_response"
    ) or {}

    return {
        "document_text": document,
        "ocr_records": records,

        "detections": (
            st.session_state.get(
                "latest_detections",
                []
            )
        ),

        "detection_available": (
            st.session_state.get(
                "detection_available",
                False
            )
        ),

        "gesture_snapshot": (
            st.session_state.get(
                "gesture_snapshot"
            )
        ),

        "gesture_history": (
            st.session_state.get(
                "gesture_history",
                []
            )
        ),

        "last_response": previous.get(
            "response",
            ""
        )
    }


def execute_command(command):

    result = process_command(
        command,
        get_context()
    )

    action = result.get("action")

    if action == "change_rate":

        old_rate = st.session_state.voice_rate

        new_rate = max(
            100,
            min(
                220,
                old_rate + result["value"]
            )
        )

        st.session_state.voice_rate = new_rate

        result["response"] = (
            f"Speaking speed is now {new_rate}."
        )

    if action == "stop_speech":

        clear_announcements()

    st.session_state.voice_response = result

    st.session_state.voice_history.append({
        "timestamp": datetime.now().isoformat(
            sep=" ",
            timespec="seconds"
        ),
        "command": command,
        "intent": result["intent"],
        "response": result["response"]
    })

    st.session_state.voice_history = (
        st.session_state.voice_history[-500:]
    )

    should_speak = (
        st.session_state.voice_auto_speak
        or action == "repeat"
    )

    if should_speak and action != "stop_speech":

        announce(
            result["response"],
            rate=st.session_state.voice_rate,
            volume=st.session_state.voice_volume,
            cooldown=0
        )

    if action == "navigate":

        st.session_state.pending_page = (
            result["value"]
        )


def execute_typed_command():

    command = st.session_state.voice_command

    if command.strip():

        execute_command(command)


def update_rate():

    st.session_state.voice_rate = (
        st.session_state.voice_rate_widget
    )


def render_voice_assistant():

    initialize_voice_state()

    st.title(
        "🎙️ Advanced Voice Assistant"
    )

    st.caption(
        "62 voice commands with local AI speech recognition."
    )

    a, b, c = st.columns(3)

    a.metric("Voice Commands", 62)

    b.metric("Command Categories", 6)

    c.metric(
        "Commands Executed",
        len(st.session_state.voice_history)
    )

    with st.expander(
        "⚙️ Voice Settings",
        expanded=True
    ):

        language = st.selectbox(
            "Recognition language",
            ["Automatic", "English", "Hindi"]
        )

        st.session_state.voice_rate_widget = (
            st.session_state.voice_rate
        )

        st.slider(
            "Speaking speed",
            100,
            220,
            key="voice_rate_widget",
            on_change=update_rate
        )

        st.slider(
            "Volume",
            0.0,
            1.0,
            step=0.1,
            key="voice_volume"
        )

        st.checkbox(
            "Automatically speak responses",
            key="voice_auto_speak"
        )

        a, b = st.columns(2)

        with a:

            if st.button("Test Speaker"):

                announce(
                    "Assalamu Alaikum. "
                    "OmniVision AI is ready.",
                    rate=st.session_state.voice_rate,
                    volume=st.session_state.voice_volume,
                    cooldown=0
                )

        with b:

            if st.button("Clear Pending Speech"):

                clear_announcements()

                st.info(
                    "Pending speech cleared. "
                    "Current speech may finish."
                )

    language_code = {
        "Automatic": None,
        "English": "en",
        "Hindi": "hi"
    }[language]

    source = st.radio(
        "Input method",
        [
            "Microphone",
            "Upload Audio",
            "Type Command"
        ],
        horizontal=True
    )

    audio = None

    if source == "Microphone":

        audio = st.audio_input(
            "Record your voice command",
            sample_rate=16000
        )

    elif source == "Upload Audio":

        audio = st.file_uploader(
            "Upload audio",
            type=[
                "wav",
                "mp3",
                "m4a",
                "ogg",
                "flac"
            ]
        )

    if audio is not None:

        st.audio(audio)

        if st.button(
            "Transcribe Audio",
            type="primary"
        ):

            try:

                data = audio.getvalue()

                if len(data) > 20 * 1024 * 1024:

                    raise ValueError(
                        "Audio must be under 20 MB."
                    )

                with st.spinner(
                    "Whisper is recognizing speech..."
                ):

                    result = transcribe_audio(
                        data,
                        language_code
                    )

                st.session_state.voice_transcription = (
                    result
                )

                st.session_state.voice_command = (
                    result["text"]
                )

                if not result["text"]:

                    st.warning(
                        "No speech was recognized."
                    )

            except Exception as error:

                st.error(str(error))

    transcription = (
        st.session_state.voice_transcription
    )

    if transcription and source != "Type Command":

        a, b, c = st.columns(3)

        a.metric(
            "Language",
            transcription["language"].upper()
        )

        b.metric(
            "Language Probability",
            f"{transcription['language_probability']}%"
        )

        c.metric(
            "Processing Time",
            f"{transcription['processing_time']} sec"
        )

        with st.expander(
            "Transcription Segments"
        ):

            st.dataframe(
                pd.DataFrame(
                    transcription["segments"]
                ),
                use_container_width=True
            )

        st.download_button(
            "Download Transcription",
            transcription["text"],
            file_name="voice_transcription.txt",
            mime="text/plain"
        )

    st.subheader("Voice Command")

    st.text_area(
        "Review transcription or type a command",
        key="voice_command",
        height=100
    )

    st.button(
        "Execute Command",
        type="primary",
        on_click=execute_typed_command,
        disabled=not (
            st.session_state.voice_command.strip()
        )
    )

    result = st.session_state.voice_response

    if result:

        st.subheader("OmniVision AI Response")

        st.success(
            result["response"]
        )

        st.caption(
            "Intent: " + result["intent"]
        )

        if st.button("Speak Response Again"):

            announce(
                result["response"],
                rate=st.session_state.voice_rate,
                volume=st.session_state.voice_volume,
                cooldown=0
            )

    st.subheader("📚 Voice Command Library")

    category = st.selectbox(
        "Command category",
        list(COMMAND_GROUPS.keys())
    )

    columns = st.columns(2)

    for index, command in enumerate(
        COMMAND_GROUPS[category]
    ):

        with columns[index % 2]:

            st.button(
                command,
                key=f"command_{category}_{index}",
                use_container_width=True,
                on_click=execute_command,
                args=(command,)
            )

    if get_announcer().error:

        st.warning(
            "Speech engine: "
            + get_announcer().error
        )

    st.caption(
        "Audio recording requires your permission. "
        "Recognition runs locally after the model download. "
        "Navigation does not automatically start cameras."
    )


def render_voice_history():

    initialize_voice_state()

    st.title(
        "📊 Voice History and Analytics"
    )

    history = st.session_state.voice_history

    if not history:

        st.info(
            "Execute some voice commands first."
        )

        return

    df = pd.DataFrame(history)

    supported = (
        ~df["intent"].isin(
            ["unknown", "empty"]
        )
    ).mean() * 100

    a, b, c = st.columns(3)

    a.metric(
        "Total Commands",
        len(df)
    )

    b.metric(
        "Unique Intents",
        df["intent"].nunique()
    )

    c.metric(
        "Supported Commands",
        f"{supported:.1f}%"
    )

    frequency = (
        df["intent"]
        .value_counts()
        .reset_index()
    )

    frequency.columns = [
        "Intent",
        "Count"
    ]

    fig = px.bar(
        frequency,
        x="Intent",
        y="Count",
        color="Intent",
        template="plotly_dark",
        title="Voice Command Frequency"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    fig = px.pie(
        frequency,
        names="Intent",
        values="Count",
        hole=0.4,
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    timeline = df.copy()

    timeline["timestamp"] = pd.to_datetime(
        timeline["timestamp"]
    )

    fig = px.scatter(
        timeline,
        x="timestamp",
        y="intent",
        color="intent",
        hover_data=["command"],
        template="plotly_dark",
        title="Voice Command Timeline"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Conversation History")

    st.dataframe(
        df.iloc[::-1],
        use_container_width=True
    )

    st.download_button(
        "Download Voice History",
        df.to_csv(index=False),
        file_name="voice_history.csv",
        mime="text/csv"
    )

    st.download_button(
        "Download Voice Analytics",
        frequency.to_csv(index=False),
        file_name="voice_analytics.csv",
        mime="text/csv"
    )

    confirm = st.checkbox(
        "Confirm clearing voice history"
    )

    if st.button(
        "Clear Voice History",
        disabled=not confirm
    ):

        st.session_state.voice_history = []

        st.session_state.voice_response = None

        st.session_state.voice_transcription = None

        st.session_state.voice_command = ""

        st.rerun()
