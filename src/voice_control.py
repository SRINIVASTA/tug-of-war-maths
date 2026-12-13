import json
import os
import streamlit as st
import streamlit.components.v1 as components

try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except ImportError:
    genai = None
    HAS_GENAI = False

DEFAULT_STREAMS = (
    "Brain Training - Logical Reasoning & IQ Puzzles",
    "Class 1 (Add & Subtract ≤ 10)",
    "Class 2-5 (Operations & Mult/Div)",
    "Class 6-8 (Percentages & Algebra)",
    "Class 9-10 (Quadratics, Coord Geometry & Trig)",
    "Inter - MPC (Calculus, Matrices & Trig)",
    "Inter - BiPC (Genetics, pH & Bio-Calculations)",
    "Inter - MEC / CEC (Commerce, Economics & Stats)",
    "Entrance - EAPCET / JEE (Vectors, Limits & Complex)",
    "Competitive - GATE (Engg Math & Aptitude)",
    "B.Tech - CSE / IT (Discrete Math, Binary & Big-O)",
    "B.Tech - ECE / EEE (Circuits, Signals & Laplace)",
    "B.Tech - Mechanical (Thermo, Fluids & Mechanics)",
    "B.Tech - Civil (Structures, Concrete & Geotech)",
)

DEFAULT_WIN_OPTIONS = (3, 5, 7, 10, 20, 50)


def sync_voice_params(streams: tuple, win_options: tuple) -> None:
    """Stores available streams and win options for Python-side voice matching."""
    st.session_state["_voice_streams"] = list(streams)
    st.session_state["_voice_win_options"] = list(win_options)


def _get_api_key() -> str:
    """Checks session_state password box first, then Streamlit secrets or env vars."""
    if st.session_state.get("user_gemini_api_key"):
        return st.session_state["user_gemini_api_key"].strip()
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"].strip()
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "").strip()


