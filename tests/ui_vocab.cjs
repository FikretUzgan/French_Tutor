// Optional offline DOM regression test. See README for the jsdom setup.
// Vocabulary practice keeps the screen compact so Next Question / End Practice stay in view.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const { JSDOM } = require('jsdom');

test('vocabulary practice hides what is not needed while answering', async (t) => {
    const dom = new JSDOM(fs.readFileSync('templates/index.html', 'utf8'), {
        url: 'http://localhost:8000/', runScripts: 'outside-only'
    });
    const { window } = dom;
    t.after(() => window.close());
    window.HTMLElement.prototype.scrollIntoView = () => {};
    window.HTMLMediaElement.prototype.pause = () => {};
    window.alert = () => {};
    const find = selector => window.document.querySelector(selector);
    const shown = selector => find(selector).style.display !== 'none';
    const tick = () => new Promise(resolve => setImmediate(resolve));
    const settle = async () => { for (let i = 0; i < 8; i++) await tick(); };

    const question = {
        question_id: 'c1', french_word: 'bonjour', question: 'How do you say “hello”?',
        options: ['bonjour', 'merci', 'au revoir', 'salut'],
        srs_meta: { next_review_date: '2026-12-21', interval_days: 1, repetitions: 0 }
    };
    window.fetch = async (url) => {
        const path = new URL(url).pathname;
        const routes = {
            '/api/mode': { mode: 'production' }, '/api/health': { status: 'ok' },
            '/api/levels': { levels: [], current_level: 'A1.1' },
            '/api/curriculum/weeks': { weeks: [] },
            '/api/vocabulary/stats': { total_vocab: 0 },
            '/api/vocabulary/practice': { questions: [question, question] },
            '/api/vocabulary/check': { correct: true, feedback: 'Correct!', ipa: 'bɔ̃ʒuʁ', tr: 'merhaba',
                example: 'Bonjour, je m’appelle Selim.', correct_answer: 'bonjour',
                srs: { interval_days: 3, next_review_date: '2026-12-23' } }
        };
        if (path === '/api/setup/first-time') return Response.json({ status: 'success', starting_level: 'A1.1' });
        return Response.json(routes[path] || {});
    };
    for (const script of window.document.querySelectorAll('script[src]')) {
        window.eval(fs.readFileSync('.' + new URL(script.src).pathname, 'utf8'));
    }
    await tick();
    find('.level-btn[data-level="A1.1"]').click();
    await settle();
    find('[data-tab="vocabulary"]').click();
    await settle();
    const tab = find('#vocabulary-tab');
    assert.equal(tab.classList.contains('vocab-practicing'), false);

    // While practising: the mode chooser and the page title give way to the question.
    find('#start-vocab-practice').click();
    await settle();
    assert.equal(tab.classList.contains('vocab-practicing'), true);
    assert.ok(shown('#vocab-submit-btn'));

    // After the answer: no second Submit button, and the extra facts share one line.
    find('input[name="vocab-answer"]').click();
    find('#vocab-submit-btn').click();
    await settle();
    assert.ok(shown('#vocab-feedback'));
    assert.equal(find('#vocab-submit-btn').parentElement.style.display, 'none');
    const small = find('#vocab-feedback-text').querySelectorAll('small');
    assert.equal(small.length, 1);
    assert.match(small[0].textContent, /bɔ̃ʒuʁ.*merhaba.*Interval 1d → 3d/);
    assert.match(find('#vocab-feedback-text').textContent, /Bonjour, je m’appelle Selim\./);

    // Not the last question yet: Next stays, the end button keeps its name.
    assert.ok(shown('#vocab-next-btn'));
    assert.equal(find('#vocab-end-btn').textContent, 'End Practice');

    // The next question brings Submit back.
    find('#vocab-next-btn').click();
    await settle();
    assert.notEqual(find('#vocab-submit-btn').parentElement.style.display, 'none');
    assert.match(find('#vocab-progress-text').textContent, /Question 2\/2/);

    // The last answer ends the set: no Next (it used to wrap round to question 1), a score, a Finish button.
    find('input[name="vocab-answer"]').click();
    find('#vocab-submit-btn').click();
    await settle();
    assert.equal(shown('#vocab-next-btn'), false);
    assert.equal(find('#vocab-end-btn').textContent, 'Finish Practice');
    assert.match(find('#vocab-feedback-text').textContent, /Practice complete: 2\/2 correct/);

    // Even if Next is triggered anyway, it never starts over.
    window.nextVocabQuestion();
    await settle();
    assert.equal(tab.classList.contains('vocab-practicing'), false, 'practice ended instead of wrapping');
    assert.ok(shown('#start-vocab-practice'));

    // A new practice starts clean: question 1, Next back, button named End Practice again.
    find('#start-vocab-practice').click();
    await settle();
    assert.match(find('#vocab-progress-text').textContent, /Question 1\/2/);
    assert.ok(shown('#vocab-next-btn'));
    assert.equal(find('#vocab-end-btn').textContent, 'End Practice');
    find('input[name="vocab-answer"]').click();
    find('#vocab-submit-btn').click();
    await settle();
    find('#vocab-end-btn').click();
    await settle();
    assert.equal(tab.classList.contains('vocab-practicing'), false);
    assert.ok(shown('#vocab-stats'));
});

test('a hidden previous choice cannot replace a typed answer', async (t) => {
    const dom = new JSDOM(fs.readFileSync('templates/index.html', 'utf8'), {
        url: 'http://localhost:8000/', runScripts: 'outside-only'
    });
    const { window } = dom;
    t.after(() => window.close());
    window.HTMLElement.prototype.scrollIntoView = () => {};
    window.HTMLMediaElement.prototype.pause = () => {};
    window.alert = () => {};
    const find = selector => window.document.querySelector(selector);
    const tick = () => new Promise(resolve => setImmediate(resolve));
    const settle = async () => { for (let i = 0; i < 8; i++) await tick(); };
    const submitted = [];
    const questions = [
        { question_id: 'first', question: 'Choose', options: ['le', 'la'] },
        { question_id: 'second', question: 'She is 19 years old.', options: [] }
    ];
    window.fetch = async (url, options) => {
        const path = new URL(url).pathname;
        if (path === '/api/vocabulary/check') {
            submitted.push(JSON.parse(options.body));
            return Response.json({ correct: true, feedback: 'Correct!' });
        }
        return Response.json({
            '/api/mode': { mode: 'production' }, '/api/health': { status: 'ok' },
            '/api/levels': { levels: [], current_level: 'A1.1' },
            '/api/curriculum/weeks': { weeks: [] },
            '/api/vocabulary/stats': { total_vocab: 0 },
            '/api/vocabulary/practice': { questions }
        }[path] || {});
    };
    for (const script of window.document.querySelectorAll('script[src]')) {
        window.eval(fs.readFileSync('.' + new URL(script.src).pathname, 'utf8'));
    }
    await tick();
    find('.level-btn[data-level="A1.1"]').click();
    await settle();
    find('#start-vocab-practice').click();
    await settle();
    find('input[name="vocab-answer"]').click();
    find('#vocab-submit-btn').click();
    await settle();
    find('#vocab-next-btn').click();
    find('#vocab-answer-input').value = 'Elle a dix-neuf ans.';
    find('#vocab-submit-btn').click();
    await settle();
    assert.equal(submitted[1].user_answer, 'Elle a dix-neuf ans.');
});
