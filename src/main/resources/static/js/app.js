'use strict';

/* ======================================================================
 * Academic ERP - Course Specialisation CRUD (use case 2.1) - front-end
 * Plain JavaScript, talks to the Spring Boot REST API under /api
 * ==================================================================== */

const state = { user: null, specs: [], current: null, editingId: null };
const $ = (selector) => document.querySelector(selector);

// ----------------------------------------------------------------- helpers
class ApiError extends Error {
  constructor(status, message, fieldErrors) {
    super(message);
    this.status = status;
    this.fieldErrors = fieldErrors || null;
  }
}

function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function csrfToken() {
  const match = document.cookie.match(/(?:^|;\s*)XSRF-TOKEN=([^;]*)/);
  return match ? decodeURIComponent(match[1]) : '';
}

function toast(message, type = 'success') {
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  el.textContent = message;
  $('#toast-box').appendChild(el);
  setTimeout(() => el.remove(), type === 'error' ? 6000 : 3500);
}

const isAdmin = () => state.user && state.user.role === 'ADMIN';

async function api(path, { method = 'GET', body } = {}) {
  const options = { method, credentials: 'same-origin', headers: { Accept: 'application/json' } };
  if (method !== 'GET') options.headers['X-XSRF-TOKEN'] = csrfToken();
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(path, options);
  } catch (e) {
    throw new ApiError(0, 'Cannot reach the server. Please check that the backend is running.');
  }

  if (response.status === 401) {
    showLogin();
    throw new ApiError(401, 'Your session has expired. Please sign in again.');
  }
  if (response.status === 204) return null;

  let data = null;
  try { data = await response.json(); } catch (e) { /* body may be empty */ }

  if (!response.ok) {
    throw new ApiError(response.status, (data && data.message) || ('Request failed (' + response.status + ')'),
      data && data.fieldErrors);
  }
  return data;
}

// ------------------------------------------------------------------- views
function showLogin() {
  $('#app-view').hidden = true;
  $('#login-view').hidden = false;
  $('#login-error').hidden = !new URLSearchParams(location.search).has('loginError');
}

function showApp() {
  $('#login-view').hidden = true;
  $('#app-view').hidden = false;

  const u = state.user;
  $('#user-name').textContent = u.name || u.email;
  $('#user-email').textContent = u.email;
  const badge = $('#role-badge');
  badge.textContent = u.role;
  badge.className = 'badge ' + u.role;
  const pic = $('#user-pic');
  if (u.pictureUrl) { pic.src = u.pictureUrl; pic.hidden = false; } else { pic.hidden = true; }

  $('#readonly-note').hidden = isAdmin();
  $('#add-btn').hidden = !isAdmin();
}

function showList() {
  state.current = null;
  $('#detail-view').hidden = true;
  $('#list-view').hidden = false;
  loadSpecialisations();
}

// ------------------------------------------------------- specialisation list
async function loadSpecialisations() {
  try {
    const q = $('#search').value.trim();
    state.specs = await api('/api/specialisations' + (q ? '?q=' + encodeURIComponent(q) : ''));
    renderSpecialisations();
  } catch (e) {
    if (e.status !== 401) toast(e.message, 'error');
  }
}

function renderSpecialisations() {
  const body = $('#spec-body');
  body.innerHTML = state.specs.map((s) => `
    <tr>
      <td><b>${esc(s.code)}</b></td>
      <td>${esc(s.name)}<div class="muted">${esc(s.description || '')}</div></td>
      <td>${esc(s.year)}</td>
      <td>${esc(s.creditsRequired)}</td>
      <td>${esc(s.courseCount)}</td>
      <td class="actions">
        <button class="btn small" data-action="view" data-id="${s.id}">View courses</button>
        ${isAdmin() ? `
          <button class="btn small" data-action="edit" data-id="${s.id}">Edit</button>
          <button class="btn small danger" data-action="delete" data-id="${s.id}">Delete</button>` : ''}
      </td>
    </tr>`).join('');
  $('#spec-empty').hidden = state.specs.length > 0;
}

