// Optional offline DOM regression test. See README for the jsdom setup.
// Typing in a lesson, sending homework from the lesson, homework history.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const { JSDOM } = require('jsdom');

test('space types in lessons, homework is sent from the lesson and listed', async (t) => {
    const dom = new JSDOM(fs.readFileSync('templates/index.html', 'utf8'), {
        url: 'http://localhost:8000/', runScripts: 'outside-only'
    });
    const { window } = dom;
    t.after(() => window.close());
    window.HTMLElement.prototype.scrollIntoView = () => {};
    const find = selector => window.document.querySelector(selector);
    const tick = () => new Promise(resolve => setImmediate(resolve));
    const alerts = [];
    window.alert = message => alerts.push(message);
    window.URL.createObjectURL = () => 'blob:tts';
    window.HTMLMediaElement.prototype.play = () => Promise.resolve();
    window.HTMLMediaElement.prototype.pause = () => {};
    const spoken = [];
    const checks = [];

    const homework = [];
    const errors = [];
    window.addEventListener('error', event => errors.push(event.message));
    window.fetch = async (url, options) => {
        const path = new URL(url).pathname;
        const task = { id: 'd001-p01', type: 'fill_blank', prompt: 'Je ___ Selim.' };
        const essay = { id: 'd001-q07', type: 'write_free', prompt: 'Write three sentences.',
            model_answer: 'Je suis turc.', rubric: ['task', 'grammar'] };
        const routes = {
            '/api/mode': { mode: 'production' },
            '/api/health': { status: 'ok' },
            '/api/levels': { levels: [], current_level: 'A1.1' },
            '/api/curriculum/weeks': { weeks: [{ week: 1 }], focus: { day: 1 } },
            '/api/curriculum/week/1': { week: 1, days_detail: [{ day: 1 }] },
            '/api/curriculum/day/1': {
                day: 1, week: 1, sections: [
                    { name: 'GRAMMAR', data: 'Nationality agrees: *turque*.\n\n'
                        + '| | Masculine | Feminine | Pattern |\n|---|---|---|---|\n'
                        + '| French | français | française (f.) | the same word, with an e |\n'
                        + '\n| 0–10 | | 11–20 | |\n|---|---|---|---|\n| 0 zéro | 6 six | 11 onze | 16 seize |\n'
                        + '\n| | Être |\n|---|---|\n| je | suis |\n| il / elle / on | est |\n| plural | sont |\n'
                        + '\n| Mood | Form |\n|---|---|\n| subjunctive | que je sois |\n' },
                    { name: 'PRACTICE', data: [task, essay] },
                    { name: 'HOMEWORK', data: { prompt: 'Présentez-vous.', type: 'writing',
                        model_answer: 'Je m’appelle Selim.' } }
                ],
                progress: { practice_total: 1, practice_attempted: 0, speaking: 'not_required' }
            },
            '/api/homework/history': { submissions: [{
                submission_id: 1, lesson_id: 'v3-d1', submitted_at: '2026-12-19 21:00:00',
                status: 'graded', text_score: 72, passed: 1, overall_feedback: 'Bon début.'
            }] }
        };
        if (path === '/api/setup/first-time') {
            return Response.json({ status: 'success', starting_level: 'A1.1' });
        }
        if (path === '/api/audio/tts') {
            spoken.push(JSON.parse(options.body).text);
            return new Response(new window.Blob(['x']), { status: 200 });
        }
        if (path === '/api/curriculum/check') {
            checks.push(JSON.parse(options.body));
            return Response.json({ correct: true, feedback: 'Good, add a full stop.', model_answer: 'Je suis turc.',
                details: { score: 85, corrected_text: 'Je ne suis pas anglais.',
                    errors: [{ wrong: 'anglais', right: 'anglais.', why: 'end the sentence' }] } });
        }
        if (path === '/api/homework/submit') {
            assert.equal(options.headers['Content-Type'], 'application/json');
            homework.push(JSON.parse(options.body));
            return Response.json({ status: 'submitted', submission_id: 1, lesson_id: 'v3-d1', feedback: {
                text_score: 72, passed: true, grammar_feedback: 'Accord correct.',
                vocabulary_feedback: '', overall_feedback: 'Bon début.',
                corrections: [{ wrong: 'je suis appelle', right: 'je m’appelle', why: 'verbe pronominal' }]
            } });
        }
        if (!routes[path]) errors.push(path);
        return Response.json(routes[path] || {});
    };

    for (const script of window.document.querySelectorAll('script[src]')) {
        window.eval(fs.readFileSync('.' + new URL(script.src).pathname, 'utf8'));
    }
    await tick();
    find('.level-btn[data-level="A1.1"]').click();
    for (let i = 0; i < 5; i++) await tick();

    // 1. The speaking push-to-talk must not swallow spaces typed in a lesson.
    const input = find('#cur-lesson input.cur-input');
    assert.ok(input, 'lesson input rendered');
    const space = new window.KeyboardEvent('keydown', { code: 'Space', key: ' ', bubbles: true, cancelable: true });
    input.dispatchEvent(space);
    assert.equal(space.defaultPrevented, false);
    assert.deepEqual(alerts, []);

    // 1b. French words in grammar prose and tables are read aloud on click; label columns are not.
    const grammar = find('#cur-lesson [data-section="GRAMMAR"]');
    const cells = [...grammar.querySelectorAll('tbody td')];
    assert.equal(cells[0].classList.contains('cur-say'), false, 'label column stays silent');
    assert.ok(cells[2].classList.contains('cur-say'));
    assert.equal(cells[3].classList.contains('cur-say'), false, 'an English cell stays silent');
    // A header left empty continues the column before it (a table split in two halves)...
    const numbers = [...grammar.querySelectorAll('table')][1];
    assert.deepEqual([...numbers.querySelectorAll('tbody td')].map(td => td.classList.contains('cur-say')),
        [true, true, true, true]);
    // ...but an empty first header is the row-label column: only French pronouns are read there.
    const labels = [...[...grammar.querySelectorAll('table')][2].querySelectorAll('tbody tr')]
        .map(row => row.firstElementChild.classList.contains('cur-say'));
    assert.deepEqual(labels, [true, true, false]);
    // English columns (Mood: subjunctive) stay silent while the French beside them is read.
    const mood = [...[...grammar.querySelectorAll('table')][3].querySelectorAll('tbody td')];
    assert.deepEqual(mood.map(td => td.classList.contains('cur-say')), [false, true]);
    grammar.querySelector('em').click();
    cells[2].click();
    for (let i = 0; i < 5; i++) await tick();
    assert.deepEqual(spoken, ['turque', 'française']);

    // 1c. An accent bar types French letters a Turkish keyboard lacks; Shift gives capitals.
    input.value = 'tr';
    input.focus();
    input.setSelectionRange(1, 1);
    const bar = find('#cur-accent-bar');
    assert.ok(bar && !bar.hidden, 'accent bar shown for a lesson field');
    const key = letter => [...bar.querySelectorAll('button')].find(b => b.textContent === letter);
    assert.equal(key('ç'), undefined, 'ç is on the Turkish keyboard already');
    key('è').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    key('œ').dispatchEvent(new window.MouseEvent('click', { bubbles: true, shiftKey: true }));
    assert.equal(input.value, 'tèŒr');

    // 1d. A free-writing exercise is checked by the AI tutor and its mistakes are listed.
    const card = find('#cur-lesson [data-item-id="d001-q07"]');
    card.querySelector('textarea').value = 'Je ne suis pas anglais';
    const ask = [...card.querySelectorAll('button')].find(b => /Check with AI/.test(b.textContent));
    assert.ok(ask, 'AI check button on a free-writing item');
    ask.click();
    for (let i = 0; i < 5; i++) await tick();
    assert.deepEqual(checks, [{ item_id: 'd001-q07', answer: 'Je ne suis pas anglais' }]);
    const review = card.querySelector('.cur-feedback-host').textContent;
    assert.match(review, /85\/100/);
    assert.match(review, /anglais → anglais\./);
    assert.match(review, /Je ne suis pas anglais\./);
    assert.doesNotMatch(card.textContent, /phase 3/);

    // 2. Homework is sent from the lesson as JSON and the review is shown there.
    const section = find('#cur-lesson [data-section="HOMEWORK"]');
    section.querySelector('textarea').value = 'Je m’appelle Selim.';
    const send = [...section.querySelectorAll('button')].find(b => /Submit for feedback/.test(b.textContent));
    assert.ok(send, 'submit button in the HOMEWORK section');
    send.click();
    for (let i = 0; i < 5; i++) await tick();
    assert.deepEqual(homework, [{ lesson_id: 'v3-d1', homework_text: 'Je m’appelle Selim.' }]);
    assert.match(section.textContent, /72/);
    assert.match(section.textContent, /Bon début\./);
    assert.match(section.textContent, /je m’appelle/);

    // 3. The Homework tab lists past submissions.
    find('[data-tab="homework"]').click();
    for (let i = 0; i < 5; i++) await tick();
    assert.match(find('#homework-history').textContent, /Day 1/);
    assert.match(find('#homework-history').textContent, /72/);
    assert.deepEqual(errors, []);
});
