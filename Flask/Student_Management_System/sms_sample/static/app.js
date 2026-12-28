const api = document.body.dataset.api;
const $ = id => document.getElementById(id);
const loading = on => $('loader').classList.toggle('show', on);

// Small popup message
function toast(text) {
    $('toast').textContent = text;
    $('toast').classList.add('show');
    setTimeout(() => $('toast').classList.remove('show'), 2500);
}

// One function for all API calls, with the spinner
async function call(path = '', method = 'GET', body) {
    loading(true);
    try {
        const response = await fetch(api + path, {
            method, headers: { 'Content-Type': 'application/json' }, body: body && JSON.stringify(body)
        });
        if (!response.ok) throw new Error('Request failed. Check the values.');
        return await response.json();
    } catch (error) {
        toast(error instanceof TypeError ? 'Cannot connect. Is server.py running?' : error.message);
        return null;
    } finally {
        loading(false);
    }
}

async function getStudents() {
    const result = await call();
    return result ? result.data || result : [];  // MySQL sends data, list version sends an array
}

// Round badge with initials; the colour stays the same for each department
function badge(parent, student) {
    const initials = student.name.trim().split(/\s+/).slice(0, 2).map(w => w[0]).join('').toUpperCase();
    const element = make(parent, 'span', initials);
    element.className = 'badge';
    element.setAttribute('aria-hidden', 'true');
    element.style.setProperty('--hue', [...student.department].reduce((n, c) => (n * 31 + c.charCodeAt(0)) % 360, 0));
}

// Framer Motion style animation
function reveal(selector) {
    const items = document.querySelectorAll(selector);
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (window.Motion && items.length && !calm) {
        Motion.animate(items, { opacity: [0, 1], y: [12, 0] }, { delay: Motion.stagger(0.05), duration: 0.3 });
    }
}

// Adds an element with safe text (no HTML injection)
function make(parent, tag, text = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    parent.appendChild(element);
    return element;
}

const countBy = (list, key) => list.reduce((map, s) => map.set(s[key], (map.get(s[key]) || 0) + 1), new Map());

async function dashboard() {
    const list = await getStudents();
    $('total').textContent = list.length;
    $('courses').textContent = countBy(list, 'course').size;
    $('departments').textContent = countBy(list, 'department').size;
    $('age').textContent = list.length ? Math.round(list.reduce((sum, s) => sum + s.age, 0) / list.length) : 0;
    list.slice(-5).reverse().forEach(s => {
        const item = make($('recent'), 'li');
        badge(item, s);
        make(item, 'span', `${s.name}, ${s.course}`);
    });
    if (!list.length) make($('recent'), 'li', 'No students yet. Use the Add student tab.');
}

