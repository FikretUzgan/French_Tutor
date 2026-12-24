const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');

function client(fetch) {
    const audio = [];
    class FakeAudio {
        constructor() { this.paused = false; audio.push(this); }
        addEventListener() {}
        play() { return Promise.resolve(); }
        pause() { this.paused = true; }
    }
    const window = {};
    vm.runInNewContext(fs.readFileSync('static/tts-client.js', 'utf8'), {
        window, fetch, Audio: FakeAudio,
        URL: { createObjectURL: () => 'blob:voice' }, console
    });
    return { tts: window.TTSClient, audio };
}

test('starting a second TTS clip stops the first voice', () => {
    const { tts, audio } = client(async () => { throw Error('unused'); });
    tts.playClip({ url: 'first', playbackRate: 1 });
    tts.playClip({ url: 'second', playbackRate: 1 });
    assert.equal(audio.length, 2);
    assert.equal(audio[0].paused, true);
    assert.equal(audio[1].paused, false);
});

test('a late first TTS response does not start over a newer one', async () => {
    let releaseFirst;
    const fetch = () => new Promise(resolve => {
        const respond = () => resolve({
            ok: true, headers: { get: () => '1' }, blob: async () => ({})
        });
        if (!releaseFirst) releaseFirst = respond;
        else respond();
    });
    const { tts, audio } = client(fetch);
    const first = tts.playSpeech('first');
    await tts.playSpeech('second');
    releaseFirst();
    await first;
    assert.equal(audio.length, 1);
});

test('Speaking Practice auto-play and an immediate Play click share one request and one voice', async () => {
    const playButton = {};
    const slowButton = {};
    let resolveClip;
    let requests = 0;
    let played = 0;
    const tts = {
        SLOW_RATE: '-25%',
        stop() {},
        fetchSpeech() {
            requests++;
            return new Promise(resolve => { resolveClip = resolve; });
        },
        playClip() { played++; }
    };
    const context = {
        window: { location: { origin: 'http://localhost:8000' } },
        document: {
            querySelectorAll: () => [], addEventListener() {},
            getElementById: id => ({ 'play-tts-btn': playButton,
                                     'play-tts-slow-btn': slowButton }[id] || {})
        },
        TTSClient: tts, console
    };
    vm.runInNewContext(fs.readFileSync('static/app.js', 'utf8'), context);
    context.setupTTSPlayback('Bonjour.');
    playButton.onclick();
    assert.equal(requests, 1);
    resolveClip({ url: 'blob:reply', playbackRate: 1 });
    for (let i = 0; i < 4; i++) await Promise.resolve();
    assert.equal(played, 1);
});
