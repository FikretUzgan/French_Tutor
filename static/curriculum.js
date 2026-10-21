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
            throw new Error(await errorMessage(response));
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
            throw new Error(await errorMessage(response));
        }
        return response.json();
    }

    async function errorMessage(response) {
        let detail = 'HTTP ' + response.status;
        try {
            const data = await response.json();
            if (data && data.detail) {
                if (typeof data.detail === 'string') {
                    detail = data.detail;
                } else if (data.detail.message) {
                    detail = data.detail.message;
                } else {
                    detail = JSON.stringify(data.detail);
                }
            }
        } catch (err) {
            /* not JSON */
        }
        return detail;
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
            throw new Error(await errorMessage(response));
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
        const clip = await audioUrl(text, options);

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

    function proseSection(markdown) {
        const body = make('div', { class: 'cur-prose', html: renderMarkdown(markdown) });
        decorateFrenchQuotes(body);
        return body;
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

    function renderHomework(homework) {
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
        const actions = make(
            'div',
            { class: 'cur-actions' },
            button('Show model answer', () => {
                feedback.innerHTML = '';
                feedback.append(make(
                    'div',
                    { class: 'cur-feedback pending' },
                    make('strong', { text: 'Model answer' }),
                    make('div', { text: homework.model_answer || '—' }),
                    make('p', { class: 'cur-expected', text: 'AI grading arrives with the DeepSeek layer (phase 3); until then compare your text with this answer.' })
                ));
            }, 'btn-secondary')
        );
        wrapper.append(actions, feedback);
        return sectionShell('HOMEWORK', wrapper);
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
            audioRow.append(button('🔊 Play audio', () => playAudioText(item.audio), 'btn-secondary'));
            audioRow.append(button('🐢 Slow', () => playAudioText(item.audio, true), 'btn-secondary'));
            card.append(make('div', { class: 'cur-item-body' }, audioRow));
            if (item.type !== 'speak_read') {
                card.append(make('div', { class: 'cur-section-note', text: 'The text is not shown on purpose — listen and answer.' }));
            }
        }

        if (item.prompt) {
            card.append(make('div', { class: 'cur-item-prompt', text: item.prompt }));
        }

        const body = make('div', { class: 'cur-item-body' });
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
                buildSpeakRead(item, body);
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
        } else if (item.type === 'speak_read') {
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

        actions.append(button('Show model answer', () => {
            const card = textarea.closest('.cur-item');
            const host = card.querySelector('.cur-feedback-host');
            host.innerHTML = '';
            host.append(make(
                'div',
                { class: 'cur-feedback pending' },
                make('strong', { text: 'Model answer' }),
                make('div', { text: item.model_answer || '—' }),
                (item.rubric || []).length
                    ? make('p', { class: 'cur-expected', text: 'Rubric: ' + item.rubric.join(', ') + '. AI grading arrives with the DeepSeek layer (phase 3).' })
                    : null
            ));
        }, 'btn-secondary'));
    }

    function buildSpeakRead(item, body) {
        body.append(makeRecorder({
            reference: item.audio || (item.answer ? String(item.answer) : ''),
            mode: 'reading'
        }));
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
            case 'write_free': {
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
        const status = make('span', { class: 'cur-rec-status', text: 'No recording yet.' });
        const result = make('div', {});
        let recorder = null;
        let chunks = [];
        let stream = null;

        const recordButton = button('🎤 Record', null, 'btn-primary');
        recordButton.addEventListener('click', async () => {
            if (recorder && recorder.state === 'recording') {
                recorder.stop();
                return;
            }
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                status.textContent = 'This browser cannot record audio.';
                return;
            }
            try {
                stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            } catch (err) {
                status.textContent = 'Microphone unavailable: ' + err.message;
                return;
            }

            chunks = [];
            const preferred = 'audio/webm;codecs=opus';
            recorder = MediaRecorder.isTypeSupported(preferred)
                ? new MediaRecorder(stream, { mimeType: preferred })
                : new MediaRecorder(stream);

            recorder.ondataavailable = (event) => {
                if (event.data && event.data.size) {
                    chunks.push(event.data);
                }
            };
            recorder.onstop = async () => {
                if (stream) {
                    stream.getTracks().forEach((track) => track.stop());
                    stream = null;
                }
                recordButton.textContent = '🎤 Record';
                recordButton.disabled = true;
                status.textContent = 'Scoring…';
                status.classList.remove('recording');
                const blob = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' });
                try {
                    await analyse(blob);
                } catch (err) {
                    status.textContent = 'Could not score: ' + err.message;
                } finally {
                    recordButton.disabled = false;
                    status.textContent = status.textContent === 'Scoring…' ? 'Done.' : status.textContent;
                }
            };

            recorder.start();
            recordButton.textContent = '⏹ Stop';
            status.textContent = 'Recording… speak now.';
            status.classList.add('recording');
        });

        async function analyse(blob) {
            const form = new FormData();
            const extension = (blob.type.indexOf('ogg') >= 0) ? 'ogg' : 'webm';
            form.append('file', blob, 'recording.' + extension);
            if (state.day) {
                form.append('day', String(state.day));   // the server records the evidence
            }

            if (opts.mode === 'reading' && opts.reference) {
                form.append('reference', opts.reference);
                const response = await fetch(API + '/api/speaking/reading-check', { method: 'POST', body: form });
                if (!response.ok) {
                    throw new Error(await errorMessage(response));
                }
                renderReadingCheck(await response.json());
                refreshProgress();
            } else {
                const response = await fetch(API + '/api/audio/transcribe', { method: 'POST', body: form });
                if (!response.ok) {
                    throw new Error(await errorMessage(response));
                }
                renderTranscript(await response.json());
                refreshProgress();
            }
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
            box.append(make(
                'p',
                { class: 'cur-section-note' },
                'Conversation feedback arrives with the DeepSeek layer (phase 3); the transcript above is verbatim.'
            ));
            result.append(box);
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

    function renderExam(exam, payload) {
        const wrapper = make('div');
        const banner = make(
            'div',
            { class: 'cur-exam-banner' },
            make('h2', { text: '📝 ' + (exam.format || 'Exam') }),
            make('p', {
                text: 'Total ' + (exam.total_points || 100) + ' points · pass rule: at least ' +
                    ((exam.pass || {}).overall || 50) + '/100 overall and at least ' +
                    ((exam.pass || {}).per_section_min || 5) + ' per section.'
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
                sectionNode.append(make('div', { class: 'cur-section-note', text: 'Speaking tasks: record your answer with the microphone where possible.' }));
            }
            (section.items || []).forEach((item) => {
                sectionNode.append(itemCard(item, { mode: 'exam', showPoints: true, hideCheck: true }));
            });
            wrapper.append(sectionNode);
        });

        const submitRow = make('div', { class: 'cur-actions' });
        submitRow.append(button('Submit exam', () => submitExam(payload, wrapper, submitRow), 'btn-primary'));
        submitRow.append(button('Reset answers', () => resetExam(wrapper), 'btn-secondary'));
        wrapper.append(submitRow);

        const resultHost = make('div', {});
        wrapper.append(resultHost);

        return sectionShell('EXAM', wrapper);
    }

    function resetExam(wrapper) {
        wrapper.querySelectorAll('.cur-item').forEach((card) => {
            card._selected = null;
            if (card._optionButtons) {
                card._optionButtons.forEach((optionButton) => optionButton.classList.remove('selected', 'correct', 'wrong'));
            }
            card.querySelectorAll('input.cur-input, textarea').forEach((input) => {
                input.value = '';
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
        state.results.clear();
    }

    async function submitExam(payload, wrapper, submitRow) {
        const cards = wrapper.querySelectorAll('.cur-item');
        const answers = {};
        cards.forEach((card) => {
            const item = state.items.get(card.dataset.itemId);
            if (!item) {
                return;
            }
            const answer = collectAnswer(item, card);
            if (!isEmptyAnswer(answer)) {
                answers[item.id] = answer;
            }
        });

        const submitButton = submitRow.querySelector('.btn-primary');
        submitButton.disabled = true;
        submitButton.textContent = 'Grading…';
        try {
            const result = await postJSON('/api/curriculum/exam/submit', {
                day: payload.day,
                answers: answers
            });
            renderExamResult(result, wrapper);
            refreshProgress();
        } catch (err) {
            submitRow.append(make('span', { class: 'cur-section-note', text: 'Could not submit: ' + err.message }));
        } finally {
            submitButton.disabled = false;
            submitButton.textContent = 'Submit exam';
        }
    }

    function renderExamResult(result, wrapper) {
        // per-item feedback
        result.sections.forEach((section) => {
            section.items.forEach((itemResult) => {
                const card = wrapper.querySelector('.cur-item[data-item-id="' + itemResult.item_id + '"]');
                if (!card) {
                    return;
                }
                const item = state.items.get(itemResult.item_id);
                if (itemResult.status === 'pending') {
                    renderFeedback(card, {
                        pending: true,
                        feedback: 'Not graded yet — this task needs the AI tutor (phase 3).',
                        model_answer: itemResult.model_answer,
                        rubric: itemResult.rubric
                    });
                } else {
                    renderFeedback(card, {
                        correct: itemResult.status === 'correct',
                        almost_correct: Boolean(itemResult.almost_correct),
                        feedback: itemResult.feedback || '',
                        expected: itemResult.expected || [],
                        explanation: itemResult.explanation || ''
                    });
                }
                if (item && item.type === 'write_free' && itemResult.status === 'pending') {
                    const host = card.querySelector('.cur-feedback-host');
                    if (host && itemResult.model_answer) {
                        host.append(make('div', { class: 'cur-section-note', text: 'Model answer: ' + itemResult.model_answer }));
                    }
                }
            });
        });

        const host = wrapper.querySelector('.cur-exam-summary') || make('div', {});
        host.innerHTML = '';
        host.className = 'cur-exam-summary';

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
            text: 'Earned ' + result.earned_points + '/' + result.total_points +
                ' automatically; ' + result.pending_points + ' point(s) still need the AI tutor.'
        }));
        host.append(table);

        let verdict;
        let verdictClass;
        if (!result.completed) {
            verdictClass = 'pending';
            verdict = 'Pending: written and spoken production is graded by the tutor (phase 3). ' +
                'Comprehension alone is ' + result.earned_points + '/' + result.auto_points + '.';
        } else if (result.passed) {
            verdictClass = 'pass';
            verdict = 'Passed ✔ (' + result.earned_points + '/' + result.total_points + ')';
        } else {
            verdictClass = 'fail';
            verdict = 'Not passed (' + result.earned_points + '/' + result.total_points +
                '). The lesson stays open; weak tags are recommended for review.';
        }
        host.append(make('div', { class: 'cur-verdict ' + verdictClass, text: verdict }));

        // keep only the latest table
        wrapper.querySelectorAll('.cur-exam-summary').forEach((node) => {
            if (node !== host) {
                node.remove();
            }
        });
        wrapper.append(host);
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
                    return renderHomework(data || {});
                case 'EXAM':
                    return renderExam(data || {}, payload);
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

    function renderLesson(payload) {
        const root = document.getElementById('cur-lesson');
        if (!root) {
            return;
        }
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
            const label = 'Week ' + week.week + ' — ' + (week.title || '') +
                ' (' + (week.syllabus_level || '?') + ')' +
                (week.status === 'ready' ? ' ✔' : '');
            select.append(make('option', { value: String(week.week), text: label }));
        });
        if (!state.weeks.length) {
            select.append(make('option', { value: '', text: 'No week files found' }));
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

    // Re-read the week so the day buttons show what the server counts as complete.
    let refreshTimer = null;
    function refreshProgress() {
        window.clearTimeout(refreshTimer);
        refreshTimer = window.setTimeout(async () => {
            if (!state.week) {
                return;
            }
            try {
                const detail = await getJSON('/api/curriculum/week/' + state.week);
                state.weekDetail = detail;
                renderDayButtons(detail);
                highlightDayButton(state.day);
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

    async function selectWeek(week, day) {
        const select = document.getElementById('cur-week-select');
        if (select) {
            select.value = String(week);
        }
        try {
            const detail = await getJSON('/api/curriculum/week/' + week);
            state.week = week;
            state.weekDetail = detail;
            renderDayButtons(detail);
            renderWeekMeta(detail);
            const days = detail.days_detail || [];
            const target = day && days.some((entry) => entry.day === day)
                ? day
                : (days.length ? days[0].day : null);
            if (target) {
                await openDay(target, true);
            }
        } catch (err) {
            setStatus('Could not load week ' + week + ': ' + err.message, true);
        }
    }

    async function openDay(day, keepWeek) {
        setStatus('Loading day ' + day + '…');
        try {
            const payload = await getJSON('/api/curriculum/day/' + day);
            state.payload = payload;
            state.day = day;
            state.week = payload.week;
            state.voices = payload.voices || state.voices;
            state.answers.clear();
            state.results.clear();

            if (!keepWeek && state.weekDetail && state.weekDetail.week !== payload.week) {
                await selectWeek(payload.week, day);
                return;
            }
            if (state.weekDetail && state.weekDetail.week !== payload.week) {
                state.weekDetail = await getJSON('/api/curriculum/week/' + payload.week);
                renderDayButtons(state.weekDetail);
                renderWeekMeta(state.weekDetail);
                const select = document.getElementById('cur-week-select');
                if (select) {
                    select.value = String(payload.week);
                }
            }

            highlightDayButton(day);
            renderLesson(payload);
            setStatus('');
            try {
                window.history.replaceState(null, '', '#day=' + day);
            } catch (err) {
                /* ignore */
            }
        } catch (err) {
            setStatus('Could not load day ' + day + ': ' + err.message, true);
        }
    }

    function hashDay() {
        const match = /day=(\d{1,3})/.exec(window.location.hash || '');
        return match ? parseInt(match[1], 10) : null;
    }

    async function loadWeeks() {
        try {
            const data = await getJSON('/api/curriculum/weeks');
            state.weeks = data.weeks || [];
            populateWeekSelect();

            const wanted = hashDay();
            if (wanted) {
                const week = Math.floor((wanted - 1) / 5) + 1;
                await selectWeek(week, wanted);
                return;
            }
            if (state.weeks.length) {
                await selectWeek(state.weeks[0].week);
            } else {
                setStatus('No v3 week files in curriculum/weeks yet.', true);
            }
        } catch (err) {
            setStatus('Could not load the curriculum: ' + err.message, true);
        }
    }

    function bindEvents() {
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
                const week = Math.floor((day - 1) / 5) + 1;
                selectWeek(week, day);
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
