import re
import streamlit as st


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
    """Renders a zero-CDN 3D perspective Tug-of-War stadium arena with sound effects."""
    safe_threshold = max(1, win_threshold)
    clamped_pos = max(-safe_threshold, min(safe_threshold, rope_pos))
    target_x = (clamped_pos / safe_threshold) * 165.0

    # Parse scores from team labels e.g. "TEAM A (3/5)" to detect early insurmountable wins
    match_a = re.search(r"\((\d+)/(\d+)\)", team_a_name)
    match_b = re.search(r"\((\d+)/(\d+)\)", team_b_name)

    a_wins = clamped_pos <= -safe_threshold
    b_wins = clamped_pos >= safe_threshold

    if match_a and match_b:
        score_a, total_q = int(match_a.group(1)), int(match_a.group(2))
        score_b = int(match_b.group(1))
        majority = (total_q // 2) + 1
        if score_a >= majority and score_a > score_b:
            a_wins = True
            target_x = -165.0
        elif score_b >= majority and score_b > score_a:
            b_wins = True
            target_x = 165.0

    team_a_wins = "true" if a_wins else "false"
    team_b_wins = "true" if b_wins else "false"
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
          position: relative;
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
          height: 225px;
          display: block;
          border-radius: 10px;
        }}
      </style>
    </head>
    <body>
      <div class="arena-wrapper">
        <button id="soundToggle" style="
          position:absolute; top:8px; right:12px; z-index:20;
          background:rgba(15,23,42,0.85); color:#f8fafc;
          border:1px solid #334155; border-radius:8px;
          padding:3px 9px; font-size:12px; font-weight:700; cursor:pointer;">
          🔊 SFX ON
        </button>
        <canvas id="arena3D" width="900" height="225"></canvas>
      </div>

      <script>
        const canvas = document.getElementById("arena3D");
        const ctx = canvas.getContext("2d");
        const soundBtn = document.getElementById("soundToggle");

        const targetX = {target_x};
        const teamAName = {repr(team_a_name)};
        const teamBName = {repr(team_b_name)};
        const ropePosVal = {rope_pos};
        const winThreshVal = {safe_threshold};
        const teamAWins = {team_a_wins};
        const teamBWins = {team_b_wins};

        // --- WEB AUDIO SYNTHESIZER (ZERO EXTERNAL FILES) ---
        let soundEnabled = true;
        let winSoundPlayed = false;
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        let audioCtx = null;

        function ensureAudio() {{
          if (!audioCtx && AudioCtx) {{
            audioCtx = new AudioCtx();
          }}
          if (audioCtx && audioCtx.state === "suspended") {{
            audioCtx.resume();
          }}
        }}

        soundBtn.addEventListener("click", () => {{
          soundEnabled = !soundEnabled;
          soundBtn.textContent = soundEnabled ? "🔊 SFX ON" : "🔇 SFX OFF";
          ensureAudio();
        }});

        window.addEventListener("pointerdown", ensureAudio, {{ once: true }});

        function playPullWhoosh() {{
          if (!soundEnabled || !audioCtx) return;
          const now = audioCtx.currentTime;
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = "triangle";
          osc.frequency.setValueAtTime(160, now);
          osc.frequency.exponentialRampToValueAtTime(340, now + 0.16);
          gain.gain.setValueAtTime(0.14, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start(now);
          osc.stop(now + 0.19);
        }}

        function playLoserFallThud() {{
          if (!soundEnabled || !audioCtx) return;
          const now = audioCtx.currentTime;

          // Heavy ground impact bass drop
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(135, now);
          osc.frequency.exponentialRampToValueAtTime(34, now + 0.38);
          gain.gain.setValueAtTime(0.45, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.42);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start(now);
          osc.stop(now + 0.43);

          // Turf impact crunch noise
          const bufferSize = audioCtx.sampleRate * 0.22;
          const buffer = audioCtx.createBuffer(1, bufferSize, audioCtx.sampleRate);
          const data = buffer.getChannelData(0);
          for (let i = 0; i < bufferSize; i++) {{
            data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (audioCtx.sampleRate * 0.06));
          }}
          const noise = audioCtx.createBufferSource();
          noise.buffer = buffer;
          const filter = audioCtx.createBiquadFilter();
          filter.type = "lowpass";
          filter.frequency.value = 420;
          const nGain = audioCtx.createGain();
          nGain.gain.setValueAtTime(0.28, now);
          nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
          noise.connect(filter);
          filter.connect(nGain);
          nGain.connect(audioCtx.destination);
          noise.start(now);
        }}

        function playWinnerFanfare() {{
          if (!soundEnabled || !audioCtx) return;
          const now = audioCtx.currentTime;
          const notes = [523.25, 659.25, 783.99, 1046.50];
          notes.forEach((freq, idx) => {{
            const start = now + idx * 0.13;
            const dur = idx === notes.length - 1 ? 0.55 : 0.22;
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = "triangle";
            osc.frequency.setValueAtTime(freq, start);
            gain.gain.setValueAtTime(0.001, start);
            gain.gain.linearRampToValueAtTime(0.22, start + 0.03);
            gain.gain.exponentialRampToValueAtTime(0.001, start + dur);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start(start);
            osc.stop(start + dur + 0.02);
          }});
        }}

        if (ropePosVal !== 0 && !teamAWins && !teamBWins) {{
          ensureAudio();
          playPullWhoosh();
        }}

        // --- 3D PERSPECTIVE ENGINE ---
        const FOV = 520;
        const CAM_Y = 125;
        const CAM_Z = 420;
        const HORIZON_Y = 95;

        function project3D(x, y, z) {{
          const dz = CAM_Z + z;
          const scale = FOV / Math.max(80, dz);
          return {{
            sx: 450 + x * scale,
            sy: HORIZON_Y + (CAM_Y - y) * scale,
            scale: scale
          }};
        }}

        let currentX = targetX * 0.7;
        let velX = 0;
        let tick = 0;
        let fallProgress = 0.0;

        const confetti = Array.from({{ length: 35 }}, () => ({{
          x: (Math.random() - 0.5) * 500,
          y: 120 + Math.random() * 90,
          z: (Math.random() - 0.5) * 80,
          vy: -(Math.random() * 1.4 + 0.6),
          vx: (Math.random() - 0.5) * 1.2,
          color: ["#38bdf8", "#fbbf24", "#22c55e", "#f43f5e", "#a855f7"][Math.floor(Math.random() * 5)],
          size: Math.random() * 4 + 3
        }}));

        function draw3DLine(x1, y1, z1, x2, y2, z2, color, width) {{
          const p1 = project3D(x1, y1, z1);
          const p2 = project3D(x2, y2, z2);
          ctx.strokeStyle = color;
          ctx.lineWidth = width * ((p1.scale + p2.scale) * 0.5);
          ctx.lineCap = "round";
          ctx.beginPath();
          ctx.moveTo(p1.sx, p1.sy);
          ctx.lineTo(p2.sx, p2.sy);
          ctx.stroke();
        }}

        function draw3DSphere(x, y, z, radius, baseColor, highlightColor) {{
          const p = project3D(x, y, z);
          const r = radius * p.scale;
          const grad = ctx.createRadialGradient(p.sx - r * 0.3, p.sy - r * 0.3, r * 0.1, p.sx, p.sy, r);
          grad.addColorStop(0, highlightColor);
          grad.addColorStop(1, baseColor);
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(p.sx, p.sy, r, 0, Math.PI * 2);
          ctx.fill();
        }}
        function draw3DPlayer(x, z, mainColor, lightColor, dir, phase, isFallen, isWinner) {{
          const shadowP = project3D(x + (isFallen ? -dir * 28 * fallProgress : 0), 0, z);
          ctx.fillStyle = "rgba(2, 6, 23, 0.55)";
          ctx.beginPath();
          ctx.ellipse(
            shadowP.sx, shadowP.sy,
            (isFallen ? 36 : 18) * shadowP.scale,
            6 * shadowP.scale, 0, 0, Math.PI * 2
          );
          ctx.fill();

          if (isFallen) {{
            const angle = -dir * (Math.PI / 2.08) * fallProgress;
            const slideX = x - dir * 24 * fallProgress;
            const cosA = Math.cos(angle);
            const sinA = Math.sin(angle);

            function rotPt(lx, ly) {{
              return {{
                rx: slideX + (lx * cosA - ly * sinA),
                ry: 6 + (lx * sinA + ly * cosA)
              }};
            }}

            const hip = rotPt(0, 32);
            const shldr = rotPt(0, 72);
            const head = rotPt(0, 88);
            const hand1 = rotPt(-dir * 18, 64);
            const foot1 = rotPt(-10, 0);
            const foot2 = rotPt(12, 0);

            draw3DLine(hip.rx, hip.ry, z, foot1.rx, foot1.ry, z - 6, mainColor, 6);
            draw3DLine(hip.rx, hip.ry, z, foot2.rx, foot2.ry, z + 6, mainColor, 6);
            draw3DLine(hip.rx, hip.ry, z, shldr.rx, shldr.ry, z, mainColor, 8);
            draw3DLine(shldr.rx, shldr.ry, z, hand1.rx, hand1.ry, z + 8, lightColor, 5);
            draw3DSphere(head.rx, head.ry, z, 12, mainColor, lightColor);
            return;
          }}

          if (isWinner) {{
            const jumpY = Math.abs(Math.sin(phase * 1.4)) * 22;
            const wave = Math.sin(phase * 2.0) * 6;
            draw3DLine(x, 34 + jumpY, z, x - 12, jumpY, z - 6, mainColor, 6);
            draw3DLine(x, 34 + jumpY, z, x + 12, jumpY, z + 6, mainColor, 6);
            draw3DLine(x, 34 + jumpY, z, x, 74 + jumpY, z, mainColor, 8);
            draw3DLine(x, 66 + jumpY, z, x - 18, 94 + jumpY + wave, z + 8, lightColor, 5);
            draw3DLine(x, 66 + jumpY, z, x + 18, 94 + jumpY - wave, z - 8, lightColor, 5);
            draw3DSphere(x, 90 + jumpY, z, 12, mainColor, lightColor);
            return;
          }}

          const pullPulse = Math.sin(phase) * 4;
          const leanX = dir * 16 + dir * pullPulse * 0.4;
          const stride = Math.cos(phase) * 7;

          const hipX = x, hipY = 34;
          const shldrX = x + leanX, shldrY = 74;
          const handX = x - dir * 18 + pullPulse * 0.5, ropeY = 52;

          draw3DLine(hipX, hipY, z, hipX + dir * 15 - stride, 0, z - 7, mainColor, 6);
          draw3DLine(hipX, hipY, z, hipX - dir * 15 + stride, 0, z + 7, mainColor, 6);
          draw3DLine(hipX, hipY, z, shldrX, shldrY, z, mainColor, 8.5);
          draw3DLine(shldrX, shldrY - 6, z - 6, handX, ropeY, 0, lightColor, 5);
          draw3DLine(shldrX, shldrY - 6, z + 6, handX, ropeY, 0, lightColor, 5);
          draw3DSphere(x + leanX * 1.2, 89 + Math.abs(pullPulse) * 0.3, z, 12, mainColor, lightColor);
        }}

        function render() {{
          tick += 0.14;

          if (teamAWins || teamBWins) {{
            fallProgress = Math.min(1.0, fallProgress + 0.055);
            if (!winSoundPlayed) {{
              winSoundPlayed = true;
              ensureAudio();
              setTimeout(playLoserFallThud, 350);
              setTimeout(playWinnerFanfare, 750);
            }}
          }}

          const force = (targetX - currentX) * 0.085;
          velX = (velX + force) * 0.78;
          currentX += velX;

          ctx.clearRect(0, 0, canvas.width, canvas.height);

          // 1. 3D Stadium Turf
          const fl = project3D(-430, 0, -95);
          const fr = project3D(430, 0, -95);
          const bl = project3D(-430, 0, 120);
          const br = project3D(430, 0, 120);

          const turfGrad = ctx.createLinearGradient(0, bl.sy, 0, fl.sy);
          turfGrad.addColorStop(0, "#0f172a");
          turfGrad.addColorStop(1, "#1e293b");
          ctx.fillStyle = turfGrad;
          ctx.beginPath();
          ctx.moveTo(bl.sx, bl.sy);
          ctx.lineTo(br.sx, br.sy);
          ctx.lineTo(fr.sx, fr.sy);
          ctx.lineTo(fl.sx, fl.sy);
          ctx.closePath();
          ctx.fill();

          for (let gx = -360; gx <= 360; gx += 90) {{
            draw3DLine(gx, 0, -90, gx, 0, 110, "rgba(51, 65, 85, 0.45)", 1.5);
          }}
          draw3DLine(-420, 0, -90, 420, 0, -90, "#334155", 3);

          // 2. 3D Threshold & Center Victory Lines
          draw3DLine(-165, 0, -85, -165, 0, 95, "#38bdf8", 3);
          draw3DLine(165, 0, -85, 165, 0, 95, "#fbbf24", 3);

          ctx.save();
          ctx.setLineDash([7, 5]);
          draw3DLine(0, 0, -88, 0, 0, 100, "#ef4444", 3.5);
          ctx.restore();

          // 3. HUD Header
          ctx.font = "bold 13px sans-serif";
          ctx.textAlign = "center";
          ctx.fillStyle = "#f87171";
          let statusText = `3D ARENA • VICTORY LINE (${{ropePosVal}} / ±${{winThreshVal}})`;
          if (teamAWins) statusText = `🏆 ${{teamAName}} WINS THE MATCH!`;
          if (teamBWins) statusText = `🏆 ${{teamBName}} WINS THE MATCH!`;
          ctx.fillText(statusText, 450, 22);

          ctx.font = "bold 16px sans-serif";
          ctx.fillStyle = "#38bdf8";
          ctx.fillText(teamAName, 140, 28);
          ctx.fillStyle = "#fbbf24";
          ctx.fillText(teamBName, 740, 28);

          // 4. 3D Rope & Center Flag
          const ropeY = 52 - fallProgress * 46 + (fallProgress > 0 ? 0 : Math.sin(tick * 3.5) * 1.4);
          const knotX = currentX;

          draw3DLine(knotX - 230, ropeY, 0, knotX + 230, ropeY, 0, "#d97706", 7);

          const kp = project3D(knotX, ropeY, 0);
          ctx.fillStyle = "#ef4444";
          ctx.beginPath();
          ctx.moveTo(kp.sx, kp.sy);
          ctx.lineTo(kp.sx - 10 * kp.scale, kp.sy + 26 * kp.scale);
          ctx.lineTo(kp.sx + 10 * kp.scale, kp.sy + 26 * kp.scale);
          ctx.closePath();
          ctx.fill();
          draw3DSphere(knotX, ropeY, 0, 6.5, "#ef4444", "#ffffff");

          // 5. All 3 Winners Centered & All 3 Losers Falling
          const winPullA = teamAWins ? 55 : 0;
          const winPullB = teamBWins ? -55 : 0;

          const roster = [
            {{ x: knotX - 195 + winPullA, z: 14,  c1: "#0284c7", c2: "#38bdf8", dir: -1, ph: tick,       fall: teamBWins, win: teamAWins }},
            {{ x: knotX - 140 + winPullA, z: -10, c1: "#0284c7", c2: "#7dd3fc", dir: -1, ph: tick + 0.9, fall: teamBWins, win: teamAWins }},
            {{ x: knotX - 85  + winPullA, z: 12,  c1: "#0284c7", c2: "#38bdf8", dir: -1, ph: tick + 1.8, fall: teamBWins, win: teamAWins }},
            {{ x: knotX + 85  + winPullB, z: -10, c1: "#d97706", c2: "#fde047", dir: 1,  ph: tick + 0.5, fall: teamAWins, win: teamBWins }},
            {{ x: knotX + 140 + winPullB, z: 14,  c1: "#d97706", c2: "#fbbf24", dir: 1,  ph: tick + 1.4, fall: teamAWins, win: teamBWins }},
            {{ x: knotX + 195 + winPullB, z: -8,  c1: "#d97706", c2: "#fde047", dir: 1,  ph: tick + 2.3, fall: teamAWins, win: teamBWins }},
          ];
          roster.sort((a, b) => b.z - a.z);
          roster.forEach(p => draw3DPlayer(p.x, p.z, p.c1, p.c2, p.dir, p.ph, p.fall, p.win));

          // 6. 3D Victory Confetti
          if (teamAWins || teamBWins) {{
            confetti.forEach(c => {{
              c.y += c.vy;
              c.x += c.vx;
              if (c.y < 0) {{
                c.y = 140;
                c.x = (teamAWins ? -120 : 120) + (Math.random() - 0.5) * 220;
              }}
              const cp = project3D(c.x, c.y, c.z);
              ctx.fillStyle = c.color;
              ctx.fillRect(cp.sx, cp.sy, c.size * cp.scale, c.size * 0.6 * cp.scale);
            }});
          }}

          requestAnimationFrame(render);
        }}

        render();
      </script>
    </body>
    </html>
    """
    st.iframe(html_code, height=235)


def render_footer() -> None:
    """Renders the fixed bottom branding bar with author and contact links."""
    footer_html = """
    <style>
        .brand-footer a {
            color: #38bdf8;
            text-decoration: none;
            font-weight: 600;
            margin: 0 4px;
        }
        .brand-footer a:hover {
            text-decoration: underline;
            color: #7dd3fc;
        }
        .footer-separator {
            color: #475569;
            margin: 0 6px;
        }
    </style>
    <div class="brand-footer">
        <span>🪢 <strong>Tug-of-War Maths &amp; Engineering Arena</strong> • Built by <strong>T A Srinivas (Srinivasta)</strong> • Tanakala AI Solutions</span>
        <span class="footer-separator">|</span>
        <a href="https://www.linkedin.com/in/srinivas-t-a-557637119/" target="_blank" rel="noopener noreferrer">LinkedIn</a>
        <span class="footer-separator">•</span>
        <a href="https://srinivasta.github.io" target="_blank" rel="noopener noreferrer">Website</a>
        <span class="footer-separator">•</span>
        <a href="mailto:tasrinivass@gmail.com">Email</a>
    </div>
    """
    st.markdown(footer_html, unsafe_allow_html=True)
