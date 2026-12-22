import time
import pandas as pd
import streamlit as st
from src.engine import MathEngine, MathProblem
from src.ui_components import inject_kiosk_css, render_arena_svg, render_footer
from src.voice_control import inject_voice_control, sync_voice_params

st.set_page_config(
    page_title="Tug-of-War Maths & Engineering Arena",
    page_icon="🪢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_kiosk_css()

STREAMS = (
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

WIN_OPTIONS = (3, 5, 7, 10, 20, 50)


def generate_unique_problem(stream: str, seen_set: set, max_attempts: int = 200) -> MathProblem:
    """Generates a problem guaranteed not to repeat any question in seen_set."""
    prob = MathEngine.generate(stream)
    for _ in range(max_attempts):
        if prob.question not in seen_set:
            seen_set.add(prob.question)
            return prob
        prob = MathEngine.generate(stream)
    seen_set.add(prob.question)
    return prob


def init_session() -> None:
    if "stream" not in st.session_state:
        st.session_state.stream = STREAMS[0]
    if "win_threshold" not in st.session_state:
        st.session_state.win_threshold = 5
    if "rope_pos" not in st.session_state:
        st.session_state.rope_pos = 0
    if "team_a_score" not in st.session_state:
        st.session_state.team_a_score = 0
    if "team_b_score" not in st.session_state:
        st.session_state.team_b_score = 0
    if "q_count_a" not in st.session_state:
        st.session_state.q_count_a = 0
    if "q_count_b" not in st.session_state:
        st.session_state.q_count_b = 0
    if "seen_a" not in st.session_state:
        st.session_state.seen_a = set()
    if "seen_b" not in st.session_state:
        st.session_state.seen_b = set()
    if "celebrated" not in st.session_state:
        st.session_state.celebrated = False
    if "prob_a" not in st.session_state:
        st.session_state.prob_a = generate_unique_problem(
            st.session_state.stream, st.session_state.seen_a
        )
        st.session_state.start_a = time.time()
    if "prob_b" not in st.session_state:
        st.session_state.prob_b = generate_unique_problem(
            st.session_state.stream, st.session_state.seen_b
        )
        st.session_state.start_b = time.time()
    if "logs" not in st.session_state:
        st.session_state.logs = []


def reset_match(new_stream: str) -> None:
    if st.session_state.stream != new_stream:
        st.session_state.stream = new_stream
    st.session_state.rope_pos = 0
    st.session_state.team_a_score = 0
    st.session_state.team_b_score = 0
    st.session_state.q_count_a = 0
    st.session_state.q_count_b = 0
    st.session_state.seen_a = set()
    st.session_state.seen_b = set()
    st.session_state.celebrated = False
    st.session_state.prob_a = generate_unique_problem(
        new_stream, st.session_state.seen_a
    )
    st.session_state.prob_b = generate_unique_problem(
        new_stream, st.session_state.seen_b
    )
    st.session_state.start_a = time.time()
    st.session_state.start_b = time.time()


def on_dropdown_change() -> None:
    reset_match(st.session_state.stream)


def handle_answer(team: str, selected: str) -> None:
    now = time.time()
    max_q = st.session_state.win_threshold

    if team == "A":
        if st.session_state.q_count_a >= max_q:
            return
        prob = st.session_state.prob_a
        elapsed = round(now - st.session_state.start_a, 2)
        is_correct = selected == prob.answer
        st.session_state.q_count_a += 1
        if is_correct:
            st.session_state.rope_pos -= 1
            st.session_state.team_a_score += 1
        if st.session_state.q_count_a < max_q:
            st.session_state.prob_a = generate_unique_problem(
                st.session_state.stream, st.session_state.seen_a
            )
            st.session_state.start_a = now
    else:
        if st.session_state.q_count_b >= max_q:
            return
        prob = st.session_state.prob_b
        elapsed = round(now - st.session_state.start_b, 2)
        is_correct = selected == prob.answer
        st.session_state.q_count_b += 1
        if is_correct:
            st.session_state.rope_pos += 1
            st.session_state.team_b_score += 1
        if st.session_state.q_count_b < max_q:
            st.session_state.prob_b = generate_unique_problem(
                st.session_state.stream, st.session_state.seen_b
            )
            st.session_state.start_b = now

    if is_correct:
        st.toast(f"✅ Team {team}: Correct! (+1 Pull)", icon="🔥")
    else:
        st.toast(f"❌ Team {team}: Wrong! Correct: {prob.answer}", icon="⚠️")

    st.session_state.logs.append(
        {
            "Team": f"Team {team}",
            "Question_No": (
                st.session_state.q_count_a if team == "A" else st.session_state.q_count_b
            ),
            "Stream": st.session_state.stream,
            "Topic": prob.topic,
            "Question": prob.question,
            "Selected": selected,
            "Correct_Answer": prob.answer,
            "Is_Correct": is_correct,
            "Response_Time_Sec": elapsed,
        }
    )


init_session()
sync_voice_params(STREAMS, WIN_OPTIONS)
inject_voice_control()

# --- TOP CONTROL BAR ---
ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4 = st.columns((4, 2, 1.5, 2))

with ctrl_col1:
    with st.popover(f"📚 {st.session_state.stream}", use_container_width=True):
        for s_item in STREAMS:
            if st.button(s_item, key=f"btn_stream_{s_item}", use_container_width=True):
                reset_match(s_item)
                st.rerun()

with ctrl_col2:
    with st.popover(f"🎯 {st.session_state.win_threshold} Questions / Team", use_container_width=True):
        for w_item in WIN_OPTIONS:
            if st.button(f"{w_item} Questions / Team", key=f"btn_win_{w_item}", use_container_width=True):
                st.session_state.win_threshold = w_item
                reset_match(st.session_state.stream)
                st.rerun()

with ctrl_col3:
    if st.button("🔄 Reset", use_container_width=True):
        reset_match(st.session_state.stream)
        st.rerun()

with ctrl_col4:
    if st.session_state.logs:
        csv_data = pd.DataFrame(st.session_state.logs).to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 CSV Report",
            data=csv_data,
            file_name="tug_of_war_telemetry.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.button("📥 CSV (0)", disabled=True, use_container_width=True)

# --- DYNAMIC SVG TUG-OF-WAR ARENA ---
max_q = st.session_state.win_threshold
render_arena_svg(
    rope_pos=st.session_state.rope_pos,
    win_threshold=max_q,
    team_a_name=f"TEAM A ({st.session_state.team_a_score}/{max_q})",
    team_b_name=f"TEAM B ({st.session_state.team_b_score}/{max_q})",
)

# --- MATCH COMPLETION & VICTORY CHECK ---
a_done = st.session_state.q_count_a >= max_q
b_done = st.session_state.q_count_b >= max_q
a_rem = max_q - st.session_state.q_count_a
b_rem = max_q - st.session_state.q_count_b

# Ends when both teams finish all N questions OR one team has an insurmountable lead
a_unbeatable = st.session_state.team_a_score > st.session_state.team_b_score + b_rem
b_unbeatable = st.session_state.team_b_score > st.session_state.team_a_score + a_rem
match_over = (a_done and b_done) or a_unbeatable or b_unbeatable

if match_over:
    if not st.session_state.celebrated:
        st.balloons()
        st.session_state.celebrated = True
    if st.session_state.team_a_score > st.session_state.team_b_score:
        st.success(
            f"🏆 **TEAM A WINS ({st.session_state.team_a_score} vs {st.session_state.team_b_score})!** Click **Reset** to play again."
        )
    elif st.session_state.team_b_score > st.session_state.team_a_score:
        st.success(
            f"🏆 **TEAM B WINS ({st.session_state.team_b_score} vs {st.session_state.team_a_score})!** Click **Reset** to play again."
        )
    else:
        st.info(
            f"🤝 **MATCH TIED ({st.session_state.team_a_score} – {st.session_state.team_b_score})!** Click **Reset** to play again."
        )

else:
    col_a, col_b = st.columns(2)

    # TEAM A PANEL
    with col_a:
        if a_done:
            st.info(f"✅ **Team A finished all {max_q} questions!** Waiting for Team B...")
        else:
            pa = st.session_state.prob_a
            q_num_a = st.session_state.q_count_a + 1
            st.markdown(
                f'<div class="question-box">🔵 [Q {q_num_a}/{max_q}] {pa.question}</div>',
                unsafe_allow_html=True,
            )
            a_r1c1, a_r1c2 = st.columns(2)
            with a_r1c1:
                if st.button(f"A) {pa.choices[0]}", key="a_opt_0", use_container_width=True):
                    handle_answer("A", pa.choices[0])
                    st.rerun()
            with a_r1c2:
                if st.button(f"B) {pa.choices[1]}", key="a_opt_1", use_container_width=True):
                    handle_answer("A", pa.choices[1])
                    st.rerun()

            a_r2c1, a_r2c2 = st.columns(2)
            with a_r2c1:
                if st.button(f"C) {pa.choices[2]}", key="a_opt_2", use_container_width=True):
                    handle_answer("A", pa.choices[2])
                    st.rerun()
            with a_r2c2:
                if st.button(f"D) {pa.choices[3]}", key="a_opt_3", use_container_width=True):
                    handle_answer("A", pa.choices[3])
                    st.rerun()

    # TEAM B PANEL
    with col_b:
        if b_done:
            st.info(f"✅ **Team B finished all {max_q} questions!** Waiting for Team A...")
        else:
            pb = st.session_state.prob_b
            q_num_b = st.session_state.q_count_b + 1
            st.markdown(
                f'<div class="question-box">🟡 [Q {q_num_b}/{max_q}] {pb.question}</div>',
                unsafe_allow_html=True,
            )
            b_r1c1, b_r1c2 = st.columns(2)
            with b_r1c1:
                if st.button(f"A) {pb.choices[0]}", key="b_opt_0", use_container_width=True):
                    handle_answer("B", pb.choices[0])
                    st.rerun()
            with b_r1c2:
                if st.button(f"B) {pb.choices[1]}", key="b_opt_1", use_container_width=True):
                    handle_answer("B", pb.choices[1])
                    st.rerun()

            b_r2c1, b_r2c2 = st.columns(2)
            with b_r2c1:
                if st.button(f"C) {pb.choices[2]}", key="b_opt_2", use_container_width=True):
                    handle_answer("B", pb.choices[2])
                    st.rerun()
            with b_r2c2:
                if st.button(f"D) {pb.choices[3]}", key="b_opt_3", use_container_width=True):
                    handle_answer("B", pb.choices[3])
                    st.rerun()

render_footer()
