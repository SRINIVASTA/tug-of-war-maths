import streamlit as st
import streamlit.components.v1 as components


def inject_kiosk_css() -> None:
    """Injects responsive dark-mode CSS for Mobile, Tablet, and Laptop/Smartboard."""
    st.markdown(
        """
        <style>
        /* --- BASE DARK THEME & RESET --- */
        .stApp {
            background-color: #0b0f19;
            color: #f8fafc;
        }
        header[data-testid="stHeader"], #MainMenu, footer {
            visibility: hidden;
            height: 0;
        }
        .block-container {
            padding-top: clamp(0.5rem, 1.5vh, 1.25rem) !important;
            padding-bottom: clamp(3.2rem, 6vh, 4.5rem) !important;
            padding-left: clamp(0.5rem, 2vw, 2rem) !important;
            padding-right: clamp(0.5rem, 2vw, 2rem) !important;
            max-width: 100% !important;
        }

        /* --- FORCE SIDE-BY-SIDE SPLIT SCREEN ON ALL DEVICES (MOBILE, TAB, LAPTOP) --- */
        [data-testid="stHorizontalBlock"] {
            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            gap: clamp(0.4rem, 1.5vw, 1.5rem) !important;
            align-items: stretch !important;
            width: 100% !important;
        }
        [data-testid="column"], [data-testid="stColumn"] {
            flex: 1 1 0% !important;
            min-width: 0 !important;
            width: auto !important;
        }

        /* --- RESPONSIVE QUESTION CARD --- */
        .question-box {
            background: linear-gradient(145deg, #131b2e, #1e293b);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: clamp(0.6rem, 1.5vw, 1.25rem);
            text-align: center;
            font-size: clamp(0.95rem, 2.2vw, 1.75rem);
            font-weight: 700;
            color: #ffffff;
            margin-bottom: clamp(0.5rem, 1.2vh, 1rem);
            word-wrap: break-word;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.35);
        }

        /* --- RESPONSIVE TOUCH ANSWER BUTTONS --- */
        div.stButton > button {
            width: 100% !important;
            min-height: clamp(2.6rem, 6.5vh, 4.4rem) !important;
            font-size: clamp(0.85rem, 1.8vw, 1.45rem) !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
            border: 1px solid #475569 !important;
            background-color: #1e293b !important;
            color: #f1f5f9 !important;
            padding: clamp(0.25rem, 0.8vw, 0.75rem) !important;
            transition: transform 0.1s ease, background-color 0.15s ease !important;
            white-space: normal !important;
            line-height: 1.2 !important;
        }
        div.stButton > button:hover {
            background-color: #334155 !important;
            border-color: #38bdf8 !important;
            color: #ffffff !important;
        }
        div.stButton > button:active {
            transform: scale(0.97) !important;
        }

        /* --- MOBILE SPECIFIC (< 640px) --- */
        @media (max-width: 640px) {
            .stApp {
                overflow-y: auto !important;
            }
            .brand-footer {
                font-size: 0.68rem !important;
                padding: 4px 8px !important;
            }
        }

        /* --- TABLET SPECIFIC (641px - 1024px) --- */
        @media (min-width: 641px) and (max-width: 1024px) {
            div.stButton > button {
                min-height: 3.4rem !important;
                font-size: 1.1rem !important;
            }
        }

        /* --- LAPTOP / SMARTBOARD (> 1024px) --- */
        @media (min-width: 1025px) {
            .brand-footer {
                font-size: 0.85rem !important;
                padding: 7px 16px !important;
            }
        }

        /* --- FIXED BOTTOM BRANDING BAR --- */
        .brand-footer {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            background: rgba(15, 23, 42, 0.95);
            border-top: 1px solid #1e293b;
            color: #94a3b8;
            text-align: center;
            z-index: 9999;
            backdrop-filter: blur(6px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_arena_svg(
    rope_pos: int = 0,
    win_threshold: int = 5,
    team_a_name: str = "TEAM ALPHA",
    team_b_name: str = "TEAM OMEGA",
) -> None:
    """Renders a smooth 60 FPS animated 2D HTML5 Canvas tug-of-war arena."""
    safe_threshold = max(1, win_threshold)
    clamped_pos = max(-safe_threshold, min(safe_threshold, rope_pos))
    target_shift = (clamped_pos / safe_threshold) * 160.0

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body {{
          margin: 0;
          padding: 0;
          background: transparent;
          overflow: hidden;
        }}
        .arena-wrapper {{
          width: 100%;
          max-width: 1200px;
          margin: 0 auto;
          background: #0f172a;
          border: 1px solid #1e293b;
          border-radius: 14px;
          box-sizing: border-box;
          padding: 4px;
        }}
        canvas {{
          width: 100%;
          height: 215px;
          display: block;
          border-radius: 10px;
        }}
      </style>
    </head>
    <body>
      <div class="arena-wrapper">
        <canvas id="arenaCanvas" width="900" height="215"></canvas>
      </div>

      <script>
        const canvas = document.getElementById("arenaCanvas");
        const ctx = canvas.getContext("2d");

        const targetShift = {target_shift};
        const teamAName = {repr(team_a_name)};
        const teamBName = {repr(team_b_name)};
        const ropePosVal = {rope_pos};
        const winThreshVal = {safe_threshold};

        let currentShift = targetShift * 0.7;
        let velocity = 0;
        let tick = 0;

        const particles = Array.from({{ length: 18 }}, () => ({{
          x: 450 + (Math.random() - 0.5) * 420,
          y: 172 + Math.random() * 6,
          vx: (Math.random() - 0.5) * 1.4,
          vy: -Math.random() * 0.9 - 0.2,
          r: Math.random() * 3 + 1.5,
          alpha: Math.random() * 0.6 + 0.2
        }}));

        function drawPlayer(x, baseY, color, headColor, dir, phase) {{
          const pullPulse = Math.sin(phase) * 4;
          const leanX = dir * 16 + (dir * pullPulse * 0.4);
          const legStride = Math.cos(phase) * 6;

          ctx.save();
          ctx.strokeStyle = color;
          ctx.lineWidth = 5;
          ctx.lineCap = "round";

          // Head
          ctx.fillStyle = headColor;
          ctx.beginPath();
          ctx.arc(x + leanX * 1.2, baseY - 88 + Math.abs(pullPulse) * 0.3, 12, 0, Math.PI * 2);
          ctx.fill();

          // Torso
          const hipX = x;
          const hipY = baseY - 36;
          const shoulderX = x + leanX;
          const shoulderY = baseY - 74;
          ctx.beginPath();
          ctx.moveTo(shoulderX, shoulderY);
          ctx.lineTo(hipX, hipY);
          ctx.stroke();

          // Arms gripping rope
          const ropeY = baseY - 50;
          const handX = x - dir * 18 + pullPulse * 0.5;
          ctx.beginPath();
          ctx.moveTo(shoulderX, shoulderY + 10);
          ctx.lineTo(handX, ropeY);
          ctx.stroke();

          // Bracing Legs
          ctx.beginPath();
          ctx.moveTo(hipX, hipY);
          ctx.lineTo(hipX - dir * 14 + legStride, baseY);
          ctx.moveTo(hipX, hipY);
          ctx.lineTo(hipX + dir * 14 - legStride, baseY);
          ctx.stroke();

          ctx.restore();
        }}

        function render() {{
          tick += 0.14;

          const force = (targetShift - currentShift) * 0.08;
          velocity = (velocity + force) * 0.78;
          currentShift += velocity;

          ctx.clearRect(0, 0, canvas.width, canvas.height);

          // Ground line
          ctx.strokeStyle = "#334155";
          ctx.lineWidth = 4;
          ctx.beginPath();
          ctx.moveTo(40, 178);
          ctx.lineTo(860, 178);
          ctx.stroke();

          // Center Victory Line
          ctx.save();
          ctx.strokeStyle = "#ef4444";
          ctx.lineWidth = 3;
          ctx.setLineDash([8, 6]);
          ctx.beginPath();
          ctx.moveTo(450, 36);
          ctx.lineTo(450, 188);
          ctx.stroke();
          ctx.restore();

          // Labels
          ctx.font = "bold 13px sans-serif";
          ctx.textAlign = "center";
          ctx.fillStyle = "#f87171";
          ctx.fillText(`VICTORY LINE (${{ropePosVal}} / ±${{winThreshVal}})`, 450, 24);

          ctx.font = "bold 16px sans-serif";
          ctx.fillStyle = "#38bdf8";
          ctx.fillText(teamAName, 140, 30);

          ctx.fillStyle = "#fbbf24";
          ctx.fillText(teamBName, 760, 30);

          const ropeY = 128 + Math.sin(tick * 3.5) * 1.3;
          const knotX = 450 + currentShift;

          // Rope
          ctx.strokeStyle = "#d97706";
          ctx.lineWidth = 7;
          ctx.lineCap = "round";
          ctx.beginPath();
          ctx.moveTo(knotX - 300, ropeY);
          ctx.lineTo(knotX + 300, ropeY);
          ctx.stroke();

          // Center Flag & Knot
          ctx.fillStyle = "#ef4444";
          ctx.beginPath();
          ctx.moveTo(knotX, ropeY);
          ctx.lineTo(knotX - 10, ropeY + 28);
          ctx.lineTo(knotX + 10, ropeY + 28);
          ctx.closePath();
          ctx.fill();

          ctx.fillStyle = "#ffffff";
          ctx.strokeStyle = "#ef4444";
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.arc(knotX, ropeY, 7, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          // Team Alpha (Blue Left)
          [-240, -175, -110].forEach((offset, idx) => {{
            drawPlayer(knotX + offset, 176, "#38bdf8", "#0ea5e9", -1, tick + idx * 0.9);
          }});

          // Team Omega (Amber Right)
          [110, 175, 240].forEach((offset, idx) => {{
            drawPlayer(knotX + offset, 176, "#fbbf24", "#f59e0b", 1, tick + idx * 0.9 + 0.5);
          }});

          // Dust Particles
          particles.forEach(p => {{
            p.x += p.vx;
            p.y += p.vy;
            p.alpha -= 0.012;
            if (p.alpha <= 0) {{
              p.x = knotX + (Math.random() - 0.5) * 440;
              p.y = 175;
              p.alpha = 0.65;
            }}
            ctx.fillStyle = `rgba(148, 163, 184, ${{p.alpha}})`;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fill();
          }});

          requestAnimationFrame(render);
        }}

        render();
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=225)


def render_footer() -> None:
    """Renders the fixed bottom branding bar."""
    st.markdown(
        '<div class="brand-footer">🪢 <b>Tug-of-War Maths, Engineering &amp; IQ Arena</b> • Built by <b>Tanakala AI Solutions</b></div>',
        unsafe_allow_html=True,
    )
