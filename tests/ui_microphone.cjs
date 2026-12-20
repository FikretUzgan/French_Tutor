const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { JSDOM } = require('jsdom');

test('device choice, meter, local playback and cancellation', async () => {
    const { window: w } = new JSDOM(fs.readFileSync('templates/index.html', 'utf8'), {
        url: 'http://localhost/', runScripts: 'outside-only', pretendToBeVisual: true
    });
    const get = id => w.document.getElementById(id);
    let options, stopped = 0, revoked = false;
    const dialog = get('mic-dialog');
    dialog.showModal = () => { dialog.open = true; };
    w.navigator.mediaDevices = {
        enumerateDevices: async () => [{kind: 'audioinput', deviceId: 'usb', label: 'USB'}],
        getUserMedia: async ({audio}) => {
            options = audio;
            return {active: true, getTracks: () => [{stop() { stopped++; }}]};
        }
    };
    w.AudioContext = class {
        state = 'running';
        createAnalyser() { return { getFloatTimeDomainData(a) { a.fill(0.1); } }; }
        createMediaStreamSource() { return {connect() {}}; }
        async close() {}
    };
    w.MediaRecorder = class {
        start() { this.state = 'recording'; }
        stop() {
            this.state = 'inactive';
            this.ondataavailable({data: new w.Blob(['test'])});
            this.onstop();
        }
    };
    w.URL.createObjectURL = () => 'blob:local';
    w.URL.revokeObjectURL = () => { revoked = true; };
    get('mic-playback').pause = () => {};
    w.eval(fs.readFileSync('static/microphone.js', 'utf8'));
    get('mic-settings').click();
    await new Promise(resolve => setImmediate(resolve));
    get('mic-input').value = 'usb';
    get('mic-input').onchange();
    await get('mic-test').onclick();
    assert.equal(options.deviceId.exact, 'usb');
    assert.ok(options.autoGainControl && options.noiseSuppression && options.echoCancellation);
    assert.ok(w.document.querySelector('meter').value > -21);
    await get('mic-test').onclick();
    assert.equal(stopped, 1);
    assert.equal(w.document.querySelector('meter'), null);
    assert.equal(get('mic-playback').hidden, false);
    await get('mic-test').onclick();
    assert.ok(revoked);
    dialog.open = false;
    dialog.onclose();
    assert.equal(stopped, 2);
    assert.equal(get('mic-playback').hidden, true);
    await new Promise(resolve => setImmediate(resolve));
    w.close();
});