def _parse_audio_with_gemini(audio_bytes: bytes, api_key: str) -> tuple[dict, str]:
    """Uses Gemini Flash to parse spoken classroom commands into structured JSON."""
    if not HAS_GENAI:
        return {}, "google-genai package is not installed"
    if not api_key:
        return {}, "API key is empty"

    client = genai.Client(api_key=api_key)
    streams = st.session_state.get("_voice_streams", list(DEFAULT_STREAMS))
    win_opts = st.session_state.get("_voice_win_options", list(DEFAULT_WIN_OPTIONS))

    prompt = f"""
    Listen to this voice command from a maths/engineering quiz game.
    Return ONLY a valid JSON object with one of these keys:
    - {{"stream_index": <int 0 to {len(streams)-1}>}} if they named a curriculum stream from {streams}
    - {{"win_index": <int 0 to {len(win_opts)-1}>}} if they asked for a number of questions from {win_opts}
    - {{"team": "A" or "B", "answer": "<spoken answer>"}} if they are answering a question for Team A (left) or Team B (right)
    - {{"action": "reset"}} if they said reset/restart/new match
    - {{"action": "csv"}} if they said csv/export/download report
    Return {{}} if unclear.
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                prompt,
            ],
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        return json.loads(response.text), ""
    except Exception as e:
        return {}, str(e)
def inject_voice_control() -> None:
    """Renders a password box for GEMINI_API_KEY and a native mic widget without touching app.py."""
    col_mic, col_key = st.columns([3, 1])

    with col_key:
        st.text_input(
            "🔑 Gemini API Key",
            type="password",
            key="user_gemini_api_key",
            placeholder="AIza...",
            help="Paste your Google Gemini API key to enable voice control.",
        )

    with col_mic:
        audio_val = st.audio_input(
            "🎙️ Voice Command (Stream, Questions, Team A/B Answer, Reset)",
            key="arena_native_mic",
        )

    if audio_val is not None:
        audio_bytes = audio_val.getvalue()
        last_hash = st.session_state.get("_last_voice_hash")
        curr_hash = hash(audio_bytes)

        if curr_hash != last_hash:
            st.session_state["_last_voice_hash"] = curr_hash
            api_key = _get_api_key()

            if not api_key:
                st.toast("⚠️ Please enter your Gemini API Key in the password box first.", icon="🔑")
                return

            with st.spinner("🎧 Processing voice command..."):
                cmd, err = _parse_audio_with_gemini(audio_bytes, api_key)

            if err:
                st.toast(f"⚠️ Voice Error: {err}", icon="🎙️")
                return

            if not cmd:
                st.toast("⚠️ Could not understand voice command.", icon="🎙️")
                return

            # 1. Directly update st.session_state.stream (read by app.py's selectbox index)
            if "stream_index" in cmd:
                streams = st.session_state.get("_voice_streams", list(DEFAULT_STREAMS))
                idx = cmd["stream_index"]
                if 0 <= idx < len(streams):
                    target_stream = streams[idx]
                    st.session_state.stream = target_stream
                    # Also reset match state cleanly if already initialized
                    if "seen_a" in st.session_state:
                        st.session_state.rope_pos = 0
                        st.session_state.team_a_score = 0
                        st.session_state.team_b_score = 0
                        st.session_state.q_count_a = 0
                        st.session_state.q_count_b = 0
                        st.session_state.seen_a = set()
                        st.session_state.seen_b = set()
                        st.session_state.celebrated = False
                        del st.session_state["prob_a"]
                        del st.session_state["prob_b"]
                    st.toast(f"✅ Switched stream to {target_stream}", icon="🎙️")
                    st.rerun()

            # 2. Directly update st.session_state.win_threshold (read by app.py's selectbox index)
            elif "win_index" in cmd:
                win_opts = st.session_state.get("_voice_win_options", list(DEFAULT_WIN_OPTIONS))
                idx = cmd["win_index"]
                if 0 <= idx < len(win_opts):
                    target_win = win_opts[idx]
                    st.session_state.win_threshold = target_win
                    if "seen_a" in st.session_state:
                        st.session_state.rope_pos = 0
                        st.session_state.team_a_score = 0
                        st.session_state.team_b_score = 0
                        st.session_state.q_count_a = 0
                        st.session_state.q_count_b = 0
                        st.session_state.seen_a = set()
                        st.session_state.seen_b = set()
                        st.session_state.celebrated = False
                        del st.session_state["prob_a"]
                        del st.session_state["prob_b"]
                    st.toast(f"✅ Set match to {target_win} questions", icon="🎙️")
                    st.rerun()

            # 3. Click Reset, CSV, or Team A/B answer buttons
            else:
                payload = json.dumps(cmd)
                components.html(f"""
                <script>
                (function() {{
                    const cmd = {payload};
                    const doc = window.parent.document;
                    const half = window.parent.innerWidth / 2;

                    if (cmd.action === "reset") {{
                        for (let b of doc.querySelectorAll('button')) {{
                            if ((b.innerText || "").toLowerCase().includes("reset")) {{ b.click(); break; }}
                        }}
                    }} else if (cmd.action === "csv") {{
                        for (let b of doc.querySelectorAll('button, a')) {{
                            if ((b.innerText || "").toLowerCase().includes("csv")) {{ b.click(); break; }}
                        }}
                    }} else if (cmd.team && cmd.answer) {{
                        const target = String(cmd.answer).trim().toLowerCase().replace(/\\s+/g, "");
                        for (let b of doc.querySelectorAll('button')) {{
                            const lbl = (b.innerText || "").trim().toLowerCase().replace(/\\s+/g, "");
                            if (!lbl || lbl.includes("reset") || lbl.includes("csv")) continue;
                            const r = b.getBoundingClientRect();
                            if (r.width === 0 || r.height === 0) continue;
                            const isLeft = (r.left + r.width / 2) < half;
                            if (cmd.team === "A" && !isLeft) continue;
                            if (cmd.team === "B" && isLeft) continue;
                            if (lbl === target || lbl.includes(target)) {{ b.click(); break; }}
                        }}
                    }}
                }})();
                </script>
                """, height=0, width=0)
