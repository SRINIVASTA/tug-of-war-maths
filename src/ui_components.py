import streamlit as st
import streamlit.components.v1 as components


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

        // Smooth spring physics state
        let currentShift = targetShift * 0.7;
        let velocity = 0;
        let tick = 0;

        // Dust particle pool
        const particles = Array.from({{ length: 18 }}, () => ({{
          x: 450 + (Math.random() - 0.5) * 420,
          y: 172 + Math.random() * 6,
          vx: (Math.random() - 0.5) * 1.4,
          vy: -Math.random() * 0.9 - 0.2,
          r: Math.random() * 3 + 1.5,
          alpha: Math.random() * 0.6 + 0.2
        }}));

        function drawPlayer(x, baseY, color, headColor, dir, phase) {{
          // dir: -1 for Team A (pulling left), +1 for Team B (pulling right)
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

          // Arms gripping the rope at y = baseY - 50
          const ropeY = baseY - 50;
          const handX = x - dir * 18 + pullPulse * 0.5;
          ctx.beginPath();
          ctx.moveTo(shoulderX, shoulderY + 10);
          ctx.lineTo(handX, ropeY);
          ctx.stroke();

          // Front & Back Legs bracing against ground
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

          // Spring damper toward targetShift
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

          // Header Labels
          ctx.font = "bold 13px sans-serif";
          ctx.textAlign = "center";
          ctx.fillStyle = "#f87171";
          ctx.fillText(`VICTORY LINE (${{ropePosVal}} / ±${{winThreshVal}})`, 450, 24);

          ctx.font = "bold 16px sans-serif";
          ctx.fillStyle = "#38bdf8";
          ctx.fillText(teamAName, 140, 30);

          ctx.fillStyle = "#fbbf24";
          ctx.fillText(teamBName, 760, 30);

          // Rope tension vertical vibration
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

          // Team Alpha (Blue Left - pulling left: dir = -1)
          [-240, -175, -110].forEach((offset, idx) => {{
            drawPlayer(knotX + offset, 176, "#38bdf8", "#0ea5e9", -1, tick + idx * 0.9);
          }});

          // Team Omega (Amber Right - pulling right: dir = +1)
          [110, 175, 240].forEach((offset, idx) => {{
            drawPlayer(knotX + offset, 176, "#fbbf24", "#f59e0b", 1, tick + idx * 0.9 + 0.5);
          }});

          // Animated Dust Particles under feet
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
