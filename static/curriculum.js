/* French Tutor - v3 curriculum lesson screen (IS_PLANI.md phase 1)
 *
 * Renders GET /api/curriculum/day/{day}: dialogue, grammar, TR note, vocabulary,
 * practice, speaking, quiz, homework, culture, review and exams. Every answer is
 * checked on the server (POST /api/curriculum/check) and stored per attempt.
 */
(function () {
    'use strict';

    const API = (window.location && window.location.origin) || 'http://localhost:8000';

    const state = {
        initialized: false,
        weeks: [],
        weekDetail: null,
        week: null,
        day: null,
        navigation: 0,
        payload: null,
        items: new Map(),
        answers: new Map(),
        results: new Map(),
        audioCache: new Map(),
        audio: null,
        playToken: 0,
        playCancel: null,
        voices: {
            f: 'fr-FR-DeniseNeural',
            m: 'fr-FR-HenriNeural',
            default: 'fr-FR-DeniseNeural',
            slow_rate: '-25%'
        }
    };

    const SECTION_META = {
        DIALOGUE: { icon: '💬', title: 'Dialogue' },
        REVIEW: { icon: '🔁', title: 'Review' },
        GRAMMAR: { icon: '📖', title: 'Grammar' },
        'TR NOTE': { icon: '🇹🇷', title: 'Turkish note' },
        EXAM: { icon: '📝', title: 'Exam' },
        VOCABULARY: { icon: '🔤', title: 'Vocabulary' },
        PRACTICE: { icon: '✍️', title: 'Practice' },
        SPEAKING: { icon: '🎤', title: 'Speaking' },
        QUIZ: { icon: '🧠', title: 'Quiz' },
        HOMEWORK: { icon: '📝', title: 'Homework' },
        CULTURE: { icon: '🌍', title: 'Culture' }
    };

    const EXAM_SECTION_LABELS = {
        CO: 'Compréhension de l’oral (listening)',
        CE: 'Compréhension des écrits (reading)',
        PE: 'Production écrite (writing)',
        PO: 'Production orale (speaking)'
    };

    const AUTO_TYPES = new Set([
        'mcq', 'true_false', 'fill_blank', 'translate', 'reorder', 'match',
        'listen_mcq', 'listen_write', 'dictation', 'read_answer', 'rule'
    ]);

    /* ------------------------------------------------------------------ *
     * DOM helpers
     * ------------------------------------------------------------------ */

    function make(tag, props, ...children) {
        const node = document.createElement(tag);
        if (props) {
            Object.entries(props).forEach(([key, value]) => {
                if (value === null || value === undefined || value === false) {
                    return;
                }
                if (key === 'class') {
                    node.className = value;
                } else if (key === 'text') {
                    node.textContent = value;
                } else if (key === 'html') {
                    node.innerHTML = value; // only pre-escaped markdown output
                } else if (key === 'dataset') {
                    Object.assign(node.dataset, value);
                } else if (key.slice(0, 2) === 'on' && typeof value === 'function') {
                    node.addEventListener(key.slice(2).toLowerCase(), value);
                } else if (value === true) {
                    node.setAttribute(key, '');
                } else {
                    node.setAttribute(key, String(value));
                }
            });
        }
        children.flat(Infinity).forEach((child) => {
            if (child === null || child === undefined || child === false) {
                return;
            }
            node.append(child instanceof Node ? child : document.createTextNode(String(child)));
        });
        return node;
    }

    function button(label, onClick, className) {
        return make('button', {
            class: className || 'btn-secondary',
            type: 'button',
            text: label,
            onclick: onClick
        });
    }

    // Shown when the server received a recording with no sound at all.
    const SILENT_MIC_MESSAGE = 'No sound reached the microphone, so nothing could be checked. '
        + 'It may be muted, the wrong microphone may be selected, or another window or app '
        + '(a video, a call) may be holding it. Fix that, then record again.';

    const NOTHING_RECOGNISED_MESSAGE = 'Sound was recorded, but no words were recognised. '
        + 'Speak once the button shows "Stop" (the microphone needs a moment to open), '
        + 'a little louder and closer, then press Stop. Short sentences are easy to clip.';

    function chip(label, extraClass) {
        return make('span', { class: 'cur-chip' + (extraClass ? ' ' + extraClass : ''), text: label });
    }

    function escapeHtml(value) {
        return String(value === null || value === undefined ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    /* ------------------------------------------------------------------ *
     * API helpers
     * ------------------------------------------------------------------ */

    async function getJSON(url) {
        const response = await fetch(API + url, { headers: { Accept: 'application/json' } });
        if (!response.ok) {
            throw await responseError(response);
        }
        return response.json();
    }

    async function postJSON(url, body) {
        const response = await fetch(API + url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
            body: JSON.stringify(body)
        });
        if (!response.ok) {
            throw await responseError(response);
        }
        return response.json();
    }

    async function responseError(response) {
        let message = 'HTTP ' + response.status;
        let code;
        try {
            const data = await response.json();
            if (data && data.detail) {
                if (typeof data.detail === 'string') {
                    message = data.detail;
                } else if (data.detail.message) {
                    message = data.detail.message;
                    code = data.detail.code;
                } else {
                    message = JSON.stringify(data.detail);
                }
            }
        } catch (err) {
            /* not JSON */
        }
        const error = new Error(message);
        error.code = code;
        return error;
    }

    function setStatus(message, isError) {
        const node = document.getElementById('cur-status');
        if (!node) {
            return;
        }
        node.textContent = message || '';
        node.classList.toggle('error', Boolean(isError));
    }

    /* ------------------------------------------------------------------ *
     * Text to speech (cached on the server; blob URLs cached here too)
     * ------------------------------------------------------------------ */

    async function audioUrl(text, options) {
        // Returns { url, playbackRate }. Pocket TTS cannot change its speaking
        // rate, so the server answers a slow request with normal-speed audio
        // plus X-TTS-Playback-Rate; the browser slows it down itself (pitch is
        // preserved), which needs no network round trip.
        const opts = options || {};
        const voice = opts.voice || state.voices.default;
        const slow = Boolean(opts.slow);
        const key = [voice, slow ? 'slow' : 'normal', text].join('|');
        const cached = state.audioCache.get(key);
        if (cached) {
            return cached;
        }

        const body = { text: text, voice: voice };
        if (slow && state.voices.slow_rate) {
            body.rate = state.voices.slow_rate;
        }
        const response = await fetch(API + '/api/audio/tts', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        if (!response.ok) {
            throw await responseError(response);
        }
        const headerRate = Number(response.headers.get('X-TTS-Playback-Rate'));
        const clip = {
            url: URL.createObjectURL(await response.blob()),
            playbackRate: Number.isFinite(headerRate) && headerRate > 0 ? headerRate : 1
        };
        state.audioCache.set(key, clip);
        return clip;
    }

    /* Tell the learner (and support) which speed is actually playing. */
    function announceClip(clip) {
        const rate = clip && clip.playbackRate ? clip.playbackRate : 1;
        if (rate < 0.999) {
            setStatus('🐢 Slow playback (' + rate.toFixed(2) + '×)', false);
        } else {
            setStatus('🔊 Normal playback (1.00×)', false);
        }
    }

    async function speak(text, options) {
        // A single line click interrupts a running "play whole dialogue" pass.
        stopPlayback();
        const token = state.playToken;
        const clip = await audioUrl(text, options);
        if (token !== state.playToken) {
            return;
        }

        if (state.audio) {
            state.audio.pause();
        }
        state.audio = new Audio(clip.url);
        state.audio.playbackRate = clip.playbackRate;
        announceClip(clip);
        await state.audio.play();
    }

    /* Play a list of clips one after another; resolves when finished or stopped. */

    function playClip(clip, token) {
        return new Promise((resolve, reject) => {
            const audio = new Audio(clip.url);
            audio.playbackRate = clip.playbackRate || 1;
            announceClip(clip);
            state.audio = audio;

            const finish = (error) => {
                audio.onended = null;
                audio.onerror = null;
                if (state.audio === audio) {
                    state.audio = null;
                }
                state.playCancel = null;
                if (error) {
                    reject(error);
                } else {
                    resolve();
                }
            };

            state.playCancel = () => {
                audio.pause();
                finish(null);
            };
            if (token !== state.playToken) {
                finish(null);
                return;
            }

            audio.onended = () => finish(null);
            audio.onerror = () => finish(new Error('playback failed'));
            audio.play().catch((error) => finish(error));
        });
    }

    function stopPlayback() {
        state.playToken += 1;
        if (state.playCancel) {
            state.playCancel();
        } else if (state.audio) {
            state.audio.pause();
        }
    }

    async function playSequentially(entries, options) {
        const opts = options || {};
        const token = ++state.playToken;
        if (state.audio) {
            state.audio.pause();
        }

        for (const entry of entries) {
            if (token !== state.playToken) {
                return;
            }
            const clip = await audioUrl(entry.text, { voice: entry.voice, slow: Boolean(opts.slow) });
            if (token !== state.playToken) {
                return;
            }
            if (entry.node) {
                entry.node.classList.add('is-playing');
            }
            try {
                await playClip(clip, token);
            } finally {
                if (entry.node) {
                    entry.node.classList.remove('is-playing');
                }
            }
        }
    }

    function ttsButton(text, options) {
        const opts = options || {};
        const node = make('button', {
            class: 'cur-tts',
            type: 'button',
            title: opts.title || 'Listen',
            text: opts.slow ? '🐢' : '🔊',
            'aria-label': opts.title || 'Listen'
        });
        node.addEventListener('click', async (event) => {
            event.preventDefault();
            event.stopPropagation();
            node.setAttribute('aria-busy', 'true');
            try {
                await speak(text, opts);
            } catch (err) {
                setStatus('Audio failed: ' + err.message, true);
            } finally {
                node.removeAttribute('aria-busy');
            }
        });
        return node;
    }

    function audioButtons(text, options) {
        const opts = options || {};
        return make(
            'div',
            { class: 'cur-audio-btns' },
            ttsButton(text, opts),
            ttsButton(text, Object.assign({}, opts, { slow: true, title: 'Listen slowly' }))
        );
    }

    /* ------------------------------------------------------------------ *
     * Markdown (small, safe subset: headings, tables, lists, quotes, bold)
     * ------------------------------------------------------------------ */

    function inlineMd(text) {
        let out = escapeHtml(text);
        out = out.replace(/`([^`]+)`/g, '<code>$1</code>');
        out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        out = out.replace(/(^|[\s(«"'])\*([^*\n]+)\*(?=$|[\s).,;:!?»"'])/g, '$1<em>$2</em>');
        return out;
    }

    function renderMarkdown(markdown) {
        if (!markdown) {
            return '';
        }
        const lines = String(markdown).replace(/\r\n/g, '\n').split('\n');
        const out = [];
        let index = 0;

        const isTableRow = (line) => /^\s*\|/.test(line);
        const isList = (line) => /^\s*([-*]|\d+\.)\s+/.test(line);

        while (index < lines.length) {
            const line = lines[index];

            if (!line.trim()) {
                index += 1;
                continue;
            }

            const heading = /^(#{2,6})\s+(.*)$/.exec(line);
            if (heading) {
                const level = Math.min(6, heading[1].length + 1);
                out.push('<h' + level + ' class="cur-md-h">' + inlineMd(heading[2]) + '</h' + level + '>');
                index += 1;
                continue;
            }

            if (isTableRow(line)) {
                const rows = [];
                while (index < lines.length && isTableRow(lines[index])) {
                    rows.push(lines[index]);
                    index += 1;
                }
                const cells = rows
                    .filter((row) => !/^\s*\|[\s:|-]+\|\s*$/.test(row))
                    .map((row) => row.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((cell) => cell.trim()));
                if (cells.length) {
                    let table = '<table class="cur-md-table">';
                    table += '<thead><tr>' + cells[0].map((cell) => '<th>' + inlineMd(cell) + '</th>').join('') + '</tr></thead>';
                    if (cells.length > 1) {
                        table += '<tbody>' + cells.slice(1).map((row) => (
                            '<tr>' + row.map((cell) => '<td>' + inlineMd(cell) + '</td>').join('') + '</tr>'
                        )).join('') + '</tbody>';
                    }
                    table += '</table>';
                    out.push(table);
                }
                continue;
            }

            if (isList(line)) {
                const ordered = /^\s*\d+\./.test(line);
                const tag = ordered ? 'ol' : 'ul';
                const items = [];
                while (index < lines.length && isList(lines[index])) {
                    items.push(lines[index].replace(/^\s*([-*]|\d+\.)\s+/, ''));
                    index += 1;
                }
                out.push('<' + tag + '>' + items.map((item) => '<li>' + inlineMd(item) + '</li>').join('') + '</' + tag + '>');
                continue;
            }

            if (/^\s*>\s?/.test(line)) {
                const quote = [];
                while (index < lines.length && /^\s*>\s?/.test(lines[index])) {
                    quote.push(lines[index].replace(/^\s*>\s?/, ''));
                    index += 1;
                }
                out.push('<blockquote class="cur-md-quote">' + quote.map((row) => inlineMd(row)).join('<br>') + '</blockquote>');
                continue;
            }

            const paragraph = [];
            while (index < lines.length && lines[index].trim() &&
                !/^(#{2,6})\s+/.test(lines[index]) && !isTableRow(lines[index]) &&
                !isList(lines[index]) && !/^\s*>\s?/.test(lines[index])) {
                paragraph.push(lines[index].trim());
                index += 1;
            }
            out.push('<p>' + inlineMd(paragraph.join(' ')) + '</p>');
        }
        return out.join('\n');
    }

    const FRENCH_HINT = /\b(je|tu|il|elle|on|nous|vous|ils|elles|le|la|les|un|une|des|du|de|au|aux|est|sont|ai|as|ont|ne|pas|que|qui|pour|dans|avec|chez|mon|ma|mes|ton|ta|tes|son|sa|ses|notre|votre|leur|ce|cet|cette|ces|et|ou|mais|si|quand|comme|tres|très|plus|moins|tout|tous)\b/i;

    function looksFrench(text) {
        if (/[àâäçéèêëîïôöùûüÿœæ]/i.test(text)) {
            return true;
        }
        if (/\b(c|j|l|d|n|m|t|s|qu|jusqu|lorsqu|puisqu)'/i.test(text)) {
            return true;
        }
        const words = text.trim().split(/\s+/);
        return words.length >= 3 && FRENCH_HINT.test(text);
    }

    function decorateFrenchQuotes(root) {
        const targets = root.querySelectorAll('p, li, td');
        targets.forEach((node) => {
            const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
            const textNodes = [];
            while (walker.nextNode()) {
                textNodes.push(walker.currentNode);
            }
            textNodes.forEach((textNode) => {
                const text = textNode.nodeValue || '';
                const pattern = /"([^"]{3,120})"|«\s*([^»]{3,120}?)\s*»/g;
                let match;
                let last = 0;
                let fragment = null;

                while ((match = pattern.exec(text))) {
                    const quoted = match[1] || match[2] || '';
                    if (!looksFrench(quoted)) {
                        continue;
                    }
                    if (!fragment) {
                        fragment = document.createDocumentFragment();
                    }
                    fragment.append(document.createTextNode(text.slice(last, match.index)));
                    fragment.append(document.createTextNode(match[0]));
                    const listen = ttsButton(quoted, { title: 'Listen to the French example' });
                    listen.classList.add('cur-inline-tts');
                    fragment.append(listen);
                    last = match.index + match[0].length;
                }

                if (!fragment) {
                    return;
                }
                fragment.append(document.createTextNode(text.slice(last)));
                if (textNode.parentNode) {
                    textNode.parentNode.replaceChild(fragment, textNode);
                }
            });
        });
    }

    // Table columns that hold English or a row label, not French to listen to.
    // (Collected from the headers of the 156 week files; anything else is read.)
    // A header left empty is not listed here: the first one is a row-label column
    // (see FRENCH_LABEL) and a later one continues the column before it.
    const NON_FRENCH_COLUMNS = new Set([
        'english', 'meaning', 'translation', 'türkçe', 'turkish', 'function', 'what it does',
        'what it is', 'note', 'notes', 'register', 'point', 'step', 'move', 'decision', 'trap',
        'tool', 'use', 'rule', 'effect', 'when', 'why', 'type', 'purpose', 'comment',
        // columns whose cells are English words (checked on the 156 weeks)
        'mood', 'week', 'need', 'length', 'element', 'number', 'paper', 'strength', 'degree',
        'level', 'what happens', 'layer', 'ne explétif'
    ]);
    // In a row-label column ("| | Être |") only the French pronouns are worth hearing.
    const FRENCH_LABEL = /^(?:je|tu|il|elle|on|nous|vous|ils|elles)(?:\s*\/\s*(?:il|elle|on|ils|elles))*$/i;

    function sayableText(text) {
        return String(text || '')
            .replace(/\([^)]*\)/g, ' ')                 // English glosses in parentheses
            .replace(/[\u274C\u2705\u26A0\uFE0F\u2192]/g, ' ')  // ❌ ✅ ⚠️ →
            .replace(/\s+\/\s+/g, ', ')                 // "il / elle / on"
            .replace(/\s+/g, ' ')
            .trim();
    }

    // Many tables explain in English ("what you do", "form"...). A cell with two of
    // these words, or one in a longer cell, is treated as English. Measured on the
    // 156 weeks: 21 of 3907 cells in French columns are silenced (mostly mixed),
    // and under 1 % of the cells that are read look English.
    const ENGLISH_WORDS = /\b(the|you|your|is|are|to|of|and|with|for|when|what|this|that|it|its|after|before|from|which|only|never|does|do|then|than|not|be|by|in|if|who|how|name|same|one|i)\b/gi;

    function looksEnglish(text) {
        const hits = (text.match(ENGLISH_WORDS) || []).length;
        return hits >= 2 || (hits >= 1 && text.split(/\s+/).length > 3);
    }

    function markSayable(node, text) {
        node.classList.add('cur-say');
        node.dataset.say = text;
        node.title = 'Click to listen';
    }

    /* Italic words (the curriculum's way of marking French in prose) and the
     * French cells of grammar tables are read aloud when clicked. */
    function decorateFrenchWords(root) {
        root.querySelectorAll('em').forEach((em) => {
            const text = sayableText(em.textContent);
            if (text) {
                markSayable(em, text);
            }
        });
        root.querySelectorAll('table.cur-md-table').forEach((table) => {
            // 'silent' (English column), 'label' (row labels) or 'french'
            const kinds = [];
            Array.from(table.querySelectorAll('thead th')).forEach((th, index) => {
                const header = th.textContent.trim().toLowerCase();
                if (header === '') {
                    kinds[index] = index === 0 ? 'label' : kinds[index - 1];
                } else {
                    kinds[index] = NON_FRENCH_COLUMNS.has(header) ? 'silent' : 'french';
                }
            });
            table.querySelectorAll('tbody tr').forEach((row) => {
                Array.from(row.children).forEach((cell, index) => {
                    const kind = kinds[index] || 'french';
                    if (kind === 'silent' || cell.querySelector('.cur-inline-tts')) {
                        return;  // English column, or a quoted example that has its own 🔊
                    }
                    const text = sayableText(cell.textContent);
                    if (!text || (kind === 'label' ? !FRENCH_LABEL.test(cell.textContent.trim()) : looksEnglish(text))) {
                        return;
                    }
                    markSayable(cell, text);
                });
            });
        });
    }

    function proseSection(markdown) {
        const body = make('div', { class: 'cur-prose', html: renderMarkdown(markdown) });
        decorateFrenchQuotes(body);
        decorateFrenchWords(body);
        return body;
    }

    /* ------------------------------------------------------------------ *
     * Accent bar: French letters a Turkish Q keyboard lacks (ç and ü are on it)
     * ------------------------------------------------------------------ */

    const ACCENTS = ['à', 'â', 'é', 'è', 'ê', 'ë', 'î', 'ï', 'ô', 'œ', 'ù', 'û', '«', '»'];
    let accentTarget = null;

    function isFrenchField(element) {
        return Boolean(element && element.matches
            && element.matches('textarea, input[type="text"], input:not([type])')
            && element.closest('#cur-lesson, #lvl-exam'));
    }

    function insertAccent(letter) {
        const field = accentTarget;
        if (!field || field.disabled || field.readOnly) {
            return;
        }
        const start = field.selectionStart ?? field.value.length;
        const end = field.selectionEnd ?? start;
        field.value = field.value.slice(0, start) + letter + field.value.slice(end);
        field.selectionStart = field.selectionEnd = start + letter.length;
        field.dispatchEvent(new Event('input', { bubbles: true }));
        field.focus();
    }

    function accentBar() {
        let bar = document.getElementById('cur-accent-bar');
        if (bar) {
            return bar;
        }
        bar = make('div', {
            id: 'cur-accent-bar',
            class: 'cur-accent-bar',
            role: 'toolbar',
            'aria-label': 'French letters (hold Shift for capitals)'
        });
        bar.hidden = true;
        ACCENTS.forEach((letter) => {
            const key = make('button', { type: 'button', class: 'cur-accent-key', text: letter, tabindex: '-1' });
            key.addEventListener('mousedown', (event) => event.preventDefault());  // keep the caret
            key.addEventListener('click', (event) => insertAccent(event.shiftKey ? letter.toUpperCase() : letter));
            bar.append(key);
        });
        document.body.append(bar);
        return bar;
    }

    /* ------------------------------------------------------------------ *
     * Sections
     * ------------------------------------------------------------------ */

    function sectionShell(name, children, count) {
        const meta = SECTION_META[name] || { icon: '•', title: name };
        const heading = make('h3', {}, meta.icon + ' ' + meta.title);
        if (count !== null && count !== undefined) {
            heading.append(make('span', { class: 'cur-section-count', text: String(count) }));
        }
        return make(
            'section',
            { class: 'cur-section' + (name === 'TR NOTE' ? ' cur-tr-note' : ''), dataset: { section: name } },
            heading,
            children
        );
    }

    function renderDialogue(dialogue) {
        const wrapper = make('div');
        const voices = state.voices;
        const lines = dialogue.lines || [];

        if (dialogue.scene) {
            wrapper.append(make('p', { class: 'cur-scene', text: dialogue.scene }));
        }

        // Play the whole dialogue in one click (lines keep their own 🔊 buttons).
        const entries = lines.map((line) => ({
            text: line.fr || '',
            voice: line.voice === 'm' ? (voices.m || voices.default) : (voices.f || voices.default)
        }));

        const playBtn = make('button', {
            class: 'cur-dialogue-play',
            type: 'button',
            text: '▶️ Play whole dialogue',
            title: 'Listen to every line in order'
        });
        const slowBtn = make('button', {
            class: 'cur-dialogue-play cur-dialogue-play-slow',
            type: 'button',
            text: '🐢 Slow',
            title: 'Listen to the whole dialogue slowly'
        });

        let playing = false;
        const setPlaying = (value) => {
            playing = value;
            playBtn.textContent = value ? '⏹ Stop' : '▶️ Play whole dialogue';
            playBtn.classList.toggle('is-playing', value);
            slowBtn.disabled = value;
            slowBtn.style.opacity = value ? '0.5' : '';
        };

        const start = async (slow) => {
            if (playing) {
                stopPlayback();
                setPlaying(false);
                return;
            }
            setPlaying(true);
            try {
                await playSequentially(entries, { slow: slow });
            } catch (err) {
                setStatus('Audio failed: ' + err.message, true);
            } finally {
                setPlaying(false);
            }
        };

        playBtn.addEventListener('click', (event) => {
            event.preventDefault();
            start(false);
        });
        slowBtn.addEventListener('click', (event) => {
            event.preventDefault();
            if (!playing) {
                start(true);
            }
        });

        if (entries.length > 1) {
            wrapper.append(make('div', { class: 'cur-dialogue-toolbar' }, playBtn, slowBtn));
        }

        lines.forEach((line, index) => {
            const voice = line.voice === 'm' ? (voices.m || voices.default) : (voices.f || voices.default);
            const frLine = make('div', { class: 'cur-line-fr', text: line.fr || '' });
            const row = make(
                'div',
                { class: 'cur-line' },
                make(
                    'div',
                    { class: 'cur-line-speaker' },
                    line.speaker || '',
                    make('span', { class: 'cur-voice', text: line.voice === 'm' ? 'male voice' : 'female voice' })
                ),
                make(
                    'div',
                    {},
                    frLine,
                    line.en ? make('span', { class: 'cur-line-en', text: line.en }) : null
                ),
                audioButtons(line.fr || '', { voice: voice })
            );
            if (entries[index]) {
                entries[index].node = row;
            }
            wrapper.append(row);
        });
        return sectionShell('DIALOGUE', wrapper, lines.length);
    }

    function renderVocabulary(vocabulary) {
        const grid = make('div', { class: 'cur-vocab-grid' });
        (vocabulary || []).forEach((word) => {
            const role = word.role || 'active';
            const card = make('div', { class: 'cur-vocab-card' + (role === 'receptive' ? ' receptive' : '') });

            const top = make(
                'div',
                { class: 'cur-vocab-top' },
                make('span', { class: 'cur-vocab-fr', text: word.fr || '' }),
                make('span', { class: 'cur-badge' + (role === 'active' ? ' active' : ''), text: role })
            );
            card.append(top);

            if (word.ipa) {
                card.append(make('div', { class: 'cur-vocab-ipa', text: '[' + word.ipa + ']' }));
            }

            const gloss = make('div', { class: 'cur-vocab-en' }, '🇬🇧 ' + (word.en || ''));
            card.append(gloss);
            if (word.tr) {
                card.append(make('div', { class: 'cur-vocab-tr', text: '🇹🇷 ' + word.tr }));
            }
            if (word.pos || word.gender) {
                card.append(make('div', { class: 'cur-vocab-ipa', text: [word.pos, word.gender].filter(Boolean).join(' · ') }));
            }

            const actions = make(
                'div',
                { class: 'cur-audio-btns' },
                ttsButton(word.fr || '', { title: 'Listen to the word' })
            );
            card.append(actions);

            if (word.example) {
                const example = make('div', { class: 'cur-vocab-example' });
                example.append(make('span', { text: word.example }));
                example.append(make('em', { text: word.example_en || '' }));
                example.append(audioButtons(word.example, { title: 'Listen to the example' }));
                card.append(example);
            }
            grid.append(card);
        });
        return sectionShell('VOCABULARY', grid, (vocabulary || []).length);
    }

    function renderHomework(homework, day) {
        const wrapper = make('div');
        wrapper.append(make('p', { class: 'cur-item-prompt', text: homework.prompt || '' }));

        const chips = make('div', { class: 'cur-chips' });
        chips.append(chip('type: ' + (homework.type || 'writing')));
        if (homework.min_words) {
            chips.append(chip(homework.min_words + '–' + (homework.max_words || '?') + ' words', 'muted'));
        }
        (homework.rubric || []).forEach((criterion) => chips.append(chip(criterion, 'muted')));
        wrapper.append(chips);

        const textarea = make('textarea', {
            class: 'cur-textarea',
            rows: '6',
            placeholder: 'Write your answer in French…'
        });
        wrapper.append(make('div', { class: 'cur-item-body' }, textarea));

        const feedback = make('div', {});
        const status = make('p', { class: 'cur-status', role: 'status' });
        const submit = button('Submit for feedback', async () => {
            const text = textarea.value.trim();
            if (!text) {
                status.textContent = 'Write your answer first.';
                return;
            }
            status.textContent = '';
            submit.disabled = true;
            submit.textContent = 'Reviewing…';
            try {
                // The server stores the text and asks the AI tutor for a rubric review.
                const result = await postJSON('/api/homework/submit', {
                    lesson_id: 'v3-d' + day,
                    homework_text: text
                });
                renderHomeworkReview(feedback, result.feedback || {});
            } catch (err) {
                status.textContent = 'Could not send your homework: ' + err.message;
            } finally {
                submit.disabled = false;
                submit.textContent = 'Submit for feedback';
            }
        }, 'btn-primary');
        const actions = make(
            'div',
            { class: 'cur-actions' },
            submit,
            button('Show model answer', () => {
                feedback.innerHTML = '';
                feedback.append(make(
                    'div',
                    { class: 'cur-feedback pending' },
                    make('strong', { text: 'Model answer' }),
                    make('div', { text: homework.model_answer || '—' })
                ));
            }, 'btn-secondary')
        );
        wrapper.append(actions, status, feedback);
        return sectionShell('HOMEWORK', wrapper);
    }

    function renderHomeworkReview(host, review) {
        if (review.pending) {
            host.replaceChildren(make('div', { class: 'cur-feedback pending' },
                make('strong', { text: 'Saved' }),
                make('div', { text: review.overall_feedback || 'Your homework was saved; the AI review is not available right now.' })));
            return;
        }
        const box = make('div', { class: 'cur-feedback ' + (review.passed ? 'correct' : 'wrong') },
            make('strong', { text: review.text_score + '/100 · ' + (review.passed ? 'Passed' : 'Keep working on it') }));
        [review.overall_feedback, review.grammar_feedback, review.vocabulary_feedback]
            .filter(Boolean)
            .forEach((text) => box.append(make('div', { text })));
        if ((review.corrections || []).length) {
            const list = make('ul', {});
            review.corrections.forEach((fix) => list.append(make('li', {
                text: fix.wrong + ' → ' + fix.right + (fix.why ? ' (' + fix.why + ')' : '')
            })));
            box.append(list);
        }
        host.replaceChildren(box);
    }

    /* ------------------------------------------------------------------ *
     * Items
     * ------------------------------------------------------------------ */

    function itemCard(item, options) {
        const opts = options || {};
        const card = make('div', { class: 'cur-item', dataset: { itemId: item.id, type: item.type, mode: opts.mode || 'practice' } });

        const head = make('div', { class: 'cur-item-head' });
        head.append(make('span', { class: 'cur-item-id', text: item.id || '' }));
        head.append(make('span', { class: 'cur-badge', text: item.type || '?' }));
        if (item.skill) {
            head.append(make('span', { class: 'cur-badge', text: item.skill }));
        }
        if (item.recall) {
            head.append(make('span', { class: 'cur-badge', text: 'recall' }));
        }
        if (opts.showPoints && item.points !== undefined && item.points !== null) {
            head.append(make('span', { class: 'cur-item-points', text: item.points + ' pts' }));
        }
        card.append(head);

        if (item.text) {
            card.append(make('div', { class: 'cur-reading-text', text: item.text }));
        }

        const audioTypes = ['listen_mcq', 'listen_write', 'dictation', 'speak_read'];
        if (audioTypes.indexOf(item.type) >= 0 && item.audio) {
            const audioRow = make('div', { class: 'cur-audio-btns' });
            const audioStatus = opts.mode === 'exam' ? make('span', { role: 'status', class: 'cur-section-note' }) : null;
            const play = (slow) => {
                if (!audioStatus) {
                    playAudioText(item.audio, slow);
                    return;
                }
                audioStatus.textContent = '';
                speak(item.audio, { slow }).catch((err) => {
                    audioStatus.textContent = 'Audio failed: ' + err.message;
                });
            };
            audioRow.append(button('🔊 Play audio', () => play(false), 'btn-secondary'));
            audioRow.append(button('🐢 Slow', () => play(true), 'btn-secondary'));
            if (audioStatus) {
                audioRow.append(audioStatus);
            }
            card.append(make('div', { class: 'cur-item-body' }, audioRow));
            if (item.type !== 'speak_read') {
                card.append(make('div', { class: 'cur-section-note', text: 'The text is not shown on purpose — listen and answer.' }));
            }
        }

        if (item.prompt) {
            card.append(make('div', { class: 'cur-item-prompt', text: item.prompt }));
        }

        const examMode = opts.mode === 'exam';
        const body = make(examMode ? 'fieldset' : 'div', {
            class: 'cur-item-body' + (examMode ? ' cur-exam-answer' : ' cur-answer-area'),
            'aria-label': examMode ? (item.prompt || 'Your answer') : null
        });
        card.append(body);

        const feedback = make('div', { class: 'cur-feedback-host' });
        const actions = make('div', { class: 'cur-actions' });

        switch (item.type) {
            case 'mcq':
            case 'listen_mcq':
                buildMcq(item, card, body);
                break;
            case 'true_false':
                buildTrueFalse(item, card, body);
                break;
            case 'reorder':
                buildReorder(item, card, body);
                break;
            case 'match':
                buildMatch(item, body);
                break;
            case 'write_free':
                buildWriteFree(item, body, actions, opts);
                break;
            case 'speak_read':
                if (examMode) {
                    buildExamSpeaking(body);
                } else {
                    buildSpeakRead(item, body);
                }
                break;
            default:
                buildTextAnswer(item, body);
                break;
        }

        card.append(actions, feedback);

        const auto = AUTO_TYPES.has(item.type) && item.type !== 'speak_read';
        if (auto && !opts.hideCheck) {
            const revealButton = button(
                'Show answer',
                () => revealAnswer(item, card, revealButton),
                'btn-secondary cur-reveal-answer'
            );
            actions.append(button('Check', () => checkItem(item, card, opts), 'btn-primary'));
            actions.append(revealButton);
        } else if (auto && opts.hideCheck) {
            // exam mode: grading happens on submit
        } else if (item.type === 'speak_read' && !examMode) {
            actions.append(button('Show text', () => {
                feedback.innerHTML = '';
                feedback.append(make(
                    'div',
                    { class: 'cur-feedback pending' },
                    make('strong', { text: 'Reference sentence' }),
                    make('div', { text: item.audio || item.answer || '' })
                ));
            }, 'btn-secondary'));
        }

        return card;
    }

    function playAudioText(text, slow) {
        speak(text, { slow: Boolean(slow) }).catch((err) => setStatus('Audio failed: ' + err.message, true));
    }

    function buildTextAnswer(item, body) {
        const input = make('input', {
            class: 'cur-input',
            type: 'text',
            placeholder: item.type === 'translate' ? 'Type the French sentence…' : 'Your answer…',
            autocomplete: 'off',
            spellcheck: 'false'
        });
        input.addEventListener('keydown', (event) => {
            if (event.key === 'Enter') {
                event.preventDefault();
                const card = input.closest('.cur-item');
                if (card && card.dataset.mode !== 'exam') {
                    checkItem(item, card, {});
                }
            }
        });
        body.append(input);
        if (/____/.test(item.prompt || '')) {
            body.append(make('div', { class: 'cur-section-note', text: 'Fill the blank (____).' }));
        }
    }

    function buildMcq(item, card, body) {
        const options = make('div', { class: 'cur-options' });
        const buttons = [];
        item.options.forEach((option) => {
            const optionButton = make('button', {
                class: 'cur-option',
                type: 'button',
                text: option
            });
            optionButton.dataset.value = option;
            optionButton.addEventListener('click', () => {
                card._selected = option;
                buttons.forEach((other) => other.classList.remove('selected'));
                optionButton.classList.add('selected');
            });
            buttons.push(optionButton);
            options.append(optionButton);
        });
        card._optionButtons = buttons;
        body.append(options);
    }

    function buildTrueFalse(item, card, body) {
        const options = make('div', { class: 'cur-options cur-tf-options' });
        const buttons = [];
        ['vrai', 'faux'].forEach((value) => {
            const optionButton = make('button', {
                class: 'cur-option',
                type: 'button',
                text: value === 'vrai' ? '✔ vrai (true)' : '✘ faux (false)'
            });
            optionButton.dataset.value = value;
            optionButton.addEventListener('click', () => {
                card._selected = value;
                buttons.forEach((other) => other.classList.remove('selected'));
                optionButton.classList.add('selected');
            });
            buttons.push(optionButton);
            options.append(optionButton);
        });
        card._optionButtons = buttons;
        body.append(options);
    }

    function buildReorder(item, card, body) {
        const tokens = (item.tokens || []).slice();
        // deterministic shuffle so re-rendering the same item looks the same
        const seed = tokens.join('').length + tokens.length;
        for (let i = tokens.length - 1; i > 0; i -= 1) {
            const j = (seed * (i + 3)) % (i + 1);
            const tmp = tokens[i];
            tokens[i] = tokens[j];
            tokens[j] = tmp;
        }

        const answerLine = make('div', { class: 'cur-answer-line' });
        const bank = make('div', { class: 'cur-token-bank' });

        function chipFor(token) {
            const node = make('button', { class: 'cur-token', type: 'button', text: token });
            node.dataset.token = token;
            node.addEventListener('click', () => {
                if (node.parentNode === bank) {
                    answerLine.append(node);
                } else {
                    bank.append(node);
                }
            });
            return node;
        }

        tokens.forEach((token) => bank.append(chipFor(token)));
        const hint = make('div', { class: 'cur-section-note', text: 'Click the words in the right order. Click a word in the answer to send it back.' });
        body.append(answerLine, hint, bank);
    }

    function buildMatch(item, body) {
        const rights = (item.pairs || []).map((pair) => pair[1]);
        const shuffled = rights.slice();
        for (let i = shuffled.length - 1; i > 0; i -= 1) {
            const j = Math.floor(Math.random() * (i + 1));
            const tmp = shuffled[i];
            shuffled[i] = shuffled[j];
            shuffled[j] = tmp;
        }

        (item.pairs || []).forEach((pair) => {
            const left = pair[0];
            const select = make('select', {});
            select.append(make('option', { value: '', text: '— choose —' }));
            shuffled.forEach((right) => select.append(make('option', { value: right, text: right })));
            const row = make(
                'div',
                { class: 'cur-match-row', dataset: { left: left } },
                make('div', { class: 'cur-match-left', text: left }),
                select
            );
            body.append(row);
        });
    }

    function buildWriteFree(item, body, actions, options) {
        const opts = options || {};
        if (opts.mode === 'exam' && opts.examSection === 'PO') {
            buildExamSpeaking(body);
            return;
        }
        const textarea = make('textarea', {
            class: 'cur-textarea',
            rows: '5',
            placeholder: 'Write in French…'
        });
        const counter = make('div', { class: 'cur-wordcount', text: '0 words' });
        textarea.addEventListener('input', () => {
            const words = textarea.value.trim().split(/\s+/).filter(Boolean);
            counter.textContent = words.length + ' words';
        });
        body.append(textarea, counter);

        if (opts.mode === 'exam') {
            return; // the model answer is revealed with the exam result
        }

        const feedbackHost = () => textarea.closest('.cur-item').querySelector('.cur-feedback-host');
        const check = button('Check with AI', async () => {
            const text = textarea.value.trim();
            if (!text) {
                feedbackHost().replaceChildren(make('div', { class: 'cur-feedback pending', text: 'Write your answer first.' }));
                return;
            }
            check.disabled = true;
            check.textContent = 'Checking…';
            try {
                // The server grades write_free with the AI tutor and stores the attempt.
                const result = await postJSON('/api/curriculum/check', { item_id: item.id, answer: text });
                renderWritingReview(feedbackHost(), result, item, text);
            } catch (err) {
                feedbackHost().replaceChildren(make('div', { class: 'cur-feedback wrong', text: 'Could not check: ' + err.message }));
            } finally {
                check.disabled = false;
                check.textContent = 'Check with AI';
            }
        }, 'btn-primary');
        actions.append(check, button('Show model answer', () => {
            feedbackHost().replaceChildren(make(
                'div',
                { class: 'cur-feedback pending' },
                make('strong', { text: 'Model answer' }),
                make('div', { text: item.model_answer || '—' }),
                (item.rubric || []).length
                    ? make('p', { class: 'cur-expected', text: 'Rubric: ' + item.rubric.join(', ') + '.' })
                    : null
            ));
        }, 'btn-secondary'));
    }

    /* After a free-talk / role-play recording: the AI tutor judges the transcript
     * against the lesson's speaking task (read-aloud has its word check instead). */
    async function requestSpeakingReview(host, day, transcript) {
        const review = make('div', { class: 'cur-feedback-host' },
            make('p', { class: 'cur-section-note', text: 'Asking the AI tutor…' }));
        host.append(review);
        try {
            const result = await postJSON('/api/curriculum/day/' + day + '/speaking-feedback', { transcript });
            renderWritingReview(review, result, {}, transcript);
        } catch (err) {
            review.replaceChildren(make('div', { class: 'cur-feedback wrong', text: 'Could not get feedback: ' + err.message }));
        }
    }

    /* The AI tutor's review of a free-writing answer (or a spoken one): score,
     * comment, corrected text and each mistake as "wrong → right (why)". */
    function renderWritingReview(host, result, item, answer) {
        if (result.pending) {
            host.replaceChildren(make('div', { class: 'cur-feedback pending' },
                make('strong', { text: 'The AI tutor is not available right now' }),
                make('div', { text: result.grading_error || 'Check the connection and the API key, then try again.' }),
                item.model_answer ? make('div', { text: 'Model answer: ' + item.model_answer }) : null));
            return;
        }
        const details = result.details || {};
        const score = details.score ?? (result.correct ? 100 : 0);
        const box = make('div', { class: 'cur-feedback ' + (result.correct ? 'correct' : 'wrong') },
            make('strong', { text: score + '/100' }));
        if (result.feedback) {
            box.append(make('div', { text: result.feedback }));
        }
        const errors = details.errors || [];
        if (errors.length) {
            const list = make('ul', {});
            errors.forEach((fix) => list.append(make('li', {
                text: fix.wrong + ' → ' + fix.right + (fix.why ? ' (' + fix.why + ')' : '')
            })));
            box.append(make('div', { text: 'Mistakes:' }), list);
        }
        if (details.corrected_text && details.corrected_text.trim() !== answer.trim()) {
            box.append(make('div', { text: 'Corrected: ' + details.corrected_text }));
        }
        const model = result.model_answer || item.model_answer;
        if (model) {
            box.append(make('div', { class: 'cur-expected', text: 'Model answer: ' + model }));
        }
        host.replaceChildren(box);
    }

    function buildSpeakRead(item, body) {
        body.append(makeRecorder({
            reference: item.audio || (item.answer ? String(item.answer) : ''),
            mode: 'reading'
        }));
    }

    function buildExamSpeaking(body) {
        const transcript = make('textarea', {
            class: 'cur-textarea',
            rows: 5,
            placeholder: 'Your French script or transcript…',
            'aria-label': 'Your French script or transcript'
        });
        body.append(
            makeRecorder({ onTranscript: (text) => { transcript.value = text; } }),
            transcript
        );
    }

    /* ------------------------------------------------------------------ *
     * Grading
     * ------------------------------------------------------------------ */

    function collectAnswer(item, card) {
        switch (item.type) {
            case 'mcq':
            case 'listen_mcq':
            case 'true_false':
                return card._selected || null;
            case 'reorder':
                return Array.prototype.map.call(
                    card.querySelectorAll('.cur-answer-line .cur-token'),
                    (node) => node.dataset.token
                );
            case 'match': {
                const answer = {};
                card.querySelectorAll('.cur-match-row').forEach((row) => {
                    const select = row.querySelector('select');
                    if (select && select.value) {
                        answer[row.dataset.left] = select.value;
                    }
                });
                return answer;
            }
            case 'write_free':
            case 'speak_read': {
                const textarea = card.querySelector('textarea');
                return textarea ? textarea.value : '';
            }
            default: {
                const input = card.querySelector('input.cur-input');
                return input ? input.value : '';
            }
        }
    }

    function isEmptyAnswer(answer) {
        if (answer === null || answer === undefined) {
            return true;
        }
        if (typeof answer === 'string') {
            return !answer.trim();
        }
        if (Array.isArray(answer)) {
            return answer.length === 0;
        }
        return Object.keys(answer).length === 0;
    }

    async function checkItem(item, card, options) {
        const opts = options || {};
        const answer = collectAnswer(item, card);
        if (isEmptyAnswer(answer)) {
            renderFeedback(card, {
                correct: false,
                feedback: 'Write or choose an answer first.',
                expected: []
            });
            return null;
        }

        const checkButton = card.querySelector('.cur-actions .btn-primary');
        if (checkButton) {
            checkButton.disabled = true;
        }
        try {
            const result = await postJSON('/api/curriculum/check', {
                item_id: item.id,
                answer: answer,
                record: !opts.dryRun
            });
            state.answers.set(item.id, answer);
            state.results.set(item.id, result);
            renderFeedback(card, result);
            if (!opts.dryRun) {
                if (result.attempt_id != null) {
                    markMissing(card, false);
                } else if (result.attempt_id === null) {
                    card.querySelector('.cur-feedback-host').append(make('div', {
                        class: 'cur-feedback wrong', role: 'alert',
                        text: 'Answer not saved. Press Check again.'
                    }));
                }
                refreshProgress();
            }
            markOptions(card, item, result, answer);
            if (typeof opts.onGraded === 'function') {
                opts.onGraded(result, card);
            }
            return result;
        } catch (err) {
            renderFeedback(card, { correct: false, feedback: 'Could not check: ' + err.message, expected: [] });
            return null;
        } finally {
            if (checkButton) {
                checkButton.disabled = false;
            }
        }
    }

    function markOptions(card, item, result, answer) {
        if (!card._optionButtons) {
            return;
        }
        const expected = (result.expected || []).map((value) => String(value).toLowerCase());
        card._optionButtons.forEach((optionButton) => {
            optionButton.classList.remove('correct', 'wrong');
            const value = String(optionButton.dataset.value || '').toLowerCase();
            if (result.correct && value === String(answer).toLowerCase()) {
                optionButton.classList.add('correct');
            } else if (!result.correct && expected.indexOf(value) >= 0) {
                optionButton.classList.add('correct');
            } else if (!result.correct && value === String(answer || '').toLowerCase()) {
                optionButton.classList.add('wrong');
            }
        });
    }

    function renderFeedback(card, result) {
        const host = card.querySelector('.cur-feedback-host');
        if (!host) {
            return;
        }
        host.innerHTML = '';
        // A fresh grade replaces whatever the reveal toggle was showing.
        setRevealState(card, false);

        if (result.pending) {
            host.append(make(
                'div',
                { class: 'cur-feedback pending' },
                make('strong', { text: 'Evaluation pending' }),
                make('div', { text: result.feedback || '' }),
                result.model_answer ? make('div', { class: 'cur-expected', text: 'Model answer: ' + result.model_answer }) : null,
                (result.rubric || []).length ? make('div', { class: 'cur-expected', text: 'Rubric: ' + result.rubric.join(', ') }) : null
            ));
            return;
        }

        let tone = 'wrong';
        let title = 'Not correct';
        if (result.correct) {
            tone = 'correct';
            title = 'Correct';
        } else if (result.almost_correct) {
            tone = 'almost';
            title = 'Almost correct';
        }

        const box = make(
            'div',
            { class: 'cur-feedback ' + tone },
            make('strong', { text: title }),
            result.feedback ? make('div', { text: result.feedback }) : null
        );

        if (!result.correct && (result.expected || []).length) {
            const expected = make('div', { class: 'cur-expected' }, make('span', { text: 'Accepted answer(s):' }));
            const list = make('ul');
            result.expected.forEach((value) => {
                const row = make('li', { text: value });
                if (value.length <= 80) {
                    row.append(' ', ttsButton(value, { title: 'Listen to the answer' }));
                }
                list.append(row);
            });
            expected.append(list);
            box.append(expected);
        }

        if (result.explanation) {
            box.append(make('p', { class: 'cur-expected', text: result.explanation }));
        }
        host.append(box);
    }

    function setRevealState(card, revealed) {
        const host = card.querySelector('.cur-feedback-host');
        if (host) {
            host.dataset.revealed = revealed ? '1' : '0';
        }
        const trigger = card.querySelector('.cur-reveal-answer');
        if (trigger) {
            trigger.textContent = revealed ? 'Hide answer' : 'Show answer';
        }
    }

    function revealAnswer(item, card, trigger) {
        const host = card.querySelector('.cur-feedback-host');
        const isOpen = host.dataset.revealed === '1';

        if (isOpen) {
            // Hide: clear the answer and leave the card as it was before revealing.
            host.innerHTML = '';
            setRevealState(card, false);
            return;
        }

        const expected = Array.isArray(item.answer) ? item.answer : (item.answer ? [item.answer] : []);
        host.innerHTML = '';
        host.append(make(
            'div',
            { class: 'cur-feedback pending' },
            make('strong', { text: 'Answer' }),
            expected.length ? make('div', { text: expected.join(' / ') }) : make('div', { text: '—' }),
            item.explanation ? make('p', { class: 'cur-expected', text: item.explanation }) : null
        ));
        setRevealState(card, true);
    }

    /* ------------------------------------------------------------------ *
     * Recording (reading check / free speech)
     * ------------------------------------------------------------------ */

    function makeRecorder(options) {
        const opts = options || {};
        const wrapper = make('div', { class: 'cur-recorder' });
        const status = make('span', { class: 'cur-rec-status', role: 'status', text: 'No recording yet.' });
        const result = make('div', {});
        const day = opts.onTranscript ? null : state.day;
        let recorder = null;
        let chunks = [];
        let stream = null;
        let recordingId = 0;

        const RECORD_LABEL = '🎤 Hold to record';
        const RECORDING_LABEL = '🔴 Recording… release to stop';
        const MIN_RECORDING_MS = 400;          // a shorter press is a slip, not an answer
        const recordButton = button(RECORD_LABEL, null, 'btn-primary');
        recordButton.style.touchAction = 'none';   // holding a finger must not scroll the page
        recordButton.title = 'Hold the button (or hold Space while it is selected) and speak';
        let held = false;                      // the learner is still pressing the button or the key
        let startedAt = 0;

        // Not `disabled`: a disabled button loses the keyboard focus that Space needs.
        function setBusy(on) {
            recordButton.setAttribute('aria-disabled', on ? 'true' : 'false');
            recordButton.classList.toggle('is-busy', on);
        }

        function releaseStream() {
            if (stream) {
                stream.getTracks().forEach((track) => track.stop());
                stream = null;
            }
        }

        wrapper.cancelRecording = () => {
            if (!wrapper.dataset.busy) {
                return;
            }
            recordingId += 1;
            held = false;
            if (recorder && recorder.state === 'recording') {
                recorder.stop();
            }
            releaseStream();
            delete wrapper.dataset.busy;
            setBusy(false);
            recordButton.textContent = RECORD_LABEL;
            status.classList.remove('recording');
            status.textContent = 'Recording canceled.';
        };

        /* Push-to-talk: pressing starts, releasing stops. */
        function press() {
            if (held || wrapper.dataset.busy) {
                return;
            }
            held = true;
            begin();
        }

        function finish() {
            held = false;
            if (recorder && recorder.state === 'recording') {
                recorder.stop();
            }
        }

        function onPressEnd() {
            document.removeEventListener('pointerup', onPressEnd);
            document.removeEventListener('pointercancel', onPressEnd);
            finish();
        }

        recordButton.addEventListener('pointerdown', (event) => {
            if (event.button > 0) {
                return;                        // the primary button, a finger or a pen only
            }
            event.preventDefault();
            recordButton.focus();              // so Space can repeat it without another click
            press();
            document.addEventListener('pointerup', onPressEnd);
            document.addEventListener('pointercancel', onPressEnd);
        });
        recordButton.addEventListener('keydown', (event) => {
            if (event.code !== 'Space') {
                return;
            }
            event.preventDefault();            // no page scroll, and no click when the key is released
            if (!event.repeat) {
                press();
            }
        });
        recordButton.addEventListener('keyup', (event) => {
            if (event.code === 'Space') {
                event.preventDefault();
                finish();
            }
        });
        recordButton.addEventListener('blur', () => {
            if (held) {
                finish();                      // focus moved away while holding
            }
        });
        // Enter or a screen reader "clicks" the button (detail 0): toggle instead of hold.
        // A real mouse or touch click (detail > 0) already went through pointerdown.
        recordButton.addEventListener('click', (event) => {
            if (event.detail !== 0) {
                return;
            }
            if (recorder && recorder.state === 'recording') {
                finish();
            } else {
                press();
            }
        });

        async function begin() {
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.MediaRecorder) {
                held = false;
                status.textContent = 'This browser cannot record audio.';
                return;
            }
            const id = ++recordingId;
            wrapper.dataset.busy = 'true';
            status.textContent = 'Opening the microphone… keep holding.';
            try {
                const microphone = await TutorMic.open();
                if (id !== recordingId) {
                    microphone.getTracks().forEach((track) => track.stop());
                    return;
                }
                if (!held) {                   // let go before the microphone was ready
                    microphone.getTracks().forEach((track) => track.stop());
                    delete wrapper.dataset.busy;
                    status.textContent = 'Hold the button the whole time you speak, then release.';
                    return;
                }
                stream = microphone;
                const preferred = 'audio/webm;codecs=opus';
                recorder = MediaRecorder.isTypeSupported(preferred)
                    ? new MediaRecorder(stream, { mimeType: preferred })
                    : new MediaRecorder(stream);
            } catch (err) {
                if (id === recordingId) {
                    held = false;
                    releaseStream();
                    delete wrapper.dataset.busy;
                    status.textContent = 'Microphone unavailable: ' + err.message;
                }
                return;
            }

            chunks = [];

            recorder.ondataavailable = (event) => {
                if (id === recordingId && event.data && event.data.size) {
                    chunks.push(event.data);
                }
            };
            recorder.onstop = async () => {
                if (id !== recordingId) {
                    return;
                }
                held = false;
                releaseStream();
                recordButton.textContent = RECORD_LABEL;
                status.classList.remove('recording');
                if (performance.now() - startedAt < MIN_RECORDING_MS) {
                    delete wrapper.dataset.busy;
                    status.textContent = 'Too short: hold the button the whole time you speak, then release.';
                    return;
                }
                setBusy(true);
                const working = opts.onTranscript ? 'Transcribing…' : 'Scoring…';
                status.textContent = working;
                const blob = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' });
                try {
                    await analyse(blob, id);
                } catch (err) {
                    if (id === recordingId) {
                        status.textContent = (opts.onTranscript ? 'Could not transcribe: ' : 'Could not score: ') + err.message;
                    }
                } finally {
                    if (id === recordingId) {
                        delete wrapper.dataset.busy;
                        setBusy(false);
                        if (status.textContent === working) {
                            status.textContent = 'Done.';
                        }
                    }
                }
            };

            try {
                recorder.start();
                TutorMic.monitor(stream, recordButton);
            } catch (err) {
                wrapper.cancelRecording();
                status.textContent = 'Could not start recording: ' + err.message;
                return;
            }
            startedAt = performance.now();
            recordButton.textContent = RECORDING_LABEL;
            result.replaceChildren();          // the previous result must not look like this recording's
            status.textContent = 'Recording… speak now.';
            status.classList.add('recording');
            if (!held) {                       // released while the recorder was starting
                finish();
            }
        }

        async function analyse(blob, id) {
            const form = new FormData();
            const extension = blob.type.includes('ogg') ? 'ogg' : (blob.type.includes('mp4') ? 'mp4' : 'webm');
            form.append('file', blob, 'recording.' + extension);
            if (day) {
                form.append('day', String(day));   // the server records the evidence
            }

            if (opts.mode === 'reading' && opts.reference) {
                form.append('reference', opts.reference);
                const response = await fetch(API + '/api/speaking/reading-check', { method: 'POST', body: form });
                if (!response.ok) {
                    throw await responseError(response);
                }
                const check = await response.json();
                if (check.silent) {
                    renderSilentMic();
                    return;
                }
                if (!String(check.transcript || '').trim()) {
                    renderNothingRecognised();
                    return;
                }
                renderReadingCheck(check);
                refreshProgress();
            } else {
                const response = await fetch(API + '/api/audio/transcribe', { method: 'POST', body: form });
                if (!response.ok) {
                    throw await responseError(response);
                }
                const payload = await response.json();
                if (id !== recordingId) {
                    return;
                }
                if (opts.onTranscript) {
                    const transcript = (payload.text || '').trim();
                    if (transcript) {
                        opts.onTranscript(transcript);
                    }
                    status.textContent = transcript
                        ? 'Transcript ready. Review it before submitting.'
                        : (payload.silent
                            ? 'No sound reached the microphone: check it is not muted or used by another window, then record again.'
                            : 'No speech detected. Record again or enter your answer.');
                } else if (payload.silent) {
                    renderSilentMic();
                } else if (!String(payload.text || '').trim()) {
                    renderNothingRecognised();
                } else {
                    renderTranscript(payload);
                    refreshProgress();
                }
            }
        }

        function renderSilentMic() {
            result.replaceChildren(make('div', { class: 'cur-feedback wrong', role: 'alert', text: SILENT_MIC_MESSAGE }));
            status.textContent = 'No sound recorded.';
        }

        // Sound was recorded but the recogniser found no words: not the same as a muted microphone.
        function renderNothingRecognised() {
            result.replaceChildren(make('div', { class: 'cur-feedback pending', role: 'alert', text: NOTHING_RECOGNISED_MESSAGE }));
            status.textContent = 'No words recognised.';
        }

        function renderReadingCheck(payload) {
            result.innerHTML = '';
            const percent = Math.round((payload.accuracy || 0) * 100);
            const box = make(
                'div',
                { class: 'cur-transcript' },
                make('div', {}, make('strong', { text: 'Accuracy: ' + percent + '%' }))
            );
            const tokens = make('div', { class: 'cur-tokens' });
            (payload.tokens || []).forEach((token) => {
                const word = make('span', { class: 'cur-word ' + token.status, text: token.reference });
                if (token.heard && token.status !== 'correct') {
                    word.append(make('span', { class: 'cur-word-heard', text: 'heard: ' + token.heard }));
                }
                tokens.append(word, ' ');
            });
            box.append(tokens);

            if ((payload.extras || []).length) {
                box.append(make('p', { class: 'cur-section-note', text: 'Extra words: ' + payload.extras.join(', ') }));
            }
            const counts = payload.counts || {};
            box.append(make(
                'p',
                { class: 'cur-section-note' },
                'correct ' + (counts.correct || 0) + ' · uncertain ' + (counts.uncertain || 0) +
                ' · different ' + (counts.different || 0) + ' · missing ' + (counts.missing || 0)
            ));
            box.append(make('p', { class: 'cur-section-note', text: 'Heard: ' + (payload.transcript || '—') }));
            result.append(box);
        }

        function renderTranscript(payload) {
            result.innerHTML = '';
            const box = make(
                'div',
                { class: 'cur-transcript' },
                make('div', {}, make('strong', { text: 'Transcript' })),
                make('p', { text: payload.text || '—' })
            );
            const low = (payload.words || []).filter((word) => word.probability !== null &&
                word.probability !== undefined && word.probability < 0.8);
            if (low.length) {
                box.append(make(
                    'p',
                    { class: 'cur-section-note' },
                    'Uncertain words: ' + low.map((word) => word.word).join(', ')
                ));
            }
            result.append(box);
            const said = String(payload.text || '').trim();
            if (day && said) {
                requestSpeakingReview(result, day, said);
            }
        }

        wrapper.append(make('div', { class: 'cur-recorder-row' }, recordButton, status));
        if (opts.reference) {
            wrapper.append(make(
                'div',
                { class: 'cur-section-note' },
                'Read aloud: ',
                make('span', { text: opts.reference }),
                ' ',
                ttsButton(opts.reference, { title: 'Listen to the sentence' })
            ));
        }
        wrapper.append(result);
        return wrapper;
    }

    /* ------------------------------------------------------------------ *
     * Speaking section
     * ------------------------------------------------------------------ */

    function renderSpeaking(speaking) {
        const wrapper = make('div');
        if (speaking.scenario) {
            wrapper.append(make('p', { class: 'cur-item-prompt', text: speaking.scenario }));
        }

        const chips = make('div', { class: 'cur-chips' });
        if (speaking.tier) {
            chips.append(chip('tier ' + speaking.tier));
        }
        if (speaking.mode) {
            chips.append(chip(speaking.mode.replace(/_/g, ' '), 'muted'));
        }
        wrapper.append(chips);

        if (speaking.ai_role) {
            wrapper.append(make('p', { class: 'cur-section-note', text: 'AI role: ' + speaking.ai_role }));
        }
        if ((speaking.goals || []).length) {
            const goals = make('ul', { class: 'cur-prose' });
            speaking.goals.forEach((goal) => goals.append(make('li', { text: goal })));
            wrapper.append(make('div', { class: 'cur-section-note', text: 'Goals:' }), goals);
        }
        if (speaking.starter) {
            const starter = make('div', { class: 'cur-line' });
            starter.append(make('div', { class: 'cur-line-speaker', text: 'AI' }));
            starter.append(make('div', { class: 'cur-line-fr', text: speaking.starter }));
            starter.append(audioButtons(speaking.starter, {}));
            wrapper.append(starter);
        }

        if ((speaking.reference || []).length) {
            speaking.reference.forEach((sentence) => {
                const box = make(
                    'div',
                    { class: 'cur-recorder' },
                    make(
                        'div',
                        { class: 'cur-recorder-row' },
                        make('span', { class: 'cur-line-fr', text: sentence }),
                        ttsButton(sentence, { title: 'Listen' })
                    ),
                    makeRecorder({ reference: sentence, mode: 'reading' })
                );
                wrapper.append(box);
            });
        } else {
            wrapper.append(makeRecorder({ mode: 'free' }));
        }

        const skipNote = make('span', { class: 'cur-section-note' });
        const skipButton = button('No microphone? Skip speaking', async () => {
            skipButton.disabled = true;
            try {
                await postJSON('/api/curriculum/day/' + state.day + '/speaking-skip', {});
                skipNote.textContent = 'Speaking skipped. You can still record it any time.';
                refreshProgress();
            } catch (err) {
                skipNote.textContent = 'Could not skip: ' + err.message;
                skipButton.disabled = false;
            }
        }, 'btn-secondary');
        wrapper.append(make('div', { class: 'cur-recorder-row' }, skipButton, skipNote));

        return sectionShell('SPEAKING', wrapper);
    }

    /* ------------------------------------------------------------------ *
     * Items list sections (practice / quiz)
     * ------------------------------------------------------------------ */

    function renderItemList(name, items) {
        const wrapper = make('div');
        const score = make('div', { class: 'cur-section-note' });

        function updateScore() {
            const cards = wrapper.querySelectorAll('.cur-item');
            let checked = 0;
            let correct = 0;
            cards.forEach((card) => {
                const result = state.results.get(card.dataset.itemId);
                if (result && !result.pending) {
                    checked += 1;
                    if (result.correct) {
                        correct += 1;
                    }
                }
            });
            score.textContent = cards.length
                ? 'Checked ' + checked + '/' + cards.length + ' · correct ' + correct
                : '';
        }

        items.forEach((item) => {
            wrapper.append(itemCard(item, { onGraded: updateScore }));
        });

        wrapper.prepend(score);
        return sectionShell(name, wrapper, items.length);
    }

    /* ------------------------------------------------------------------ *
     * Exam
     * ------------------------------------------------------------------ */

    function renderExam(exam, submit, options) {
        const opts = options || {};
        const wrapper = make('div');
        const items = new Map();
        const pass = exam.pass || {};
        const banner = make(
            'div',
            { class: 'cur-exam-banner' },
            make('h2', {
                text: opts.level ? opts.level + ' level exam' : '📝 ' + (exam.format || 'Exam'),
                tabindex: opts.level ? -1 : null
            }),
            opts.level ? make('p', { text: exam.format + ' · Attempt ' + exam.attempt }) : null,
            make('p', {
                text: 'To pass, earn at least ' + (pass.overall ?? 50) + '/' + (exam.total_points || 100) +
                    ' points overall and ' + (pass.per_section_min ?? 5) + ' points in each section.'
            })
        );
        wrapper.append(banner);

        (exam.sections || []).forEach((section) => {
            const sectionNode = make('section', { class: 'cur-section', dataset: { examSection: section.code } });
            sectionNode.append(make(
                'h3',
                {},
                section.code + ' — ' + (EXAM_SECTION_LABELS[section.code] || section.code),
                make('span', { class: 'cur-section-count', text: (section.points || 0) + ' pts' })
            ));
            if (section.code === 'PO') {
                sectionNode.append(make('p', {
                    class: 'cur-section-note',
                    text: 'Record your answer and review the transcript, or type your French script.'
                }));
            }
            (section.items || []).forEach((item) => {
                const card = itemCard(item, { mode: 'exam', examSection: section.code, showPoints: true, hideCheck: true });
                items.set(item.id, { item, card });
                sectionNode.append(card);
            });
            wrapper.append(sectionNode);
        });

        const submitRow = make('div', { class: 'cur-actions' });
        const submitButton = button('Submit exam', submitAnswers, 'btn-primary');
        const resetButton = button('Reset answers', () => {
            resetExam(wrapper);
            resultHost.replaceChildren();
            resultHost.removeAttribute('class');
            status.textContent = '';
        }, 'btn-secondary');
        const status = make('p', { class: 'cur-status', role: 'status' });
        const resultHost = make('div');
        const answerFields = wrapper.querySelectorAll('.cur-exam-answer');
        let lastResult = null;
        let paperExpired = false;
        submitRow.append(submitButton, resetButton);
        wrapper.append(resultHost, submitRow, status);

        async function submitAnswers() {
            if (wrapper.querySelector('.cur-recorder[data-busy]')) {
                status.textContent = 'Finish recording and wait for the transcript before submitting.';
                return;
            }
            const answers = {};
            items.forEach(({ item, card }) => {
                const answer = collectAnswer(item, card);
                if (!isEmptyAnswer(answer)) {
                    answers[item.id] = answer;
                }
            });
            status.textContent = '';
            status.classList.remove('error');
            submitButton.disabled = true;
            submitButton.textContent = 'Grading…';
            resetButton.disabled = true;
            answerFields.forEach((field) => { field.disabled = true; });
            if (opts.onBusy) {
                opts.onBusy(true);
            }
            try {
                lastResult = await submit(answers);
                renderExamResult(lastResult, resultHost, items, opts.level);
                if (opts.level) {
                    if (lastResult.completed) {
                        submitRow.replaceChildren();
                        if (!lastResult.passed) {
                            submitRow.append(button('Retake level exam', opts.onRetake, 'btn-primary'));
                        }
                        opts.onComplete(lastResult);
                    } else {
                        resetButton.remove();
                    }
                    resultHost.focus();
                } else {
                    refreshProgress();
                }
            } catch (err) {
                status.textContent = 'Could not submit the exam. ' + err.message;
                status.classList.add('error');
                if (opts.level && (err.code === 'stale_attempt' || err.code === 'wrong_paper')) {
                    paperExpired = true;
                    submitRow.replaceChildren(button('Open latest exam', opts.onRetake, 'btn-primary'));
                }
            } finally {
                const submitted = Boolean(opts.level && lastResult);
                answerFields.forEach((field) => { field.disabled = submitted || paperExpired; });
                submitButton.disabled = false;
                submitButton.textContent = submitted ? 'Retry grading' : 'Submit exam';
                resetButton.disabled = false;
                if (opts.onBusy) {
                    opts.onBusy(false);
                }
            }
        }

        if (opts.level) {
            return {
                element: wrapper,
                stopMedia() {
                    stopPlayback();
                    wrapper.querySelectorAll('.cur-recorder').forEach((recorder) => recorder.cancelRecording());
                }
            };
        }
        return sectionShell('EXAM', wrapper);
    }

    function resetExam(wrapper) {
        wrapper.querySelectorAll('.cur-recorder').forEach((recorder) => recorder.cancelRecording());
        wrapper.querySelectorAll('.cur-item').forEach((card) => {
            card._selected = null;
            if (card._optionButtons) {
                card._optionButtons.forEach((optionButton) => optionButton.classList.remove('selected', 'correct', 'wrong'));
            }
            card.querySelectorAll('input.cur-input, textarea').forEach((input) => {
                input.value = '';
                input.dispatchEvent(new Event('input'));
            });
            card.querySelectorAll('.cur-match-row select').forEach((select) => {
                select.value = '';
            });
            card.querySelectorAll('.cur-answer-line .cur-token').forEach((token) => {
                card.querySelector('.cur-token-bank').append(token);
            });
            const host = card.querySelector('.cur-feedback-host');
            if (host) {
                host.innerHTML = '';
            }
        });
    }

    function renderExamResult(result, host, items, level) {
        // per-item feedback
        result.sections.forEach((section) => {
            section.items.forEach((itemResult) => {
                const entry = items.get(itemResult.item_id);
                if (!entry || (level && !result.completed)) {
                    return;
                }
                const { item, card } = entry;
                if (itemResult.status === 'pending') {
                    renderFeedback(card, {
                        pending: true,
                        feedback: 'This task still needs grading by the AI tutor.',
                        model_answer: itemResult.model_answer,
                        rubric: itemResult.rubric
                    });
                } else if (item.type === 'write_free' || item.type === 'speak_read') {
                    card.querySelector('.cur-feedback-host').replaceChildren(make(
                        'div',
                        { class: 'cur-feedback ' + (itemResult.awarded > 0 ? 'correct' : 'wrong') },
                        make('strong', { text: itemResult.awarded + '/' + itemResult.points + ' points' }),
                        make('div', { text: itemResult.feedback || '' })
                    ));
                } else {
                    renderFeedback(card, {
                        correct: itemResult.status === 'correct',
                        almost_correct: Boolean(itemResult.almost_correct),
                        feedback: itemResult.feedback || '',
                        expected: itemResult.expected || [],
                        explanation: itemResult.explanation || ''
                    });
                }
            });
        });

        host.innerHTML = '';
        host.className = 'cur-exam-summary';
        host.tabIndex = -1;

        const table = make('table', { class: 'cur-score-table' });
        table.append(make(
            'thead',
            {},
            make('tr', {},
                make('th', { text: 'Section' }),
                make('th', { text: 'Points' }),
                make('th', { text: 'Earned' }),
                make('th', { text: 'Pending' })
            )
        ));
        const body = make('tbody');
        result.sections.forEach((section) => {
            body.append(make(
                'tr',
                {},
                make('td', { text: section.code }),
                make('td', { text: String(section.points) }),
                make('td', { text: String(section.earned) + (section.below_minimum ? ' ⚠' : '') }),
                make('td', { text: String(section.pending) })
            ));
        });
        table.append(body);

        host.append(make('h3', { text: 'Result' }));
        host.append(make('p', {
            text: 'Earned ' + result.earned_points + '/' + result.total_points + ' points.'
        }));
        host.append(table);

        let verdict;
        let verdictClass;
        if (!result.completed) {
            verdictClass = 'pending';
            verdict = level
                ? 'The AI tutor has not finished grading. Check the connection and API key, then retry with the same answers. This attempt has not been counted.'
                : 'Grading is still pending for part of the exam.';
        } else if (result.passed) {
            verdictClass = 'pass';
            verdict = 'Passed ✔ (' + result.earned_points + '/' + result.total_points + ')';
            if (level && result.next_level) {
                verdict += ' ' + result.next_level + ' is now open.';
            }
        } else {
            verdictClass = 'fail';
            verdict = level ? 'Not passed. You can retake the level exam.' : 'Not passed. You can review the lesson and try again.';
        }
        host.append(make('div', { class: 'cur-verdict ' + verdictClass, text: verdict }));
    }

    /* ------------------------------------------------------------------ *
     * Section dispatcher
     * ------------------------------------------------------------------ */

    function renderSection(section, payload) {
        const name = section.name;
        const data = section.data;

        try {
            switch (name) {
                case 'DIALOGUE':
                    return renderDialogue(data);
                case 'GRAMMAR':
                    return sectionShell('GRAMMAR', proseSection(data));
                case 'TR NOTE':
                    return sectionShell('TR NOTE', proseSection(data));
                case 'REVIEW':
                    return sectionShell('REVIEW', proseSection(data));
                case 'CULTURE':
                    return sectionShell('CULTURE', proseSection(data));
                case 'VOCABULARY':
                    return renderVocabulary(data);
                case 'PRACTICE':
                    return renderItemList('PRACTICE', data || []);
                case 'QUIZ':
                    return renderItemList('QUIZ', data || []);
                case 'SPEAKING':
                    return renderSpeaking(data || {});
                case 'HOMEWORK':
                    return renderHomework(data || {}, payload.day);
                case 'EXAM':
                    return renderExam(data || {}, (answers) => postJSON('/api/curriculum/exam/submit', {
                        day: payload.day,
                        answers
                    }));
                default:
                    return sectionShell(name, proseSection(typeof data === 'string' ? data : JSON.stringify(data, null, 2)));
            }
        } catch (err) {
            console.error('Could not render section', name, err);
            return sectionShell(name, make('div', { class: 'cur-feedback wrong', text: 'Could not render this section: ' + err.message }));
        }
    }

    /* ------------------------------------------------------------------ *
     * Lesson rendering
     * ------------------------------------------------------------------ */

    function jumpToTask(section, itemId) {
        const targetSection = document.querySelector('#cur-lesson [data-section="' + section + '"]');
        if (!targetSection) {
            return;
        }
        const item = itemId && Array.from(targetSection.querySelectorAll('[data-item-id]'))
            .find((card) => card.dataset.itemId === itemId);
        const target = item || targetSection;
        target.tabIndex = -1;
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: 'start' });
    }

    function markMissing(card, missing) {
        const area = card.querySelector('.cur-answer-area');
        if (!area) return;
        area.classList.toggle('cur-missing', missing);
        const note = area.querySelector('.cur-missing-note');
        if (missing && !note) {
            area.append(make('span', {
                class: 'cur-missing-note', text: 'Not saved yet · Answer and press Check'
            }));
        } else if (!missing && note) {
            note.remove();
        }
    }

    function highlightMissing(root, progress) {
        if (!root || !progress) return;
        const missing = new Set(progress.missing_item_ids ??
            [progress.next_practice_item, progress.next_quiz_item]);
        root.querySelectorAll('.cur-item[data-item-id]').forEach(card => {
            markMissing(card, missing.has(card.dataset.itemId));
        });
    }

    function renderDayProgress(host, progress) {
        if (!progress) {
            return;
        }

        const rows = make('ul', { class: 'cur-day-progress-list' });
        function addRow(label, complete, action, section, itemId) {
            rows.append(make('li', {},
                make('span', { class: 'cur-day-progress-icon' + (complete ? ' done' : ''), 'aria-hidden': 'true', text: complete ? '✓' : '○' }),
                make('span', { text: label }),
                complete ? make('span', { class: 'cur-day-progress-sr-only', text: 'Requirement met' }) :
                    button(itemId ? action + ' · ' + itemId : action,
                        () => jumpToTask(section, itemId), 'btn-secondary')
            ));
        }

        if ('exam_submitted' in progress) {
            addRow(progress.exam_submitted ? 'Exam submitted' : 'Submit the exam',
                progress.exam_submitted, 'Go to exam', 'EXAM');
        } else {
            if (progress.practice_total) {
                addRow('Practice · ' + progress.practice_attempted + '/' + progress.practice_total + ' attempted',
                    progress.practice_attempted === progress.practice_total,
                    'Go to practice', 'PRACTICE', progress.next_practice_item);
            }
            if (progress.quiz_total) {
                addRow('Quiz · ' + progress.quiz_attempted + '/' + progress.quiz_total + ' attempted',
                    progress.quiz_attempted === progress.quiz_total,
                    'Go to quiz', 'QUIZ', progress.next_quiz_item);
                const threshold = Math.round(progress.quiz_pass_ratio * 100);
                const score = Math.round(progress.quiz_score * 1000) / 10;
                addRow('Quiz · ' + progress.quiz_correct + '/' + progress.quiz_total + ' correct (' + score + '% · ' + threshold + '% required)',
                    progress.quiz_ok, 'Go to quiz question', 'QUIZ', progress.next_quiz_retry);
            }
            if (progress.speaking !== 'not_required') {
                const label = {
                    done: 'Speaking · recording complete',
                    skipped: 'Speaking · skipped (no microphone)',
                    missing: 'Speaking · submit a recording or skip'
                }[progress.speaking];
                addRow(label, progress.speaking !== 'missing', 'Go to speaking', 'SPEAKING');
            }
        }

        host.replaceChildren(make('h3', { text: progress.completed ? 'Day complete' : 'Day completion' }));
        if (rows.childElementCount) {
            host.append(rows);
        }
    }

    function stopLessonMedia() {
        stopPlayback();
        document.querySelectorAll('#cur-lesson .cur-recorder[data-busy]').forEach((recorder) => {
            recorder.cancelRecording();
        });
    }

    function renderLesson(payload) {
        const root = document.getElementById('cur-lesson');
        if (!root) {
            return;
        }
        stopLessonMedia();
        root.innerHTML = '';
        state.items.clear();

        const header = make(
            'div',
            { class: 'cur-lesson-header' },
            make('h2', { text: 'Day ' + payload.day + ' — ' + payload.title }),
            make(
                'div',
                { class: 'cur-chips' },
                chip('Week ' + payload.week + ' · ' + payload.week_title),
                chip(payload.syllabus_level || '', 'muted'),
                chip('Block ' + payload.block, 'muted'),
                chip(payload.type, 'muted'),
                payload.target_proficiency ? chip('target ' + payload.target_proficiency, 'muted') : null
            )
        );
        if (payload.meta && payload.meta.can_do) {
            header.append(make('div', { class: 'cur-can-do', text: '🎯 ' + payload.meta.can_do }));
        }
        if (payload.meta && (payload.meta.tags || []).length) {
            const tags = make('div', { class: 'cur-chips' });
            payload.meta.tags.forEach((tag) => tags.append(chip(tag, 'muted')));
            header.append(tags);
        }
        root.append(header);

        if (payload.progress) {
            const progress = make('section', { class: 'cur-section cur-day-progress', id: 'cur-day-progress', 'aria-live': 'polite' });
            renderDayProgress(progress, payload.progress);
            root.append(progress);
        }

        const sections = payload.sections || [];
        sections.forEach((section) => {
            // index the items first so grading can look them up
            const data = section.data;
            if (section.name === 'PRACTICE' || section.name === 'QUIZ') {
                (data || []).forEach((item) => state.items.set(item.id, item));
            } else if (section.name === 'EXAM') {
                (data.sections || []).forEach((examSection) => {
                    (examSection.items || []).forEach((item) => state.items.set(item.id, item));
                });
            }
        });

        sections.forEach((section) => {
            const node = renderSection(section, payload);
            if (node) {
                root.append(node);
            }
        });

        highlightMissing(root, payload.progress);
        if (!sections.length) {
            root.append(make('div', { class: 'cur-empty', text: 'This day has no sections yet.' }));
        }
    }

    /* ------------------------------------------------------------------ *
     * Navigation (weeks / days)
     * ------------------------------------------------------------------ */

    function populateWeekSelect() {
        const select = document.getElementById('cur-week-select');
        if (!select) {
            return;
        }
        select.innerHTML = '';
        state.weeks.forEach((week) => {
            const label = (week.completed ? '✓ ' : '') + 'Week ' + week.week + ' — ' + (week.title || '') +
                ' (' + (week.syllabus_level || '?') + ')' +
                (week.status === 'ready' ? ' ✔' : '');
            select.append(make('option', {
                value: String(week.week), text: label,
                class: week.completed ? 'cur-week-complete' : ''
            }));
        });
        if (!state.weeks.length) {
            select.append(make('option', { value: '', text: 'No week files found' }));
        }
    }

    function updateWeekCompletion(detail) {
        const week = state.weeks.find(item => item.week === detail.week);
        if (!week) return;
        const days = detail.days_detail || [];
        week.completed = days.length > 0 && days.every(day => day.completed);
        populateWeekSelect();
        const selected = document.getElementById('cur-week-select');
        if (selected) selected.value = String(detail.week);
        const next = state.weeks.find(item => item.week > detail.week);
        const button = document.getElementById('cur-next-week');
        if (button) {
            button.hidden = !week.completed || !next;
            if (next && week.completed) {
                button.textContent = 'Week ' + detail.week + ' complete ✓ Continue to Week ' + next.week + ' →';
                button.onclick = () => selectWeek(next.week);
            }
        }
    }

    function renderDayButtons(detail) {
        const host = document.getElementById('cur-day-buttons');
        if (!host) {
            return;
        }
        host.innerHTML = '';
        const icons = { lesson: '📖', review: '🔁', exam: '📝' };
        (detail.days_detail || []).forEach((day) => {
            const node = make(
                'button',
                {
                    class: 'cur-day-btn' + (day.completed ? ' done' : ''),
                    type: 'button',
                    dataset: { day: String(day.day) },
                    title: (day.title || '') + (day.completed ? ' — completed' : '')
                },
                make('span', { class: 'cur-day-no', text: (day.completed ? '✔ ' : '') + 'Day ' + day.day }),
                make('span', { class: 'cur-day-kind', text: (icons[day.type] || '•') + ' ' + day.type + ' · ' + (day.title || '') })
            );
            node.addEventListener('click', () => openDay(day.day));
            host.append(node);
        });
    }

    function renderWeekMeta(detail) {
        const host = document.getElementById('cur-week-meta');
        if (!host) {
            return;
        }
        host.innerHTML = '';
        host.append(make(
            'div',
            {},
            make('strong', { text: 'Week ' + detail.week + ' · Block ' + detail.block }),
            ' — ' + (detail.title || '')
        ));
        host.append(make(
            'div',
            {},
            (detail.syllabus_level || '?') + ' · target ' + (detail.target_proficiency || '—') +
            ' · speaking tier ' + (detail.speaking_tier || '—')
        ));
        host.append(make(
            'div',
            {},
            'status: ' + (detail.status || 'draft') +
            ' · validator: ' + (detail.errors || []).length + ' error(s), ' +
            (detail.warnings || []).length + ' warning(s)'
        ));
    }

    // Re-read the server's progress without replacing lesson answers or recordings.
    let refreshTimer = null;
    let progressRevision = 0;
    function refreshProgress() {
        const revision = ++progressRevision;
        window.clearTimeout(refreshTimer);
        refreshTimer = window.setTimeout(async () => {
            const { week, day, payload } = state;
            if (!week || !payload) {
                return;
            }
            try {
                const detail = await getJSON('/api/curriculum/week/' + week);
                if (revision !== progressRevision || state.payload !== payload) {
                    return;
                }
                state.weekDetail = detail;
                updateWeekCompletion(detail);
                if ((detail.days_detail || []).every(item => item.completed) &&
                    (detail.days_detail || []).length &&
                    day === detail.days_detail[detail.days_detail.length - 1].day) {
                    try {
                        window.history.replaceState(null, '', window.location.pathname + window.location.search);
                    } catch (err) {
                        /* ignore */
                    }
                }
                renderDayButtons(detail);
                highlightDayButton(day);
                const entry = (detail.days_detail || []).find((candidate) => candidate.day === day);
                const host = document.getElementById('cur-day-progress');
                if (host && entry && entry.progress) {
                    payload.progress = entry.progress;
                    renderDayProgress(host, entry.progress);
                    highlightMissing(document.getElementById('cur-lesson'), entry.progress);
                }
            } catch (err) {
                /* the marks are a convenience; ignore */
            }
        }, 250);
    }

    function highlightDayButton(day) {
        document.querySelectorAll('.cur-day-btn').forEach((node) => {
            node.classList.toggle('active', node.dataset.day === String(day));
        });
    }

    function showWeek(detail) {
        state.week = detail.week;
        state.weekDetail = detail;
        const select = document.getElementById('cur-week-select');
        if (select) {
            select.value = String(detail.week);
        }
        renderDayButtons(detail);
        renderWeekMeta(detail);
        updateWeekCompletion(detail);
    }

    async function selectWeek(week, writeHash = true) {
        const navigation = ++state.navigation;
        setStatus('Loading week ' + week + '…');
        try {
            const detail = await getJSON('/api/curriculum/week/' + week);
            if (navigation !== state.navigation) {
                return;
            }
            const days = detail.days_detail || [];
            if (days.length) {
                await openDay(days[0].day, { detail, writeHash });
            } else {
                showWeek(detail);
                state.day = null;
                state.payload = null;
                document.getElementById('cur-lesson').replaceChildren();
                setStatus('This week has no lesson days.');
            }
        } catch (err) {
            if (navigation === state.navigation) {
                setStatus('Could not load week ' + week + ': ' + err.message, true);
            }
        }
    }

    async function openDay(day, { detail = state.weekDetail, writeHash = true } = {}) {
        const navigation = ++state.navigation;
        setStatus('Loading day ' + day + '…');
        try {
            const payload = await getJSON('/api/curriculum/day/' + day);
            if (navigation !== state.navigation) {
                return;
            }
            if (!detail || detail.week !== payload.week) {
                detail = await getJSON('/api/curriculum/week/' + payload.week);
                if (navigation !== state.navigation) {
                    return;
                }
            }

            state.payload = payload;
            state.day = day;
            state.voices = payload.voices || state.voices;
            state.answers.clear();
            state.results.clear();
            const entry = (detail.days_detail || []).find((candidate) => candidate.day === day);
            if (entry && payload.progress) {
                entry.completed = payload.progress.completed;
            }
            showWeek(detail);

            highlightDayButton(day);
            renderLesson(payload);
            setStatus('');
            if (writeHash) {
                try {
                    window.history.replaceState(null, '', '#day=' + day);
                } catch (err) {
                    /* ignore */
                }
            }
        } catch (err) {
            if (navigation === state.navigation) {
                setStatus('Could not load day ' + day + ': ' + err.message, true);
            }
        }
    }

    function hashDay() {
        const match = /(?:^#|[?&])day=(\d+)(?:&|$)/.exec(window.location.hash || '');
        const day = match ? Number(match[1]) : null;
        return Number.isSafeInteger(day) && day > 0 ? day : null;
    }

    async function loadWeeks({ resume = false } = {}) {
        const navigation = ++state.navigation;
        try {
            const data = await getJSON('/api/curriculum/weeks');
            state.weeks = data.weeks || [];
            populateWeekSelect();
            const select = document.getElementById('cur-week-select');
            if (select && state.week) {
                select.value = String(state.week);
            }
            if (navigation !== state.navigation) {
                return;
            }

            const wanted = resume ? null : hashDay();
            const requestedWeek = wanted && state.weeks.find(week =>
                (week.days || []).includes(wanted));
            if (resume && hashDay()) {
                window.history.replaceState(null, '', window.location.pathname + window.location.search);
            }
            if (requestedWeek?.completed && data.focus?.week > requestedWeek.week) {
                await openDay(data.focus.day, { writeHash: false });
            } else if (wanted) {
                await openDay(wanted, { writeHash: false });
            } else if (data.focus && data.focus.day) {
                await openDay(data.focus.day, { writeHash: false });
            } else if (state.weeks.length) {
                await selectWeek(state.weeks[0].week, false);
            } else {
                setStatus('No v3 week files in curriculum/weeks yet.', true);
            }
        } catch (err) {
            if (navigation === state.navigation) {
                setStatus('Could not load the curriculum: ' + err.message, true);
            }
        }
    }

    function bindEvents() {
        document.querySelectorAll('.tab-btn:not([data-tab="lessons"])').forEach((tab) => {
            tab.addEventListener('click', stopLessonMedia);
        });
        document.addEventListener('click', (event) => {
            const word = event.target.closest && event.target.closest('.cur-say');
            if (word) {
                speak(word.dataset.say, {}).catch((err) => setStatus('Audio failed: ' + err.message, true));
            }
        });
        document.addEventListener('focusin', (event) => {
            if (isFrenchField(event.target)) {
                accentTarget = event.target;
                accentBar().hidden = false;
            }
        });
        document.addEventListener('focusout', (event) => {
            if (event.target === accentTarget) {
                window.setTimeout(() => {
                    if (!isFrenchField(document.activeElement)) {
                        accentBar().hidden = true;
                    }
                }, 0);
            }
        });
        const select = document.getElementById('cur-week-select');
        if (select) {
            select.addEventListener('change', () => {
                const value = parseInt(select.value, 10);
                if (!Number.isNaN(value)) {
                    selectWeek(value);
                }
            });
        }

        const reload = document.getElementById('cur-reload');
        if (reload) {
            reload.addEventListener('click', () => {
                state.audioCache.clear();
                loadWeeks();
            });
        }

        const tab = document.querySelector('.tab-btn[data-tab="lessons"]');
        if (tab) {
            tab.addEventListener('click', () => {
                if (!state.initialized) {
                    state.initialized = true;
                    loadWeeks();
                }
            });
        }

        window.addEventListener('hashchange', () => {
            const day = hashDay();
            if (day && day !== state.day) {
                openDay(day, { writeHash: false });
            } else if (!day) {
                loadWeeks();
            }
        });
    }

    function init() {
        if (state.initialized) {
            return;
        }
        if (!document.getElementById('cur-lesson')) {
            return;
        }
        state.initialized = true;
        bindEvents();
        loadWeeks();
    }

    // Used by the level screen to jump into a lesson.
    window.FrenchCurriculum = {
        openDay: (day) => openDay(day),
        resume: () => loadWeeks({ resume: true }),
        renderLevelExam: (paper, options) => renderExam(paper, (answers) => postJSON(
            '/api/levels/' + encodeURIComponent(paper.code) + '/exam/submit',
            { answers, attempt: paper.attempt }
        ), { ...options, level: paper.code }),
        refreshProgress
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // expose for debugging in the browser console
    window.CurriculumUI = {
        reload: loadWeeks,
        openDay: openDay,
        state: state
    };
})();