async function studentsPage() {
    let list = await getStudents();
    let shown = [];
    const columns = ['id', 'name', 'course', 'department', 'gender', 'age'];
    $('search').value = new URLSearchParams(location.search).get('q') || '';
    function draw() {
        const text = $('search').value.toLowerCase();
        const gender = $('gender').value;
        shown = list.filter(s => (!gender || s.gender === gender) &&
            columns.slice(0, 4).some(k => String(s[k]).toLowerCase().includes(text)));
        const by = $('sort').value || 'id';
        shown.sort((a, b) => String(a[by]).localeCompare(String(b[by]), undefined, { numeric: true }));
        $('rows').innerHTML = '';
        shown.forEach(s => {
            const row = make($('rows'), 'tr');
            columns.forEach(k => {
                const cell = make(row, 'td', k === 'name' ? '' : s[k]);
                cell.dataset.label = k;
                if (k !== 'name') return;
                const who = make(cell, 'span');
                who.className = 'who';
                badge(who, s);
                make(who, 'span', s.name);
            });
            const actions = make(row, 'td');
            const view = make(actions, 'button', 'View');
            view.onclick = () => {
                $('details').innerHTML = '';
                const head = make($('details'), 'div');
                head.className = 'id-head';
                badge(head, s);
                make(head, 'h2', s.name);
                const facts = make($('details'), 'dl');
                columns.filter(k => k !== 'name').forEach(k => {
                    make(facts, 'dt', k === 'id' ? 'ID' : k[0].toUpperCase() + k.slice(1));
                    make(facts, 'dd', s[k]);
                });
                $('profile').showModal();
            };
            const edit = make(actions, 'button');
            edit.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16zM13 7l4 4"/></svg>';
            edit.title = 'Edit';
            edit.setAttribute('aria-label', `Edit ${s.name}`);
            edit.onclick = () => location.href = `/add?id=${s.id}`;
            const remove = make(actions, 'button');
            remove.innerHTML = '<svg viewBox="0 0 24 24"><path d="M3 6h18M8 6V3h8v3M6 6l1 15h10l1-15"/></svg>';
            remove.title = 'Delete';
            remove.setAttribute('aria-label', `Delete ${s.name}`);
            remove.className = 'danger';
            remove.onclick = async () => {
                if (!confirm(`Delete ${s.name}?`)) return;
                const result = await call(`/${s.id}`, 'DELETE');
                if (!result) return;
                list = list.filter(x => x.id !== s.id);
                draw();
                toast(result.message);
            };
        });
        if (!shown.length) make(make($('rows'), 'tr'), 'td', 'No students found').colSpan = 7;
    }
    $('search').oninput = $('gender').onchange = $('sort').onchange = draw;
    // Download the visible students as a spreadsheet file
    $('export').onclick = () => {
        const clean = v => '"' + String(v).replace(/^[=+\-@]/, "'$&").replace(/"/g, '""') + '"';
        const csv = [columns, ...shown.map(s => columns.map(k => s[k]))].map(r => r.map(clean).join(',')).join('\n');
        const link = document.createElement('a');
        link.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
        link.download = 'students.csv';
        link.click();
    };
    draw();
    reveal('#rows tr');
}

// Same form for adding and editing
async function formPage() {
    const form = $('studentForm');
    const id = new URLSearchParams(location.search).get('id');
    if (id) {
        $('formTitle').textContent = 'Edit student';
        const student = await call(`/${id}`);
        if (!student) return;
        ['name', 'course', 'department', 'gender', 'age'].forEach(k => form.elements[k].value = student[k]);
    }
    form.onsubmit = async event => {
        event.preventDefault();
        const data = Object.fromEntries(new FormData(form));
        data.age = Number(data.age);
        const result = await call(id ? `/${id}` : '', id ? 'PUT' : 'POST', data);
        if (!result) return;
        toast(result.message);
        if (id) setTimeout(() => location.href = '/students', 900);
        else form.reset();
    };
}

async function departments() {
    const list = await getStudents();
    [['byDepartment', 'department'], ['byCourse', 'course']].forEach(([box, key]) => {
        const counts = countBy(list, key);
        const largest = Math.max(...counts.values());
        counts.forEach((count, name) => {
            const row = make($(box), 'a');
            row.className = 'group';
            row.href = `/students?q=${encodeURIComponent(name)}`;
            make(row, 'span', name);
            make(row, 'strong', count);
            make(row, 'i').style.setProperty('--share', `${count / largest * 100}%`);
        });
        if (!list.length) make($(box), 'p', 'No data yet.');
    });
}

async function attendance() {
    const list = await getStudents();
    const now = new Date();
    $('date').value = new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
    let present = new Set();
    const meter = document.createElement('div');
    meter.className = 'meter';
    $('summary').after(meter);
    const fill = make(meter, 'i');
    const key = () => 'attendance-' + $('date').value;
    const person = s => `${s.id}-${s.name}`;
    const save = () => {
        localStorage.setItem(key(), JSON.stringify([...present]));
        const here = list.filter(s => present.has(person(s))).length;
        $('summary').textContent = `Present: ${here} of ${list.length}`;
        fill.style.width = `${list.length ? here / list.length * 100 : 0}%`;
    };
    function draw() {
        present = new Set(JSON.parse(localStorage.getItem(key()) || '[]'));
        $('list').innerHTML = '';
        list.forEach(s => {
            const label = make($('list'), 'label');
            label.className = 'check';
            const box = make(label, 'input');
            box.type = 'checkbox';
            box.checked = present.has(person(s));
            box.onchange = () => {
                box.checked ? present.add(person(s)) : present.delete(person(s));
                save();
            };
            make(label, 'span', `${s.name} (${s.course})`);
        });
        if (!list.length) make($('list'), 'p', 'Add students first.');
        save();
    }
    $('date').onchange = draw;
    $('all').onclick = () => {
        list.forEach(s => present.add(person(s)));
        save();
        draw();
    };
    draw();
}

// Dark mode, remembered in the browser
document.body.classList.toggle('dark', localStorage.getItem('dark') === 'yes');
$('theme').onclick = () => localStorage.setItem('dark', document.body.classList.toggle('dark') ? 'yes' : 'no');

reveal('.pop');
if ($('total')) dashboard();
if ($('rows')) studentsPage();
if ($('studentForm')) formPage();
if ($('byDepartment')) departments();
if ($('list')) attendance();

// Spinner while moving to another page
document.querySelectorAll('header a, a.btn').forEach(a => a.addEventListener('click', e => e.ctrlKey || e.metaKey || e.shiftKey || loading(true)));
window.addEventListener('pageshow', e => e.persisted && loading(false));

// Keep the current tab visible on narrow screens
const tab = document.querySelector('nav [aria-current]');
if (tab) tab.parentElement.scrollLeft = tab.offsetLeft - 16;
