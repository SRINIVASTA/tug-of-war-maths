import streamlit as st
import streamlit.components.v1 as components


def sync_voice_params(streams: tuple, win_options: tuple) -> None:
    """Applies voice-requested stream or question-count changes cleanly via query_params."""
    params = st.query_params
    changed = False

    if "v_stream" in params:
        try:
            idx = int(params["v_stream"])
            if 0 <= idx < len(streams):
                st.session_state.stream = streams[idx]
                changed = True
        except ValueError:
            pass
        del params["v_stream"]

    if "v_limit" in params:
        try:
            val = int(params["v_limit"])
            if val in win_options:
                st.session_state.win_threshold = val
                changed = True
        except ValueError:
            pass
        del params["v_limit"]

    if changed:
        st.session_state.rope_pos = 0
        st.session_state.team_a_score = 0
        st.session_state.team_b_score = 0
        st.session_state.q_count_a = 0
        st.session_state.q_count_b = 0
        st.session_state.seen_a = set()
        st.session_state.seen_b = set()
        st.session_state.celebrated = False
        for key in ("prob_a", "prob_b", "start_a", "start_b"):
            st.session_state.pop(key, None)
        st.rerun()


def inject_voice_control() -> None:
    """Injects a floating voice controller for Streams, Questions, Reset, CSV, and Team A/B buttons."""
    voice_html = """
    <script>
    (function() {
        const parentDoc = window.parent.document;
        const parentWin = window.parent;

        if (parentDoc.getElementById('arena-voice-wrapper')) return;

        const wrapper = parentDoc.createElement('div');
        wrapper.id = 'arena-voice-wrapper';
        Object.assign(wrapper.style, {
            position: 'fixed',
            bottom: '42px',
            right: '12px',
            left: '12px',
            zIndex: '999999',
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '8px',
            pointerEvents: 'none'
        });

        const guide = parentDoc.createElement('div');
        guide.id = 'arena-voice-guide';
        guide.innerHTML = '💡 Say: <b>"Team A [ans]"</b> • <b>"Team B [ans]"</b> • <b>"Class 1 / MPC / GATE"</b> • <b>"10 questions"</b> • <b>"Reset"</b> • <b>"CSV"</b>';
        Object.assign(guide.style, {
            display: 'none',
            background: 'rgba(15, 23, 42, 0.94)',
            color: '#e2e8f0',
            border: '1px solid #38bdf8',
            borderRadius: '50px',
            padding: '6px 14px',
            fontSize: '12px',
            boxShadow: '0 4px 14px rgba(0,0,0,0.55)',
            pointerEvents: 'auto',
            maxWidth: '75vw',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis'
        });

        const btn = parentDoc.createElement('button');
        btn.id = 'arena-voice-btn';
        btn.innerText = '🎙️ Voice: OFF';
        Object.assign(btn.style, {
            background: '#1e293b',
            color: '#f8fafc',
            border: '2px solid #38bdf8',
            borderRadius: '50px',
            padding: '7px 14px',
            fontWeight: '700',
            fontSize: '12px',
            cursor: 'pointer',
            boxShadow: '0 4px 14px rgba(0,0,0,0.55)',
            pointerEvents: 'auto',
            flexShrink: '0'
        });

        wrapper.appendChild(guide);
        wrapper.appendChild(btn);
        parentDoc.body.appendChild(wrapper);

        const defaultGuideHTML = guide.innerHTML;
        const SpeechRecognition = parentWin.SpeechRecognition || parentWin.webkitSpeechRecognition;
        let recognition = null;
        let isListening = false;

        const wordMap = {
            "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
            "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
            "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13",
            "fourteen": "14", "fifteen": "15", "sixteen": "16", "seventeen": "17",
            "eighteen": "18", "nineteen": "19", "twenty": "20", "thirty": "30",
            "forty": "40", "fifty": "50", "hundred": "100", "minus ": "-"
        };

        function normalize(text) {
            let s = text.toLowerCase().trim().replace(/[.,!?]/g, "");
            for (const [w, d] of Object.entries(wordMap)) {
                s = s.replace(new RegExp("\\\\b" + w + "\\\\b", "g"), d);
            }
            return s;
        }

        // Exact index mapping to STREAMS tuple in app.py (0 to 13)
        const streamKeywords = [
            { keys: ["brain", "iq", "logical", "reasoning"], idx: 0 },
            { keys: ["class 1", "1st class", "first class"], idx: 1 },
            { keys: ["class 2", "class 3", "class 4", "class 5", "2 to 5", "2-5"], idx: 2 },
            { keys: ["class 6", "class 7", "class 8", "6 to 8", "6-8"], idx: 3 },
            { keys: ["class 9", "class 10", "9 to 10", "9-10"], idx: 4 },
            { keys: ["mpc"], idx: 5 },
            { keys: ["bipc", "by pc", "biology"], idx: 6 },
            { keys: ["mec", "cec", "commerce"], idx: 7 },
            { keys: ["eapcet", "jee", "entrance"], idx: 8 },
            { keys: ["gate"], idx: 9 },
            { keys: ["cse", "it", "computer"], idx: 10 },
            { keys: ["ece", "eee", "electronics", "electrical"], idx: 11 },
            { keys: ["mechanical", "mech"], idx: 12 },
            { keys: ["civil"], idx: 13 }
        ];

        function applyParamAndReload(key, val) {
            const url = new URL(parentWin.location.href);
            url.searchParams.set(key, val);
            if (isListening) url.searchParams.set("v_auto", "1");
            parentWin.location.href = url.toString();
        }

        if (SpeechRecognition) {
            recognition = new SpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = false;
            recognition.lang = 'en-IN';

            recognition.onresult = (event) => {
                const raw = event.results[event.results.length - 1][0].transcript;
                let sp = normalize(raw);
                guide.innerHTML = '🗣️ Heard: <b>"' + raw.trim() + '"</b>';

                // 1. Reset button
                if (/reset|restart|new match|new game/.test(sp)) {
                    for (let b of parentDoc.querySelectorAll('button')) {
                        if ((b.innerText || "").toLowerCase().includes("reset")) {
                            b.click();
                            break;
                        }
                    }
                }
                // 2. CSV Report button
                else if (/csv|export|download|report/.test(sp)) {
                    for (let b of parentDoc.querySelectorAll('button, a')) {
                        if ((b.innerText || "").toLowerCase().includes("csv")) {
                            b.click();
                            break;
                        }
                    }
                }
                // 3. Questions per Team (3, 5, 7, 10, 20, 50)
                else if (/question|match/.test(sp)) {
                    const qMatch = sp.match(/\\b(3|5|7|10|20|50)\\b/);
                    if (qMatch) {
                        applyParamAndReload("v_limit", qMatch[1]);
                        return;
                    }
                }
                // 4. Curriculum Stream (0 to 13)
                else {
                    let foundIdx = -1;
                    for (let item of streamKeywords) {
                        if (item.keys.some(k => sp.includes(k))) {
                            foundIdx = item.idx;
                            break;
                        }
                    }

                    if (foundIdx !== -1) {
                        applyParamAndReload("v_stream", foundIdx);
                        return;
                    }

                    // 5. Team A / Team B Answer Buttons
                    let side = "any";
                    if (/team a|team alpha|left|blue|team 1/.test(sp)) {
                        side = "left";
                        sp = sp.replace(/team a|team alpha|left|blue|team 1/g, "").trim();
                    } else if (/team b|team omega|right|yellow|team 2/.test(sp)) {
                        side = "right";
                        sp = sp.replace(/team b|team omega|right|yellow|team 2/g, "").trim();
                    }

                    const half = parentWin.innerWidth / 2;
                    for (let b of parentDoc.querySelectorAll('button')) {
                        if (b.id === 'arena-voice-btn') continue;
                        const lbl = (b.innerText || "").trim().toLowerCase();
                        if (!lbl || lbl.includes("reset") || lbl.includes("csv")) continue;

                        const r = b.getBoundingClientRect();
                        if (r.width === 0 || r.height === 0) continue;

                        const isLeft = (r.left + r.width / 2) < half;
                        if (side === "left" && !isLeft) continue;
                        if (side === "right" && isLeft) continue;

                        const compactLbl = lbl.replace(/\\s+/g, "");
                        const compactSp = sp.replace(/\\s+/g, "");
                        if (lbl === sp || compactLbl === compactSp) {
                            b.click();
                            break;
                        }
                    }
                }

                setTimeout(() => {
                    if (isListening) guide.innerHTML = defaultGuideHTML;
                }, 2200);
            };

            recognition.onend = () => {
                if (isListening) {
                    try { recognition.start(); } catch (e) {}
                }
            };
        }

        function startVoice() {
            if (!recognition) {
                alert("Please open in Google Chrome, Edge, or Safari to use Voice Mode.");
                return;
            }
            isListening = true;
            try { recognition.start(); } catch (e) {}
            btn.style.background = '#059669';
            btn.style.borderColor = '#34d399';
            btn.innerText = '🎙️ Listening...';
            guide.style.display = 'block';
            guide.innerHTML = defaultGuideHTML;
        }

        function stopVoice() {
            isListening = false;
            if (recognition) recognition.stop();
            btn.style.background = '#1e293b';
            btn.style.borderColor = '#38bdf8';
            btn.innerText = '🎙️ Voice: OFF';
            guide.style.display = 'none';
        }

        btn.onclick = () => {
            if (!isListening) startVoice();
            else stopVoice();
        };

        // Keep mic active automatically after switching Subject or Questions
        const initUrl = new URL(parentWin.location.href);
        if (initUrl.searchParams.get("v_auto") === "1") {
            initUrl.searchParams.delete("v_auto");
            parentWin.history.replaceState({}, "", initUrl.toString());
            setTimeout(startVoice, 400);
        }
    })();
    </script>
    """
    components.html(voice_html, height=0, width=0)
