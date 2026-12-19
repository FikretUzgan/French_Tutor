// Optional offline DOM regression test. See README for the jsdom setup.
// A recording with no sound must say so, not report "Accuracy: 0%" as if the learner misread.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const { JSDOM } = require('jsdom');

test('a silent recording is reported as a microphone problem', async (t) => {
    const dom = new JSDOM(fs.readFileSync('templates/index.html', 'utf8'), {
        url: 'http://localhost:8000/', runScripts: 'outside-only'
    });
    const { window } = dom;
    t.after(() => window.close());
    window.HTMLElement.prototype.scrollIntoView = () => {};
    window.alert = () => {};
    const find = selector => window.document.querySelector(selector);
    const tick = () => new Promise(resolve => setImmediate(resolve));
    const settle = async () => { for (let i = 0; i < 8; i++) await tick(); };

    // The browser side of recording: a microphone and a recorder that "records" one chunk.
    Object.defineProperty(window.navigator, 'mediaDevices', {
        value: { getUserMedia: async () => ({ getTracks: () => [{ stop() {} }] }) }
    });
    window.MediaRecorder = class {
        static isTypeSupported() { return true; }
        constructor() { this.state = 'inactive'; this.mimeType = 'audio/webm'; }
        start() { this.state = 'recording'; }
        stop() {
            this.state = 'inactive';
            this.ondataavailable({ data: new window.Blob(['x']) });
            setImmediate(() => this.onstop());
        }
    };

    let transcribe = { text: '', silent: true };
    let reading = { accuracy: 0, transcript: '', silent: true, tokens: [{ reference: 'J’ai', status: 'missing' }] };
    let speaking = { mode: 'read_aloud', scenario: 'Read.', reference: ['J’ai vingt-deux ans.'] };
    const errors = [];
    window.addEventListener('error', event => errors.push(event.message));
    window.fetch = async (url) => {
        const path = new URL(url).pathname;
        const routes = {
            '/api/mode': { mode: 'production' },
            '/api/health': { status: 'ok' },
            '/api/levels': { levels: [], current_level: 'A1.1' },
            '/api/curriculum/weeks': { weeks: [{ week: 1 }], focus: { day: 1 } },
            '/api/curriculum/week/1': { week: 1, days_detail: [{ day: 1 }] },
            '/api/curriculum/day/1': {
                day: 1, week: 1, sections: [{ name: 'SPEAKING', data: speaking }],
                progress: { speaking: 'missing' }
            },
            '/api/speaking/reading-check': reading,
            '/api/audio/transcribe': transcribe,
            '/api/speaking/scenario': { scenario: 'Introduce yourself.', location: 'Lyon', targets: [] }
        };
        if (path === '/api/setup/first-time') {
            return Response.json({ status: 'success', starting_level: 'A1.1' });
        }
        if (!routes[path]) errors.push(path);       // e.g. the AI reply must not be requested
        return Response.json(routes[path] || {});
    };

    for (const script of window.document.querySelectorAll('script[src]')) {
        window.eval(fs.readFileSync('.' + new URL(script.src).pathname, 'utf8'));
    }
    await tick();
    find('.level-btn[data-level="A1.1"]').click();
    await settle();

    const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
    const press = button => button.dispatchEvent(new window.MouseEvent('pointerdown', { bubbles: true, button: 0 }));
    const release = () => window.document.dispatchEvent(new window.MouseEvent('pointerup', { bubbles: true }));
    const recordButton = root => [...root.querySelectorAll('button')].find(b => /record/i.test(b.textContent));

    // Hold the button for a moment (a press under 0.4 s counts as a slip), then release.
    async function record(root) {
        press(recordButton(root));
        await settle();
        await sleep(450);
        release();
        await settle();
    }

    // 1. A read-aloud sentence: a warning instead of "Accuracy: 0%" and a row of missing words.
    const section = find('#cur-lesson [data-section="SPEAKING"]');
    await record(section.querySelector('.cur-recorder'));
    assert.match(section.textContent, /No sound reached the microphone/);
    assert.doesNotMatch(section.textContent, /Accuracy/);

    // 1b. Pressing Record again clears the old result at once (it must not look current).
    press(recordButton(section));
    await settle();
    assert.doesNotMatch(section.textContent, /No sound reached the microphone/);
    await sleep(450);
    release();                          // still silent: the mock answers the same
    await settle();

    // 1c. Sound was recorded but no word was recognised: a different message, not "Accuracy: 0%".
    reading = { accuracy: 0, transcript: '', silent: false, tokens: [{ reference: 'J’ai', status: 'missing' }] };
    await record(section.querySelector('.cur-recorder'));
    assert.match(section.textContent, /no words were recognised/i);
    assert.doesNotMatch(section.textContent, /No sound reached the microphone|Accuracy/);

    // 2. A free speaking task (no sentence to read): the same warning.
    speaking = { mode: 'free_talk', scenario: 'Talk about your day.' };
    await window.FrenchCurriculum.openDay(1);
    await settle();
    const free = find('#cur-lesson [data-section="SPEAKING"]');
    await record(free.querySelector('.cur-recorder'));
    assert.match(free.textContent, /No sound reached the microphone/);

    // 3. The Speaking tab: the same warning, and no AI reply is requested for nothing.
    find('[data-tab="speaking"]').click();
    await settle();
    await new Promise(resolve => setTimeout(resolve, 150));
    await settle();
    find('#ptt-btn').dispatchEvent(new window.MouseEvent('mousedown', { bubbles: true }));
    await settle();
    await sleep(450);
    window.document.dispatchEvent(new window.MouseEvent('mouseup', { bubbles: true }));
    await settle();
    assert.match(find('#recording-status').textContent, /No sound reached the microphone/);

    assert.deepEqual(errors, []);
});
