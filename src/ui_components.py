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
    """Renders an interactive 3D WebGL (Three.js) tug-of-war arena with falling losers."""
    safe_threshold = max(1, win_threshold)
    clamped_pos = max(-safe_threshold, min(safe_threshold, rope_pos))
    target_x = (clamped_pos / safe_threshold) * 4.2

    team_a_wins = "true" if clamped_pos <= -safe_threshold else "false"
    team_b_wins = "true" if clamped_pos >= safe_threshold else "false"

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
          overflow: hidden;
          box-sizing: border-box;
        }}
        .hud-bar {{
          position: absolute;
          top: 8px;
          left: 0;
          width: 100%;
          display: flex;
          justify-content: space-between;
          padding: 0 18px;
          box-sizing: border-box;
          font-family: system-ui, -apple-system, sans-serif;
          font-weight: 800;
          font-size: 13px;
          pointer-events: none;
          z-index: 10;
        }}
        .team-a-label {{ color: #38bdf8; text-shadow: 0 2px 6px rgba(0,0,0,0.8); }}
        .center-label {{ color: #f87171; text-shadow: 0 2px 6px rgba(0,0,0,0.8); }}
        .team-b-label {{ color: #fbbf24; text-shadow: 0 2px 6px rgba(0,0,0,0.8); }}
      </style>
      <script src="https://cloudflare.com"></script>
    </head>
    <body>
      <div class="arena-wrapper" id="container">
        <div class="hud-bar">
          <span class="team-a-label">{team_a_name}</span>
          <span class="center-label" id="statusHud">VICTORY LINE ({rope_pos} / ±{safe_threshold})</span>
          <span class="team-b-label">{team_b_name}</span>
        </div>
      </div>

      <script>
        const container = document.getElementById("container");
        const statusHud = document.getElementById("statusHud");
        const targetX = {target_x};
        const teamAWins = {team_a_wins};
        const teamBWins = {team_b_wins};
        const teamAName = {repr(team_a_name)};
        const teamBName = {repr(team_b_name)};

        if (teamAWins) statusHud.textContent = "🏆 " + teamAName + " WINS!";
        if (teamBWins) statusHud.textContent = "🏆 " + teamBName + " WINS!";

        const width = container.clientWidth || 900;
        const height = 225;

        // 1. Scene & Camera
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x0f172a);
        scene.fog = new THREE.Fog(0x0f172a, 14, 38);

        const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100);
        camera.position.set(0, 4.6, 12.2);
        camera.lookAt(0, 1.0, 0);

        const renderer = new THREE.WebGLRenderer({{ antialias: true }});
        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.shadowMap.enabled = true;
        container.appendChild(renderer.domElement);

        // 2. Stadium Lighting
        const hemiLight = new THREE.HemisphereLight(0xe2e8f0, 0x1e293b, 1.0);
        scene.add(hemiLight);

        const dirLight = new THREE.DirectionalLight(0xffffff, 1.1);
        dirLight.position.set(5, 11, 7);
        dirLight.castShadow = true;
        scene.add(dirLight);

        // 3. Arena Turf & Victory Lines
        const turf = new THREE.Mesh(
          new THREE.BoxGeometry(28, 0.4, 8),
          new THREE.MeshStandardMaterial({{ color: 0x1e293b, roughness: 0.9 }})
        );
        turf.position.y = -0.2;
        turf.receiveShadow = true;
        scene.add(turf);

        function addMarkerLine(xPos, hexColor) {{
          const line = new THREE.Mesh(
            new THREE.BoxGeometry(0.1, 0.03, 5.2),
            new THREE.MeshBasicMaterial({{ color: hexColor }})
          );
          line.position.set(xPos, 0.015, 0);
          scene.add(line);
        }}
        addMarkerLine(-4.2, 0x38bdf8); // Team A Win Line
        addMarkerLine(0.0, 0xef4444);  // Center Victory Line
        addMarkerLine(4.2, 0xfbbf24);  // Team B Win Line

        // 4. Moving Tug-of-War Rig (Rope + Center Flag)
        const rig = new THREE.Group();
        scene.add(rig);

        const rope = new THREE.Mesh(
          new THREE.CylinderGeometry(0.065, 0.065, 11.5, 12),
          new THREE.MeshStandardMaterial({{ color: 0xd97706, roughness: 0.6 }})
        );
        rope.rotation.z = Math.PI / 2;
        rope.position.y = 1.05;
        rope.castShadow = true;
        rig.add(rope);

        const flag = new THREE.Mesh(
          new THREE.ConeGeometry(0.22, 0.55, 4),
          new THREE.MeshBasicMaterial({{ color: 0xef4444 }})
        );
        flag.position.set(0, 0.72, 0);
        flag.rotation.z = Math.PI;
        rig.add(flag);

        const knot = new THREE.Mesh(
          new THREE.SphereGeometry(0.13, 16, 16),
          new THREE.MeshBasicMaterial({{ color: 0xffffff }})
        );
        knot.position.set(0, 1.05, 0);
        rig.add(knot);

        // 5. Articulated 3D Players
        function build3DPlayer(xOffset, mainColor, headColor, dir) {{
          const root = new THREE.Group();
          root.position.set(xOffset, 0, 0);

          const bodyMat = new THREE.MeshStandardMaterial({{ color: mainColor, roughness: 0.4 }});
          const headMat = new THREE.MeshStandardMaterial({{ color: headColor, roughness: 0.3 }});

          // Torso
          const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.18, 0.95, 12), bodyMat);
          torso.position.y = 1.05;
          torso.castShadow = true;
          root.add(torso);

          // Head
          const head = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 16), headMat);
          head.position.y = 1.78;
          head.castShadow = true;
          root.add(head);

          // Arms reaching toward rope
          const armGeo = new THREE.CylinderGeometry(0.06, 0.06, 0.65, 8);
          const leftArm = new THREE.Mesh(armGeo, bodyMat);
          leftArm.position.set(-dir * 0.25, 1.18, 0.18);
          leftArm.rotation.z = -dir * 1.15;
          root.add(leftArm);

          const rightArm = new THREE.Mesh(armGeo, bodyMat);
          rightArm.position.set(-dir * 0.25, 1.18, -0.18);
          rightArm.rotation.z = -dir * 1.15;
          root.add(rightArm);

          // Bracing Legs
          const legGeo = new THREE.CylinderGeometry(0.07, 0.06, 0.65, 8);
          const frontLeg = new THREE.Mesh(legGeo, bodyMat);
          frontLeg.position.set(-dir * 0.16, 0.32, 0.12);
          frontLeg.rotation.z = -dir * 0.32;
          root.add(frontLeg);

          const backLeg = new THREE.Mesh(legGeo, bodyMat);
          backLeg.position.set(dir * 0.18, 0.32, -0.12);
          backLeg.rotation.z = dir * 0.35;
          root.add(backLeg);

          rig.add(root);
          return root;
        }}

        // Team Alpha (Blue Left: dir = -1), Team Omega (Amber Right: dir = +1)
        const teamAPlayers = [-2.0, -3.2, -4.4].map(x => build3DPlayer(x, 0x38bdf8, 0x0ea5e9, -1));
        const teamBPlayers = [2.0, 3.2, 4.4].map(x => build3DPlayer(x, 0xfbbf24, 0xf59e0b, 1));

        // 6. 60 FPS Animation Loop
        let currentX = targetX * 0.7;
        let velX = 0;
        let tick = 0;
        let fallProgress = 0.0;

        function animate() {{
          requestAnimationFrame(animate);
          tick += 0.14;

          if (teamAWins || teamBWins) {{
            fallProgress = Math.min(1.0, fallProgress + 0.05);
          }}

          // Spring physics toward targetX
          const force = (targetX - currentX) * 0.09;
          velX = (velX + force) * 0.78;
          currentX += velX;
          rig.position.x = currentX;

          // Rope drops to ground when a team falls
          const ropeDrop = fallProgress * 0.88;
          const tensionVib = fallProgress > 0 ? 0 : Math.sin(tick * 3.5) * 0.02;
          rope.position.y = 1.05 - ropeDrop + tensionVib;
          knot.position.y = rope.position.y;
          flag.position.y = rope.position.y - 0.33;

          // Animate Team Alpha
          teamAPlayers.forEach((p, idx) => {{
            if (teamBWins) {{
              // Fall forward onto the turf!
              p.rotation.z = -(Math.PI / 2.05) * fallProgress;
              p.position.y = 0.18 * fallProgress;
            }} else if (teamAWins) {{
              // Victory jump!
              p.rotation.z = 0;
              p.position.y = Math.abs(Math.sin(tick * 1.5 + idx)) * 0.45;
            }} else {{
              // Pulling lean + pulse
              p.rotation.z = -0.26 - Math.sin(tick + idx * 0.8) * 0.06;
            }}
          }});

          // Animate Team Omega
          teamBPlayers.forEach((p, idx) => {{
            if (teamAWins) {{
              // Fall forward onto the turf!
              p.rotation.z = (Math.PI / 2.05) * fallProgress;
              p.position.y = 0.18 * fallProgress;
            }} else if (teamBWins) {{
              // Victory jump!
              p.rotation.z = 0;
              p.position.y = Math.abs(Math.sin(tick * 1.5 + idx)) * 0.45;
            }} else {{
              // Pulling lean + pulse
              p.rotation.z = 0.26 + Math.sin(tick + idx * 0.8 + 0.5) * 0.06;
            }}
          }});

          renderer.render(scene, camera);
        }}

        animate();

        window.addEventListener("resize", () => {{
          const newW = container.clientWidth || 900;
          camera.aspect = newW / height;
          camera.updateProjectionMatrix();
          renderer.setSize(newW, height);
        }});
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=232)


def render_footer() -> None:
    """Renders the fixed bottom branding bar."""
    st.markdown(
        '<div class="brand-footer">🪢 <b>Tug-of-War Maths, Engineering &amp; IQ Arena</b> • Built by <b>Tanakala AI Solutions</b></div>',
        unsafe_allow_html=True,
    )
