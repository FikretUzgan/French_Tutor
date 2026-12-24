/* One place that knows how to turn a text-to-speech response into playback.
 *
 * Pocket TTS cannot change its speaking rate, so a slow request comes back as
 * normal-speed audio with `X-TTS-Playback-Rate: 0.75` and the browser has to
 * slow the element down itself. Any player that ignores that header sounds
 * exactly like the normal one -- which is what "yavaş konuşma normal ile aynı
 * hızda" looked like. Route every player through here.
 */
(function () {
    'use strict';

    const SLOW_RATE = '-25%';   // matches TTS_SLOW_RATE; the server sends the truth
    let activeAudio = null;
    let playToken = 0;

    async function fetchSpeech(text, options) {
        const opts = options || {};
        const body = { text: text, lang: opts.lang || 'fr' };
        if (opts.voice) body.voice = opts.voice;
        if (opts.engine) body.engine = opts.engine;
        if (opts.rate) body.rate = opts.rate;

        const response = await fetch('/api/audio/tts', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        if (!response.ok) {
            let detail = 'TTS failed (' + response.status + ')';
            try {
                const payload = await response.json();
                detail = payload.detail || payload.error || detail;
            } catch (error) { /* keep the status text */ }
            throw new Error(detail);
        }

        const headerRate = Number(response.headers.get('X-TTS-Playback-Rate'));
        return {
            url: URL.createObjectURL(await response.blob()),
            playbackRate: Number.isFinite(headerRate) && headerRate > 0 ? headerRate : 1
        };
    }

    /* Play a clip; resolves to the audio element (caller may keep it). */
    function playClip(clip, element) {
        // One TTS voice at a time, even when different parts of the page call us.
        playToken += 1;
        if (activeAudio) {
            activeAudio.pause();
            activeAudio.currentTime = 0;
        }
        const audio = element || new Audio();
        activeAudio = audio;
        audio.addEventListener('ended', () => {
            if (activeAudio === audio) activeAudio = null;
        }, { once: true });
        const rate = clip.playbackRate || 1;
        audio.src = clip.url;
        audio.playbackRate = rate;
        // Some browsers reset playbackRate when the media metadata arrives.
        audio.addEventListener('loadedmetadata', () => {
            audio.playbackRate = rate;
        }, { once: true });
        const played = audio.play();
        if (played && typeof played.catch === 'function') {
            played.catch((error) => console.error('TTS playback error:', error));
        }
        return audio;
    }

    async function playSpeech(text, options) {
        const token = ++playToken;
        const clip = await fetchSpeech(text, options);
        // A later request or direct clip has taken precedence while this fetched.
        if (token !== playToken) return null;
        return playClip(clip, (options || {}).element);
    }

    function stop() {
        playToken += 1;
        if (activeAudio) {
            activeAudio.pause();
            activeAudio.currentTime = 0;
            activeAudio = null;
        }
    }

    window.TTSClient = {
        SLOW_RATE: SLOW_RATE,
        fetchSpeech: fetchSpeech,
        playClip: playClip,
        playSpeech: playSpeech,
        stop: stop
    };
})();
