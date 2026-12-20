/* Shared capture settings for lessons, exams and the local microphone test. */
window.TutorMic = (() => {
    const dialog = document.getElementById('mic-dialog');
    const input = document.getElementById('mic-input');
    const test = document.getElementById('mic-test');
    const feedback = document.getElementById('mic-feedback');
    const playback = document.getElementById('mic-playback');
    const key = 'frenchTutor.microphone';
    let device = '';
    try { device = localStorage.getItem(key) || ''; } catch {}

    async function open() {
        const audio = {
            channelCount: { ideal: 1 },
            autoGainControl: true,
            noiseSuppression: true,
            echoCancellation: true
        };
        if (device) audio.deviceId = { exact: device };
        try {
            return await navigator.mediaDevices.getUserMedia({ audio });
        } catch (err) {
            if (device && ['OverconstrainedError', 'NotFoundError'].includes(err.name)) {
                throw new Error('Select another input in Microphone settings.');
            }
            throw err;
        }
    }

    function monitor(stream, anchor) {
        const Context = window.AudioContext || window.webkitAudioContext;
        if (!Context) return () => null;
        let context, frame, highest = null;
        const meter = document.createElement('meter');
        meter.className = 'mic-level';
        meter.setAttribute('aria-label', 'Microphone peak in dBFS');
        meter.min = -60;
        meter.max = 0;
        meter.value = -60;
        function finish() {
            cancelAnimationFrame(frame);
            meter.remove();
            if (context && context.state !== 'closed') context.close().catch(() => {});
            context = null;
            return highest;
        }
        try {
            context = new Context();
            const analyser = context.createAnalyser();
            analyser.fftSize = 2048;
            context.createMediaStreamSource(stream).connect(analyser);
            const samples = new Float32Array(analyser.fftSize);
            anchor.after(meter);
            function update() {
                if (!stream.active) return finish();
                if (context.state === 'running') {
                    analyser.getFloatTimeDomainData(samples);
                    let peak = 0;
                    for (const value of samples) peak = Math.max(peak, Math.abs(value));
                    const db = 20 * Math.log10(Math.max(peak, 0.001));
                    highest = Math.max(highest ?? -60, db);
                    meter.value = Math.max(db, meter.value - 1);
                }
                frame = requestAnimationFrame(update);
            }
            update();
        } catch {
            // A missing analyser must never prevent recording.
            finish();
        }
        return finish;
    }

    async function listInputs() {
        if (!navigator.mediaDevices?.enumerateDevices) return;
        const devices = await navigator.mediaDevices.enumerateDevices().catch(() => []);
        if (!dialog.open) return;
        input.length = 1;
        for (const item of devices) {
            if (item.kind === 'audioinput' && item.deviceId && item.deviceId !== 'default') {
                input.add(new Option(item.label || 'Input ' + input.length, item.deviceId));
            }
        }
        if (device && !Array.from(input.options).some(o => o.value === device)) {
            input.add(new Option('Saved input (unavailable or permission needed)', device));
        }
        input.value = device;
    }

    input.onchange = () => {
        generation++;
        device = input.value;
        try { localStorage.setItem(key, device); } catch {}
        clearPlayback();
        feedback.textContent = '';
    };
    document.getElementById('mic-settings').onclick = () => {
        dialog.showModal();
        listInputs();
    };

    let session = null;
    function clearPlayback() {
        if (!playback.hasAttribute('src')) return;
        playback.pause();
        URL.revokeObjectURL(playback.src);
        playback.removeAttribute('src');
        playback.hidden = true;
    }
    function stop() {
        const current = session;
        if (!current) return;
        session = null;
        clearTimeout(current.timer);
        if (current.recorder?.state === 'recording') current.recorder.stop();
        current.stream?.getTracks().forEach(t => t.stop());
        const db = current.finish?.();
        input.disabled = false;
        test.textContent = 'Start test';
        if (db != null) {
            const hint = db <= -58 ? 'Almost silent. Check the input or mute switch.'
                : db < -30 ? 'Quiet. Try moving closer or switching input.'
                : db > -1 ? 'Very loud. Move back slightly.' : 'Listen to check clarity.';
            feedback.textContent = 'Peak ' + Math.round(db) + ' dBFS. ' + hint;
        } else feedback.textContent = '';
    }
    let generation = 0;
    function reset() {
        generation++;
        stop();
        clearPlayback();
        feedback.textContent = '';
    }
    dialog.onclose = reset;
    window.addEventListener('pagehide', reset);
    test.onclick = async () => {
        if (session) return stop();
        clearPlayback();
        const id = ++generation;
        const current = session = {};
        input.disabled = true;
        test.textContent = 'Cancel';
        feedback.textContent = 'Opening microphone…';
        try {
            const stream = await open();
            if (session !== current) {
                stream.getTracks().forEach(t => t.stop());
                return;
            }
            current.stream = stream;
            listInputs();
            const chunks = [];
            const recorder = current.recorder = new MediaRecorder(stream);
            recorder.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
            recorder.onstop = () => {
                if (session === current) stop();
                if (id !== generation || !dialog.open || !chunks.length) return;
                playback.src = URL.createObjectURL(new Blob(chunks, { type: recorder.mimeType }));
                playback.hidden = false;
            };
            recorder.start();
            current.finish = monitor(stream, test);
            test.textContent = 'Stop test';
            feedback.textContent = 'Recording…';
            current.timer = setTimeout(stop, 10000);
        } catch (err) {
            if (session !== current) return;
            stop();
            feedback.textContent = 'Microphone unavailable: ' + err.message;
        }
    };
    return { open, monitor };
})();
