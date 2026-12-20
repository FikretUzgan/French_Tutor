// Optional offline DOM regression test. See README for the jsdom setup.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const { JSDOM } = require('jsdom');

test('setup, resume, checklist, pending exam, retake and advancement', async (t) => {
    const dom = new JSDOM(fs.readFileSync('templates/index.html', 'utf8'), {
        url: 'http://localhost:8000/', runScripts: 'outside-only'
    });
    const { window } = dom;
    t.after(() => window.close());
    window.HTMLElement.prototype.scrollIntoView = () => {};
    const find = selector => window.document.querySelector(selector);
    const tick = () => new Promise(resolve => setImmediate(resolve));
    async function click(selector) {
        const element = find(selector);
        assert.ok(element && !element.disabled, selector);
        element.click();
        await tick();
    }

    let day = 1;
    let attempt = 1;
    const submissions = [];
    const errors = [];
    window.addEventListener('error', event => errors.push(event.message));
    window.fetch = async (url, options) => {
        const path = new URL(url).pathname;
        const level = {
            code: 'A1.1', status: 'in_progress', fully_written: true,
            progress: { completed_days: 50, total_days: 50, percent: 100 },
            exam: { eligible: true }
        };
        const task = { id: 'practice-' + day, type: 'fill_blank', prompt: 'Bonjour' };
        const routes = {
            '/api/mode': { mode: 'production' },
            '/api/health': { status: 'ok' },
            '/api/levels': { levels: [level], current_level: level.code },
            '/api/curriculum/weeks': { weeks: [{ week: 1 }], focus: { day } },
            '/api/curriculum/week/1': { week: 1, days_detail: [{ day }] },
            ['/api/curriculum/day/' + day]: {
                day, week: 1, sections: [{ name: 'PRACTICE', data: [
                    task, { id: 'saved', type: 'translate' }, { id: 'tf', type: 'true_false' }
                ] }],
                progress: { practice_total: 3, practice_attempted: 1, missing_item_ids: [task.id, 'tf'],
                    next_practice_item: task.id, speaking: 'not_required' }
            },
            '/api/levels/A1.1/exam': {
                code: level.code, attempt, format: 'Test', total_points: 100,
                sections: [{ code: 'PE', points: 100, items: [
                    { id: 'essay-' + attempt, type: 'write_free', prompt: 'Présentez-vous.' }
                ] }]
            }
        };
        if (path === '/api/curriculum/check') {
            return Response.json({ correct: false, attempt_id: 12 });
        }
        if (path === '/api/setup/first-time') {
            day = 2;
            return Response.json({ status: 'success', starting_level: level.code });
        }
        if (path === '/api/levels/A1.1/exam/submit') {
            submissions.push(JSON.parse(options.body));
            const completed = submissions.length > 1;
            const passed = submissions.length === 3;
            if (completed) attempt++;
            return Response.json({
                completed, passed, sections: [], earned_points: passed ? 90 : 0,
                total_points: 100, next_level: passed ? 'A1.2' : null
            });
        }
        if (!routes[path]) errors.push(path);
        return Response.json(routes[path] || {});
    };

    for (const script of window.document.querySelectorAll('script[src]')) {
        window.eval(fs.readFileSync('.' + new URL(script.src).pathname, 'utf8'));
    }
    await tick();
    await click('.level-btn[data-level="A1.1"]');
    assert.ok(find('#lessons-tab.active'));
    await click('.cur-day-progress-list button');
    assert.equal(window.document.activeElement.dataset.itemId, 'practice-2');
    assert.ok(find('[data-item-id="practice-2"] .cur-missing input'));
    assert.equal(find('[data-item-id="saved"] .cur-missing'), null);
    await click('[data-item-id="tf"] .cur-option');
    assert.ok(find('[data-item-id="tf"] .cur-missing .selected'));
    await click('[data-item-id="tf"] .cur-actions .btn-primary');
    assert.equal(find('[data-item-id="tf"] .cur-missing'), null);
    assert.ok(find('[data-item-id="practice-2"] .cur-missing'));
    await click('[data-tab="levels"]');
    await click('#lvl-cards .lvl-actions:last-child button');
    const submit = '#lvl-exam .cur-actions .btn-primary';
    find('#lvl-exam textarea').value = 'Bonjour';
    await click(submit);
    assert.ok(find('#lvl-exam .cur-verdict.pending'));
    await click(submit);
    assert.deepEqual(submissions[0], { attempt: 1, answers: { 'essay-1': 'Bonjour' } });
    assert.deepEqual(submissions[1], submissions[0]);
    assert.ok(find('#lvl-exam .cur-verdict.fail'));
    await click(submit);
    find('#lvl-exam textarea').value = 'Bonjour à tous';
    await click(submit);
    assert.equal(submissions[2].attempt, 2);
    assert.match(find('#lvl-exam .cur-verdict.pass').textContent, /A1.2/);
    await click('#lvl-exam .lvl-exam-back');
    assert.equal(find('#lvl-overview').hidden, false);
    assert.deepEqual(errors, []);
});
