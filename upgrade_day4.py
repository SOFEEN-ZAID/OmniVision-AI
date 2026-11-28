
from pathlib import Path
import ast
import shutil


ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

BACKUP = ROOT / "app_day3_backup.py"

VISUAL_DASHBOARD = ROOT / "visual_dashboard.py"

VISUAL_ENGINE = ROOT / "visual_engine.py"


def replace_required(source, old, new):

    count = source.count(old)

    if count != 1:

        raise RuntimeError(
            f"Expected one matching section, found {count}: "
            f"{old[:100]}"
        )

    return source.replace(old, new, 1)


def upgrade():

    print("=" * 50)

    print("OMNIVISION AI - DAY 4 UPGRADER")

    print("=" * 50)

    required_files = [
        APP,
        BACKUP,
        VISUAL_DASHBOARD,
        VISUAL_ENGINE
    ]

    for file in required_files:

        if not file.exists():

            raise FileNotFoundError(
                f"Missing required file: {file.name}"
            )

    # Read the current working application.

    source = APP.read_text(encoding="utf-8-sig")

    if "from visual_dashboard import" in source:

        print("Day 4 integration already exists.")

        return

    # Check the original Python syntax.

    ast.parse(source)

    # Add the new visual dashboard imports.

    source = replace_required(
        source,
        "initialize_voice_state\n)",
        """initialize_voice_state
)

from visual_dashboard import (
    render_visual_assistant,
    render_visual_history,
    initialize_visual_state
)"""
    )

    print("[OK] Visual dashboard imports added.")

    # Initialize Day 4 session state.

    source = replace_required(
        source,
        "\ninitialize_voice_state()\n",
        """
initialize_voice_state()
initialize_visual_state()
"""
    )

    print("[OK] Visual session state added.")

    # Add the new sidebar pages.

    source = replace_required(
        source,
        '''    "Voice History",
    "System Information"
]''',
        '''    "Voice History",
    "Visual AI Assistant",
    "Visual AI History",
    "System Information"
]'''
    )

    print("[OK] Visual navigation pages added.")

    # Connect the visual dashboard pages.

    source = replace_required(
        source,
        'elif page == "System Information":',
        '''elif page == "Visual AI Assistant":

    render_visual_assistant()


# =========================
# VISUAL AI HISTORY
# =========================

elif page == "Visual AI History":

    render_visual_history()


# =========================
# SYSTEM INFORMATION
# =========================

elif page == "System Information":'''
    )

    print("[OK] Visual pages connected.")

    # Update application version.

    source = source.replace(
        'st.sidebar.caption("Version 3.0")',
        'st.sidebar.caption("Version 4.0")'
    )

    source = source.replace(
        "st.sidebar.progress(3 / 6)",
        "st.sidebar.progress(4 / 6)"
    )

    source = source.replace(
        "Development Stage 3 of 6",
        "Development Stage 4 of 6"
    )

    source = source.replace(
        "OmniVision AI V3.0",
        "OmniVision AI V4.0"
    )

    source = source.replace(
        'd.metric("Version", "3.0")',
        'd.metric("Version", "4.0")'
    )

    source = source.replace(
        "Application Version: 3.0",
        "Application Version: 4.0"
    )

    print("[OK] Application version updated.")

    # Add the visual AI feature cards to Home.

    source = replace_required(
        source,
        "    features = [",
        '''    features = [
        (
            "🧠 Local AI Visual Assistant",
            "Image understanding and visual question answering."
        ),
        (
            "📊 Visual AI Analytics",
            "Visual analysis history and performance reports."
        ),'''
    )

    print("[OK] Home page feature cards added.")

    # Add model information to System Information.

    source = replace_required(
        source,
        '    st.title("⚙️ System Information")',
        '''    st.title("⚙️ System Information")

    st.write(
        "Visual AI Model: SmolVLM-500M-Instruct"
    )

    st.write(
        "Visual AI Framework: Hugging Face Transformers"
    )

    st.write(
        "Visual Processing: Local GPU with CPU fallback"
    )'''
    )

    print("[OK] System information updated.")

    # Release the visual model when leaving visual pages.

    source = replace_required(
        source,
        'page = st.sidebar.radio(\n',
        'page = st.sidebar.radio(\n'
    )

    sidebar_end = '''    key="navigation"
)'''

    source = replace_required(
        source,
        sidebar_end,
        '''    key="navigation"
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
'''
    )

    print("[OK] GPU memory management added.")

    # Validate the complete generated application.

    ast.parse(source)

    ast.parse(
        VISUAL_DASHBOARD.read_text(encoding="utf-8-sig")
    )

    ast.parse(
        VISUAL_ENGINE.read_text(encoding="utf-8-sig")
    )

    # Save another copy of the current application.

    shutil.copy2(
        APP,
        ROOT / "app_before_day4_upgrade.py"
    )

    # Replace app.py only after successful validation.

    temporary = ROOT / "app_day4_temp.py"

    temporary.write_text(
        source,
        encoding="utf-8"
    )

    temporary.replace(APP)

    print("[OK] Python syntax validated.")

    print("[OK] Complete app.py generated.")

    print()

    print("=" * 50)

    print("DAY 4 UPGRADE SUCCESSFUL")

    print("=" * 50)

    print("Previous application backed up.")

    print("Existing AI modules preserved in source.")

    print()

    print("Run:")

    print("python -m streamlit run app.py")


if __name__ == "__main__":

    try:

        upgrade()

    except Exception as error:

        print()

        print("[UPGRADE ERROR]", error)

        print("Upgrade stopped. Check the error above.")