$('#spec-body').addEventListener('click', (event) => {
  const btn = event.target.closest('button[data-action]');
  if (!btn) return;
  const id = Number(btn.dataset.id);
  const spec = state.specs.find((s) => s.id === id);
  if (btn.dataset.action === 'view') openDetail(id);
  if (btn.dataset.action === 'edit') openDialog(spec);
  if (btn.dataset.action === 'delete') deleteSpecialisation(spec);
});

let searchTimer;
$('#search').addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadSpecialisations, 300);
});

// ------------------------------------------------------------ create / edit
const dialog = $('#spec-dialog');
const form = $('#spec-form');

function clearErrors() {
  form.querySelectorAll('.field-error').forEach((el) => { el.textContent = ''; });
  form.querySelectorAll('label').forEach((el) => el.classList.remove('has-error'));
  $('#form-error').hidden = true;
}

function showFieldErrors(errors) {
  Object.entries(errors).forEach(([field, message]) => {
    const span = form.querySelector(`.field-error[data-for="${field}"]`);
    if (span) {
      span.textContent = message;
      span.closest('label').classList.add('has-error');
    }
  });
}

function openDialog(spec) {
  clearErrors();
  form.reset();
  state.editingId = spec ? spec.id : null;
  $('#dialog-title').textContent = spec ? 'Edit specialisation' : 'New specialisation';
  if (spec) {
    form.code.value = spec.code;
    form.name.value = spec.name;
    form.description.value = spec.description || '';
    form.year.value = spec.year;
    form.creditsRequired.value = spec.creditsRequired;
  } else {
    form.creditsRequired.value = 20;
  }
  dialog.showModal();
}

function clientValidate(data) {
  const errors = {};
  if (!/^[A-Za-z0-9_-]{2,20}$/.test(data.code)) errors.code = "Code is required: 2-20 characters, letters, digits, '-' or '_' only";
  if (!data.name) errors.name = 'Name is required';
  else if (data.name.length > 100) errors.name = 'Name must be at most 100 characters';
  if (data.description && data.description.length > 1000) errors.description = 'Description must be at most 1000 characters';
  if (!Number.isInteger(data.year) || data.year < 1 || data.year > 5) errors.year = 'Year must be between 1 and 5';
  if (!Number.isInteger(data.creditsRequired) || data.creditsRequired < 1 || data.creditsRequired > 200) {
    errors.creditsRequired = 'Credits required must be between 1 and 200';
  }
  return errors;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  clearErrors();

  const data = {
    code: form.code.value.trim(),
    name: form.name.value.trim(),
    description: form.description.value.trim(),
    year: form.year.value === '' ? null : Number(form.year.value),
    creditsRequired: form.creditsRequired.value === '' ? null : Number(form.creditsRequired.value),
  };

  const errors = clientValidate(data);
  if (Object.keys(errors).length) { showFieldErrors(errors); return; }

  const saveBtn = $('#save-btn');
  saveBtn.disabled = true;
  try {
    const editing = state.editingId !== null;
    await api(editing ? '/api/specialisations/' + state.editingId : '/api/specialisations',
      { method: editing ? 'PUT' : 'POST', body: data });
    dialog.close();
    toast(editing ? 'Specialisation updated' : 'Specialisation created');
    if (state.current && editing) await openDetail(state.current.id); else await loadSpecialisations();
  } catch (e) {
    if (e.fieldErrors) showFieldErrors(e.fieldErrors);
    const box = $('#form-error');
    box.textContent = e.message;
    box.hidden = false;
  } finally {
    saveBtn.disabled = false;
  }
});

$('#cancel-btn').addEventListener('click', () => dialog.close());
$('#add-btn').addEventListener('click', () => openDialog(null));

// ------------------------------------------------------------------- delete
async function deleteSpecialisation(spec) {
  if (!spec) return;
  if (!confirm(`Delete specialisation "${spec.name}" (${spec.code})? This cannot be undone.`)) return;
  try {
    await api('/api/specialisations/' + spec.id, { method: 'DELETE' });
    toast('Specialisation deleted');
    if (state.current) showList(); else loadSpecialisations();
  } catch (e) {
    toast(e.message, 'error');
  }
}

