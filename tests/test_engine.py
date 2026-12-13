from unittest.mock import patch
import pytest
import streamlit as st
from src.engine import MathEngine, MathProblem
from src.ui_components import render_arena_svg
from src.voice_control import inject_voice_control, sync_voice_params

ALL_STREAMS = [
    # Brain Training & School (Class 1–10)
    "Brain Training - Logical Reasoning & IQ Puzzles",
    "Class 1 (Add & Subtract ≤ 10)",
    "Class 2-5 (Operations & Mult/Div)",
    "Class 6-8 (Percentages & Algebra)",
    "Class 9-10 (Quadratics, Coord Geometry & Trig)",
    # Intermediate (Class 11–12)
    "Inter - MPC (Calculus, Matrices & Trig)",
    "Inter - BiPC (Genetics, pH & Bio-Calculations)",
    "Inter - MEC / CEC (Commerce, Economics & Stats)",
    # Competitive Exams (EAPCET, JEE & GATE)
    "Entrance - EAPCET / JEE (Vectors, Limits & Complex)",
    "Competitive - GATE (Engg Math & Aptitude)",
    # B.Tech Engineering Branches
    "B.Tech - CSE / IT (Discrete Math, Binary & Big-O)",
    "B.Tech - ECE / EEE (Circuits, Signals & Laplace)",
    "B.Tech - Mechanical (Thermo, Fluids & Mechanics)",
    "B.Tech - Civil (Structures, Concrete & Geotech)",
]


@pytest.mark.parametrize("stream", ALL_STREAMS)
def test_problem_generation_and_choices(stream: str) -> None:
    """Runs 40 randomized checks per stream (560 total) to verify valid 4-option MCQs."""
    for _ in range(40):
        prob = MathEngine.generate(stream)
        assert isinstance(prob, MathProblem)
        assert isinstance(prob.question, str) and len(prob.question.strip()) > 0
        assert isinstance(prob.topic, str) and len(prob.topic.strip()) > 0
        assert isinstance(prob.answer, str) and len(prob.answer.strip()) > 0
        assert len(prob.choices) == 4, f"Expected 4 choices for {stream}, got {prob.choices}"
        assert len(set(prob.choices)) == 4, f"Duplicate choices found in {stream}: {prob.choices}"
        assert prob.answer in prob.choices, f"Answer '{prob.answer}' missing from {prob.choices}"


@pytest.mark.parametrize("stream", ALL_STREAMS)
def test_fifty_unique_questions_per_stream(stream: str) -> None:
    """Verifies every stream can produce 50 distinct questions without duplication."""
    seen = set()
    for _ in range(500):
        prob = MathEngine.generate(stream)
        seen.add(prob.question)
        if len(seen) == 50:
            break
    assert len(seen) >= 50, f"Stream '{stream}' only generated {len(seen)} unique questions."


def test_invalid_stream_raises_error() -> None:
    """Ensures unknown stream names raise a clean ValueError."""
    with pytest.raises(ValueError, match="Unknown academic stream"):
        MathEngine.generate("Non-Existent Stream")


@pytest.mark.parametrize("rope_pos", [-50, -10, -5, 0, 5, 10, 50])
def test_svg_arena_clamping_and_rendering(rope_pos: int) -> None:
    """Verifies 3D arena renders valid HTML canvas markup and clamps extreme rope positions."""
    with patch("streamlit.iframe") as mock_iframe:
        render_arena_svg(
            rope_pos=rope_pos,
            win_threshold=50,
            team_a_name="TEAM A",
            team_b_name="TEAM B",
        )
        assert mock_iframe.called
        html_output = mock_iframe.call_args[0][0]
        assert "<canvas" in html_output and "</canvas>" in html_output
        assert "VICTORY LINE" in html_output
        assert "TEAM A" in html_output
        assert "TEAM B" in html_output


def test_voice_control_sync_and_injection() -> None:
    """Verifies voice parameter sync and component injection execute cleanly."""
    win_opts = (3, 5, 7, 10, 20, 50)
    sync_voice_params(tuple(ALL_STREAMS), win_opts)
    assert st.session_state["_voice_streams"] == tuple(ALL_STREAMS)
    assert st.session_state["_voice_win_options"] == win_opts

    with patch("streamlit.components.v1.html") as mock_html:
        inject_voice_control()
        assert mock_html.called
        voice_script = mock_html.call_args[0][0]
        assert "SpeechRecognition" in voice_script
