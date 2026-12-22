import streamlit as st
import streamlit.components.v1 as components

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
    """Stores streams and win options in session state."""
    st.session_state["_voice_streams"] = tuple(streams)
    st.session_state["_voice_win_options"] = tuple(win_options)


def inject_voice_control() -> None:
    """Injects the continuous Web Speech API voice controller into the parent Streamlit DOM."""
    voice_html = r"""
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
        guide.innerHTML = '💡 Say: <b>"Team A answer [ans]"</b> • <b>"Team B answer [ans]"</b> • <b>"Select MPC / GATE"</b> • <b>"Select 10 questions"</b> • <b>"Reset"</b>';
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
            "zero": "0", "one": "1", "won": "1",
            "two": "2", "to": "2", "too": "2",
            "three": "3", "tree": "3",
            "four": "4", "for": "4",
            "five": "5", "fine": "5",
            "six": "6", "seven": "7", "eight": "8", "nine": "9",
            "ten": "10", "eleven": "11", "twelve": "12",
            "thirteen": "13", "fourteen": "14", "fifteen": "15",
            "sixteen": "16", "seventeen": "17", "eighteen": "18",
            "nineteen": "19", "twenty": "20", "thirty": "30",
            "forty": "40", "fifty": "50", "hundred": "100",
            "minus ": "-", "negative ": "-", "equals ": "=", "equal ": "="
        };

        function normalize(text) {
            let s = text.toLowerCase().trim().replace(/[.,!?]/g, "");
            for (const [w, d] of Object.entries(wordMap)) {
                s = s.replace(new RegExp("\\b" + w + "\\b", "g"), d);
            }
            return s;
        }

        const streamLabels = [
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
            "B.Tech - Civil (Structures, Concrete & Geotech)"
        ];

        const winLabels = [
            "3 Questions / Team",
            "5 Questions / Team",
            "7 Questions / Team",
            "10 Questions / Team",
            "20 Questions / Team",
            "50 Questions / Team"
        ];

        const streamKeywords = [
            { keys: ["brain training", "brain", "training", "iq", "logical", "reasoning", "puzzle", "puzzles"], idx: 0 },
            { keys: ["class 1", "1st class", "first class", "1 class"], idx: 1 },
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

        const winOptions =;

        function selectStreamlitOption(boxIndex, optionIndex) {
            const boxes = parentDoc.querySelectorAll('[data-baseweb="select"]');
            const box = boxes[boxIndex];
            if (!box) return;

            const targetText = boxIndex === 0 ? streamLabels[optionIndex] : winLabels[optionIndex];
            if (!targetText) return;

            // 1. Click the inner BaseWeb wrapper div to open the dropdown
            const clickable = box.firstElementChild || box;
            clickable.click();

            setTimeout(() => {
                // 2. Filter via React's native input setter on desktop viewports
                const input = box.querySelector('input');
                if (input && !input.readOnly) {
                    const nativeSetter = Object.getOwnPropertyDescriptor(parentWin.HTMLInputElement.prototype, 'value').set;
                    nativeSetter.call(input, targetText);
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                }

                // 3. Locate the option in the portal listbox (scrolling if virtualized on mobile)
                setTimeout(() => {
                    const listbox = parentDoc.querySelector('ul[role="listbox"]');
                    if (listbox && (!input || input.readOnly)) {
                        listbox.scrollTop = optionIndex * 40;
                    }
                    setTimeout(() => {
                        const options = Array.from(parentDoc.querySelectorAll('[role="option"]'));
                        const match = options.find(el => (el.innerText || "").trim() === targetText) || options[optionIndex];
                        if (match) {
                            match.scrollIntoView({ block: 'nearest' });
                            match.click();
                        }
                    }, 60);
                }, 100);
            }, 120);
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
                // 3. Questions per Team dropdown (e.g., "select 10 questions", "20 questions")
                else if (/question|match|round/.test(sp)) {
                    const qMatch = sp.match(/\b(3|5|7|10|20|50)\b/);
                    if (qMatch) {
                        const qIdx = winOptions.indexOf(parseInt(qMatch[1], 10));
                        if (qIdx !== -1) {
                            selectStreamlitOption(1, qIdx);
                        }
                    }
                }
                // 4. Curriculum Stream dropdown (e.g., "select GATE", "choose MPC", "change stream to Civil")
                else {
                    let foundIdx = -1;
                    if (!/\b(team a|team alpha|team 1|team b|team omega|team 2|answer)\b/.test(sp)) {
                        const cleanStreamSp = sp.replace(/\b(select|choose|pick|open|change|switch|stream|dropdown|menu|to)\b/g, " ").trim();
                        for (let item of streamKeywords) {
                            if (item.keys.some(k => cleanStreamSp.includes(k))) {
                                foundIdx = item.idx;
                                break;
                            }
                        }
                    }

                    if (foundIdx !== -1) {
                        selectStreamlitOption(0, foundIdx);
                    } else {
                        // 5. Team A / Team B Answer Buttons (e.g., "Team A answer 42", "Team B answer is -5")
                        let side = "any";
                        if (/team a|team alpha|left|blue|team 1/.test(sp)) {
                            side = "left";
                            sp = sp.replace(/team a|team alpha|left|blue|team 1/g, "");
                        } else if (/team b|team omega|right|yellow|team 2/.test(sp)) {
                            side = "right";
                            sp = sp.replace(/team b|team omega|right|yellow|team 2/g, "");
                        }

                        sp = sp.replace(/\b(the|answer|is|equals|equal|option|choice|select|click)\b/g, "").trim();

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

                            const compactLbl = lbl.replace(/\s+/g, "");
                            const compactSp = sp.replace(/\s+/g, "");
                            if (lbl === sp || compactLbl === compactSp) {
                                b.click();
                                break;
                            }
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
    })();
    </script>
    """
    components.html(voice_html, height=1, width=1)