// ------------------------------------------------------------------- detail
async function openDetail(id) {
  try {
    const spec = await api('/api/specialisations/' + id);
    const courses = await api(`/api/specialisations/${id}/courses`);
    state.current = spec;
    $('#list-view').hidden = true;
    $('#detail-view').hidden = false;
    renderDetail(spec, courses);
    if (isAdmin()) await loadAvailableCourses(id);
  } catch (e) {
    toast(e.message, 'error');
    if (e.status === 404) showList();
  }
}

function renderDetail(spec, courses) {
  const totalCredits = courses.reduce((sum, c) => sum + c.credits, 0);
  const enough = totalCredits >= spec.creditsRequired;

  $('#detail-card').innerHTML = `
    <h2>${esc(spec.name)} <span class="muted">(${esc(spec.code)})</span></h2>
    <div class="muted">${esc(spec.description || 'No description')}</div>
    <div class="meta">
      <div><b>Year</b>${esc(spec.year)}</div>
      <div><b>Credits required</b>${esc(spec.creditsRequired)}</div>
      <div><b>Courses</b>${courses.length}</div>
      <div><b>Credits offered</b><span class="${enough ? 'progress-ok' : 'progress-low'}">${totalCredits}</span></div>
    </div>
    ${isAdmin() ? `<div style="margin-top:14px">
        <button class="btn small" id="detail-edit">Edit</button>
        <button class="btn small danger" id="detail-delete">Delete</button></div>` : ''}`;

  if (isAdmin()) {
    $('#detail-edit').onclick = () => openDialog(spec);
    $('#detail-delete').onclick = () => deleteSpecialisation(spec);
  }

  $('#course-body').innerHTML = courses.map((c) => `
    <tr>
      <td><b>${esc(c.courseCode)}</b></td>
      <td>${esc(c.name)}</td>
      <td>${esc(c.faculty)}</td>
      <td>${esc(c.year)}</td>
      <td>${esc(c.term)}</td>
      <td>${esc(c.credits)}</td>
      <td>${esc(c.capacity)}</td>
      ${isAdmin() ? `<td class="actions"><button class="btn small danger" data-course="${c.id}">Remove</button></td>` : ''}
    </tr>`).join('');
  $('#course-empty').hidden = courses.length > 0;
  $('#remove-col').hidden = !isAdmin();
  $('#add-course-box').hidden = !isAdmin();
}

async function loadAvailableCourses(id) {
  const select = $('#course-select');
  try {
    const available = await api(`/api/specialisations/${id}/available-courses`);
    select.innerHTML = '<option value="">-- select a course to add --</option>' +
      available.map((c) => `<option value="${c.id}">${esc(c.courseCode)} - ${esc(c.name)} (${esc(c.credits)} cr)</option>`).join('');
  } catch (e) {
    toast(e.message, 'error');
  }
}

$('#add-course-btn').addEventListener('click', async () => {
  const courseId = Number($('#course-select').value);
  if (!courseId) { toast('Please select a course first', 'error'); return; }
  try {
    await api(`/api/specialisations/${state.current.id}/courses`, { method: 'POST', body: { courseId } });
    toast('Course added to specialisation');
    await openDetail(state.current.id);
  } catch (e) {
    toast(e.message, 'error');
    if (state.current) await openDetail(state.current.id); // refresh the lists, data may have changed
  }
});

$('#course-body').addEventListener('click', async (event) => {
  const btn = event.target.closest('button[data-course]');
  if (!btn) return;
  if (!confirm('Remove this course from the specialisation?')) return;
  try {
    await api(`/api/specialisations/${state.current.id}/courses/${btn.dataset.course}`, { method: 'DELETE' });
    toast('Course removed');
    await openDetail(state.current.id);
  } catch (e) {
    toast(e.message, 'error');
  }
});

$('#back-btn').addEventListener('click', showList);

$('#logout-btn').addEventListener('click', async () => {
  try { await fetch('/logout', { method: 'POST', credentials: 'same-origin', headers: { 'X-XSRF-TOKEN': csrfToken() } }); }
  finally { location.href = '/'; }
});

// -------------------------------------------------------------------- start
(async function init() {
  try {
    state.user = await api('/api/me');
    showApp();
    await loadSpecialisations();
  } catch (e) {
    if (e.status !== 401) {
      showLogin();
      toast(e.message, 'error');
    }
  }
})();
