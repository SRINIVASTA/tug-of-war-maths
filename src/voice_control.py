import streamlit.components.v1 as components


def sync_voice_params(streams: tuple, win_options: tuple) -> None:
    """Kept for backward compatibility with app.py."""
    pass


def inject_voice_control() -> None:
    """Injects a floating hands-free Google Web Speech controller without touching app.py."""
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
        guide.innerHTML = '💡 Say: <b>"Team A [ans]"</b> • <b>"Team B [ans]"</b> • <b>"Brain Training / Class 1 / MPC"</b> • <b>"10 questions"</b> • <b>"Reset"</b>';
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
            "zero": "0", "one": "1", "won": "1", "first": "1",
            "two": "2", "to": "2", "too": "2", "second": "2",
            "three": "3", "tree": "3", "third": "3",
            "four": "4", "for": "4", "fourth": "4",
            "five": "5", "fifth": "5", "fine": "5",
            "six": "6", "seven": "7", "eight": "8", "nine": "9",
            "ten": "10", "tenth": "10", "eleven": "11", "twelve": "12",
            "thirteen": "13", "fourteen": "14", "fifteen": "15",
            "sixteen": "16", "seventeen": "17", "eighteen": "18",
            "nineteen": "19", "twenty": "20", "thirty": "30",
            "forty": "40", "fifty": "50", "hundred": "100", "minus ": "-"
        };

        function normalize(text) {
            let s = text.toLowerCase().trim().replace(/[.,!?]/g, "");
            for (const [w, d] of Object.entries(wordMap)) {
                s = s.replace(new RegExp("\\b" + w + "\\b", "g"), d);
            }
            return s;
        }

        const streamKeywords = [
            { keys: ["brain training", "brain", "training", "iq", "logical", "reasoning", "puzzle", "puzzles"], matchText: "Brain Training" },
            { keys: ["class 1", "1st class", "1 class"], matchText: "Class 1 (" },
            { keys: ["class 2", "class 3", "class 4", "class 5", "2 to 5", "2-5"], matchText: "Class 2-5" },
            { keys: ["class 6", "class 7", "class 8", "6 to 8", "6-8"], matchText: "Class 6-8" },
            { keys: ["class 9", "class 10", "9 to 10", "9-10"], matchText: "Class 9-10" },
            { keys: ["mpc"], matchText: "Inter - MPC" },
            { keys: ["bipc", "by pc", "biology"], matchText: "Inter - BiPC" },
            { keys: ["mec", "cec", "commerce"], matchText: "Inter - MEC" },
            { keys: ["eapcet", "jee", "entrance"], matchText: "Entrance - EAPCET" },
            { keys: ["gate"], matchText: "Competitive - GATE" },
            { keys: ["cse", "it", "computer"], matchText: "B.Tech - CSE" },
            { keys: ["ece", "eee", "electronics", "electrical"], matchText: "B.Tech - ECE" },
            { keys: ["mechanical", "mech"], matchText: "B.Tech - Mechanical" },
            { keys: ["civil"], matchText: "B.Tech - Civil" }
        ];
        // Invokes React's internal __reactProps$ onClick/onMouseDown directly
        function triggerReactClick(el) {
            if (!el) return false;
            const propsKey = Object.keys(el).find(k => k.startsWith('__reactProps$'));
            if (propsKey && el[propsKey]) {
                const props = el[propsKey];
                const fakeEvent = {
                    preventDefault: () => {},
                    stopPropagation: () => {},
                    target: el,
                    currentTarget: el,
                    button: 0
                };
                if (typeof props.onMouseDown === 'function') props.onMouseDown(fakeEvent);
                if (typeof props.onClick === 'function') {
                    props.onClick(fakeEvent);
                    return true;
                }
            }
            el.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, view: parentWin }));
            el.click();
            return false;
        }

        // Opens BaseWeb selectbox via React props and clicks the matching option via React props
        function selectDropdownOption(selectIndex, targetSubstring) {
            const selects = parentDoc.querySelectorAll('[data-baseweb="select"]');
            const box = selects[selectIndex];
            if (!box) return;

            // Open dropdown by triggering React onClick on the select container and its children
            const openTargets = [
                box.querySelector('[role="combobox"]'),
                box.querySelector('input'),
                box.firstElementChild,
                box
            ].filter(Boolean);

            for (const t of openTargets) {
                triggerReactClick(t);
            }

            let tries = 0;
            const timer = setInterval(() => {
                tries++;
                const options = Array.from(
                    parentDoc.querySelectorAll('[role="listbox"] [role="option"], ul[role="listbox"] li, [data-baseweb="menu"] li')
                );
                if (options.length > 0) {
                    clearInterval(timer);
                    const needle = targetSubstring.toLowerCase();
                    const match = options.find(opt => (opt.innerText || "").toLowerCase().includes(needle));
                    if (match) {
                        match.scrollIntoView({ block: 'nearest' });
                        // Trigger React onClick on both the <li> and its inner <div>
                        triggerReactClick(match);
                        if (match.firstElementChild) {
                            triggerReactClick(match.firstElementChild);
                        }
                    }
                    return;
                }
                if (tries >= 25) clearInterval(timer);
            }, 50);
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
                // 3. Questions per Team dropdown (index 1: matches "3 Questions / Team", "5 Questions / Team", etc.)
                else if (/question|match|round/.test(sp)) {
                    const qMatch = sp.match(/\b(3|5|7|10|20|50)\b/);
                    if (qMatch) {
                        selectDropdownOption(1, qMatch[1] + " Questions");
                    }
                }
                // 4. Curriculum Stream dropdown (index 0)
                else {
                    let matchedText = null;
                    for (let item of streamKeywords) {
                        if (item.keys.some(k => sp.includes(k))) {
                            matchedText = item.matchText;
                            break;
                        }
                    }

                    if (matchedText) {
                        selectDropdownOption(0, matchedText);
                    } else {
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
    components.html(voice_html, height=0, width=0)
