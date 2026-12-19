/*
 * Level screen and level exams.
 *
 * Progress is by lesson, never by date: nothing here mentions deadlines or
 * streaks, any open level can be entered at any time, and any lesson of it can
 * be repeated. Locks and completion come from the server (/api/levels); the
 * page only draws them.
 */
(function () {
    'use strict';

    const API = (window.location && window.location.origin) || 'http://localhost:8000';
    let examView = null;
    let openingExam = false;
    let levelsRequest = 0;

    const STATUS_LABEL = {
        available: 'Open',
        in_progress: 'In progress',
        passed: 'Passed',
        locked: 'Locked',
        skipped: 'Earlier level'
    };

    function make(tag, props, ...children) {
        const node = document.createElement(tag);
        Object.entries(props || {}).forEach(([key, value]) => {
            if (key === 'text') {
                node.textContent = value;
            } else if (key === 'class') {
                node.className = value;
            } else {
                node.setAttribute(key, value);
            }
        });
        children.forEach((child) => {
            if (child !== null && child !== undefined) {
                node.append(child);
            }
        });
        return node;
    }

    async function request(url, options) {
        const response = await fetch(API + url, options);
        if (!response.ok) {
            let message = 'HTTP ' + response.status;
            try {
                const data = await response.json();
                const detail = data && data.detail;
                message = (detail && detail.message) || (typeof detail === 'string' ? detail : message);
            } catch (err) {
                /* not JSON */
            }
            throw new Error(message);
        }
        return response.json();
    }

    function setStatus(message, isError) {
        const node = document.getElementById('lvl-status');
        if (node) {
            node.textContent = message || '';
            node.classList.toggle('error', Boolean(isError));
        }
    }

    // First unfinished written day of the level, else its first written day.
    async function dayToOpen(code) {
        const data = await request('/api/levels/' + encodeURIComponent(code) + '/days');
        const written = (data.days || []).filter((day) => day.written);
        const next = written.find((day) => !day.completed) || written[0];
        return next ? next.day : null;
    }

    async function enter(level) {
        setStatus('');
        try {
            await request('/api/levels/' + encodeURIComponent(level.code) + '/start', { method: 'POST' });
            const day = await dayToOpen(level.code);
            if (!day) {
                setStatus('The lessons of ' + level.code + ' are not written yet.', true);
                await load();
                return;
            }
            const tab = document.querySelector('.tab-btn[data-tab="lessons"]');
            if (tab) {
                tab.click();
            }
            if (window.FrenchCurriculum) {
                window.FrenchCurriculum.openDay(day);
            }
        } catch (err) {
            setStatus(err.message, true);
        }
    }

    async function takeExam(level, trigger) {
        if (openingExam) {
            return;
        }
        const renderer = window.FrenchCurriculum;
        if (!renderer || !renderer.renderLevelExam) {
            setStatus('The exam screen could not be loaded. Reload the page and try again.', true);
            return;
        }
        const overview = document.getElementById('lvl-overview');
        const examHost = document.getElementById('lvl-exam');
        openingExam = true;
        trigger.disabled = true;
        setStatus('Loading the ' + level.code + ' exam…');
        try {
            const paper = await request('/api/levels/' + encodeURIComponent(level.code) + '/exam');
            if (!(paper.sections || []).some((section) => (section.items || []).length)) {
                throw new Error('This level exam has no questions yet.');
            }
            const back = make('button', { class: 'btn-secondary lvl-exam-back', type: 'button', text: 'Back to levels' });
            back.addEventListener('click', async () => {
                examView.stopMedia();
                examView = null;
                examHost.hidden = true;
                examHost.replaceChildren();
                overview.hidden = false;
                setStatus('');
                await load();
                overview.querySelector('h2').focus();
            });
            const view = renderer.renderLevelExam(paper, {
                onBusy: (busy) => { back.disabled = busy; },
                onRetake: (event) => takeExam(level, event.currentTarget),
                onComplete: (result) => {
                    load();
                    if (result.advanced_to) {
                        renderer.resume();
                    } else {
                        renderer.refreshProgress();
                    }
                }
            });
            if (examView) {
                examView.stopMedia();
            }
            examView = view;
            examHost.replaceChildren(back, view.element);
            overview.hidden = true;
            examHost.hidden = false;
            setStatus('');
            view.element.querySelector('h2').focus();
        } catch (err) {
            setStatus('Could not open the exam. ' + err.message, true);
        } finally {
            openingExam = false;
            trigger.disabled = false;
        }
    }

    function examBlock(level) {
        const exam = level.exam;
        const progress = level.progress;
        const note = make('div', { class: 'lvl-meta' });

        if (exam.passed_at) {
            note.textContent = 'Level exam passed ✔' +
                (exam.best_score !== null ? ' (best ' + Math.round(exam.best_score) + ')' : '');
            return note;
        }
        if (!level.fully_written) {
            note.textContent = 'Level exam: the lessons of this level are still being written (' +
                progress.written_days + '/' + progress.total_days + ').';
            return note;
        }
        if (!exam.eligible) {
            note.textContent = 'Level exam locked: ' + progress.completed_days + '/' + progress.total_days +
                ' lessons done, ' + exam.remaining_days + ' to go.';
            return note;
        }
        const wrapper = make('div', { class: 'lvl-actions' });
        const result = make('span', { class: 'lvl-meta', text: 'All lessons done — the level exam is ready.' });
        const button = make('button', {
            class: 'btn-primary', type: 'button', text: exam.attempts ? 'Retake the level exam' : 'Take the level exam'
        });
        button.addEventListener('click', () => takeExam(level, button));
        wrapper.append(button, result);
        return wrapper;
    }

    function card(level, currentCode) {
        const locked = level.status === 'locked';
        const progress = level.progress;
        const node = make('div', {
            class: 'lvl-card' + (locked ? ' locked' : '') + (level.code === currentCode ? ' current' : '')
        });

        node.append(make(
            'div',
            { class: 'lvl-head' },
            make('span', { class: 'lvl-code', text: level.code }),
            make('span', { class: 'lvl-badge ' + level.status, text: STATUS_LABEL[level.status] || level.status })
        ));
        node.append(make('div', { class: 'lvl-title', text: level.title }));
        if (level.note) {
            node.append(make('div', { class: 'lvl-meta', text: level.note }));
        }

        const bar = make('div', { class: 'lvl-bar' }, make('span'));
        bar.firstChild.style.width = Math.min(100, progress.percent) + '%';
        node.append(bar);
        node.append(make('div', {
            class: 'lvl-meta',
            text: progress.completed_days + ' / ' + progress.total_days + ' lessons · ' + progress.percent + '%'
        }));

        const actions = make('div', { class: 'lvl-actions' });
        if (locked) {
            actions.append(make('span', { class: 'lvl-meta', text: '🔒 Pass the ' + level.blocked_by + ' exam first.' }));
        } else {
            const label = level.status === 'in_progress' ? 'Continue'
                : (level.status === 'available' ? 'Start' : 'Review');
            const button = make('button', { class: 'btn-primary', type: 'button', text: label });
            button.addEventListener('click', () => enter(level));
            actions.append(button);
        }
        node.append(actions);
        node.append(examBlock(level));
        return node;
    }

    function render(data) {
        const host = document.getElementById('lvl-cards');
        if (!host) {
            return;
        }
        host.innerHTML = '';
        (data.levels || []).forEach((level) => host.append(card(level, data.current_level)));
    }

    async function load() {
        const id = ++levelsRequest;
        try {
            const data = await request('/api/levels');
            if (id === levelsRequest) {
                render(data);
            }
        } catch (err) {
            if (id === levelsRequest) {
                setStatus('Could not load the levels: ' + err.message, true);
            }
        }
    }

    function init() {
        if (!document.getElementById('lvl-cards')) {
            return;
        }
        const tab = document.querySelector('.tab-btn[data-tab="levels"]');
        if (tab) {
            tab.addEventListener('click', load);
        }
        document.querySelectorAll('.tab-btn:not([data-tab="levels"])').forEach((otherTab) => {
            otherTab.addEventListener('click', () => {
                if (examView) {
                    examView.stopMedia();
                }
            });
        });
        load();
    }

    window.FrenchLevels = { refresh: load };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
