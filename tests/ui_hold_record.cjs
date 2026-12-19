// Optional offline DOM regression test. See README for the jsdom setup.
// Lesson recording is hold-to-talk: hold the button (or Space on the focused button), release to stop.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const { JSDOM } = require('jsdom');

test('lesson recording is push-to-talk', async (t) => {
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
    const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

    // A microphone whose opening can be held back, and a recorder that counts its uses.
    let micGate = null;
    const recorders = [];
    Object.defineProperty(window.navigator, 'mediaDevices', {
        value: {
            getUserMedia: async () => {
                if (micGate) await micGate;
                return { getTracks: () => [{ stop() {} }] };
            }
        }
    });
    window.MediaRecorder = class {
        static isTypeSupported() { return true; }
        constructor() { this.state = 'inactive'; this.mimeType = 'audio/webm'; recorders.push(this); }
        start() { this.state = 'recording'; }
        stop() {
            this.state = 'inactive';
            this.ondataavailable({ data: new window.Blob(['x']) });
            setImmediate(() => this.onstop());
        }
    };

    const uploads = [];
    const errors = [];
    window.addEventListener('error', event => errors.push(event.message));
    window.fetch = async (url) => {
        const path = new URL(url).pathname;
        const routes = {
            '/api/mode': { mode: 'production' }, '/api/health': { status: 'ok' },
            '/api/levels': { levels: [], current_level: 'A1.1' },
            '/api/curriculum/weeks': { weeks: [{ week: 1 }], focus: { day: 1 } },
            '/api/curriculum/week/1': { week: 1, days_detail: [{ day: 1 }] },
            '/api/curriculum/day/1': {
                day: 1, week: 1, progress: { speaking: 'missing' },
                sections: [
                    { name: 'PRACTICE', data: [{ id: 'd001-q07', type: 'write_free', prompt: 'Write.' }] },
                    { name: 'SPEAKING', data: { mode: 'read_aloud', scenario: 'Read.', reference: ['J’ai vingt ans.'] } }
                ]
            },
            '/api/speaking/reading-check': { accuracy: 1, transcript: 'J’ai vingt ans.', silent: false,
                tokens: [{ reference: 'J’ai', status: 'correct' }] }
        };
        if (path === '/api/setup/first-time') return Response.json({ status: 'success', starting_level: 'A1.1' });
        if (path === '/api/speaking/reading-check') uploads.push(path);
        if (!routes[path]) errors.push(path);
        return Response.json(routes[path] || {});
    };
    for (const script of window.document.querySelectorAll('script[src]')) {
        window.eval(fs.readFileSync('.' + new URL(script.src).pathname, 'utf8'));
    }
    await tick();
    find('.level-btn[data-level="A1.1"]').click();
    await settle();

    const section = find('#cur-lesson [data-section="SPEAKING"]');
    const button = section.querySelector('.cur-recorder button.btn-primary');
    const status = () => section.querySelector('.cur-rec-status').textContent;
    const down = () => button.dispatchEvent(new window.MouseEvent('pointerdown', { bubbles: true, button: 0 }));
    const up = () => window.document.dispatchEvent(new window.MouseEvent('pointerup', { bubbles: true }));
    const key = (type, target = button, extra = {}) => {
        const event = new window.KeyboardEvent(type, { code: 'Space', key: ' ', bubbles: true, cancelable: true, ...extra });
        target.dispatchEvent(event);
        return event;                   // so a test can ask whether the key's default action was cancelled
    };

    assert.match(button.textContent, /Hold to record/);

    // 1. Mouse: recording lasts exactly as long as the button is held.
    down();
    await settle();
    assert.equal(recorders.length, 1);
    assert.equal(recorders[0].state, 'recording');
    assert.match(status(), /Recording/);
    await sleep(450);
    assert.equal(recorders[0].state, 'recording', 'still recording while held');
    up();
    await settle();
    assert.equal(recorders[0].state, 'inactive');
    assert.equal(uploads.length, 1);
    assert.match(section.textContent, /Accuracy: 100%/);

    // 2. A mouse "click" after the release must not start another recording.
    button.dispatchEvent(new window.MouseEvent('click', { bubbles: true, detail: 1 }));
    await settle();
    assert.equal(recorders.length, 1);

    // 3. Keyboard: Space on the focused button is push-to-talk (no page scroll, no click on release).
    button.focus();
    const space = key('keydown');
    assert.equal(space.defaultPrevented, true);
    await settle();
    assert.equal(recorders.length, 2);
    key('keydown', button, { repeat: true });                // key repeat while held changes nothing
    await settle();
    assert.equal(recorders.length, 2);
    await sleep(450);
    const release = key('keyup');
    assert.equal(release.defaultPrevented, true);
    await settle();
    assert.equal(recorders[1].state, 'inactive');
    assert.equal(uploads.length, 2);

    // 4. Space anywhere else (typing, or nothing selected) does not record.
    const typing = section.ownerDocument.querySelector('#cur-lesson textarea');
    typing.focus();
    const typed = key('keydown', typing);
    assert.equal(typed.defaultPrevented, false, 'Space in a text field types a space');
    key('keydown', window.document.body);
    await settle();
    assert.equal(recorders.length, 2);

    // 5. Let go before the microphone has opened: no recording, a hint instead.
    let openMic;
    micGate = new Promise(resolve => { openMic = resolve; });
    down();
    up();
    openMic();
    micGate = null;
    await settle();
    assert.equal(recorders.length, 2, 'no recorder was created');
    assert.match(status(), /hold the button/i);

    // 6. A tap that is far too short is not sent (it would read as "no sound").
    down();
    await settle();
    up();
    await settle();
    assert.equal(recorders.length, 3);
    assert.equal(uploads.length, 2, 'nothing uploaded');
    assert.match(status(), /too short/i);

    // 7. Enter or a screen reader "clicks" the button (detail 0): that still toggles.
    button.dispatchEvent(new window.MouseEvent('click', { bubbles: true, detail: 0 }));
    await settle();
    assert.equal(recorders[3].state, 'recording');
    await sleep(450);
    button.dispatchEvent(new window.MouseEvent('click', { bubbles: true, detail: 0 }));
    await settle();
    assert.equal(recorders[3].state, 'inactive');
    assert.equal(uploads.length, 3);

    assert.deepEqual(errors, []);
});
