'use strict';

const form = document.querySelector('.task-form');
const list = document.querySelector('#task-list');
const deadlineList = document.querySelector('#deadline-list');
const status = document.querySelector('#status');
let editingId = null;
let tasks = [];
let busy = false;

// All task data now comes from Flask, not localStorage.
async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers }
  });
  if (response.status === 204) return null;
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed.');
  return data;
}

async function runAction(action) {
  if (busy) return;
  busy = true;
  document.querySelector('#save-task').disabled = true;
  try {
    await action();
  } catch (error) {
    status.textContent = 'Request failed: ' + error.message;
  } finally {
    busy = false;
    document.querySelector('#save-task').disabled = false;
  }
}

async function refresh(message) {
  tasks = await api('/api/tasks');
  render();
  if (message) status.textContent = message;
}

function formatDate(date) {
  // Parse as a local date, not UTC, so the displayed day does not shift.
  const [year, month, day] = date.split('-').map(Number);
  return new Date(year, month - 1, day).toLocaleDateString(undefined,
    { year: 'numeric', month: 'short', day: 'numeric' });
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function action(label, actionName, id) {
  const button = element('button', 'secondary', label);
  button.type = 'button';
  button.dataset.action = actionName;
  button.dataset.id = id;
  return button;
}

function render() {
  list.replaceChildren();
  deadlineList.replaceChildren();
  if (!tasks.length) list.append(element('p', 'muted', 'No tasks yet. Add your first task below.'));
  tasks.forEach(task => {
    const card = element('article', 'task' + (task.completed ? ' completed' : ''));
    const top = element('div', 'task-top');
    top.append(element('span', 'subject', task.subject),
      element('span', 'priority ' + task.priority.toLowerCase(), task.priority));
    card.append(top, element('h3', '', task.title));
    card.append(element('p', '', 'Due ' + formatDate(task.deadline) +
      (task.minutes ? ' · ' + task.minutes + ' min' : '')));
    if (task.completed) card.append(element('p', 'completion-label', 'Completed'));
    const actions = element('div', 'task-actions');
    actions.append(action(task.completed ? 'Mark pending' : 'Mark completed', 'toggle', task.id),
      action('Edit', 'edit', task.id), action('Delete', 'delete', task.id));
    card.append(actions);
    list.append(card);
  });
  const pending = tasks.filter(task => !task.completed);
  const completed = tasks.length - pending.length;
  const percent = tasks.length ? Math.round(completed / tasks.length * 100) : 0;
  document.querySelector('#total-count').textContent = tasks.length;
  document.querySelector('#completed-count').textContent = completed;
  document.querySelector('#pending-count').textContent = pending.length;
  document.querySelector('#completion-count').textContent = percent + '%';
  document.querySelector('#progress-text').textContent = completed + ' of ' + tasks.length + ' tasks completed';
  const bar = document.querySelector('#progress-bar');
  bar.value = percent;
  bar.textContent = percent + '%';
  document.querySelector('#progress-caption').textContent = percent + '% complete';
  if (!pending.length) deadlineList.append(element('li', 'muted', 'No pending deadlines.'));
  pending.sort((a, b) => a.deadline.localeCompare(b.deadline)).forEach(task => {
    const item = element('li');
    item.append(element('span', 'date', formatDate(task.deadline)), element('span', '', task.title));
    deadlineList.append(item);
  });
}

function resetForm() {
  editingId = null;
  form.reset();
  document.querySelector('#form-heading').textContent = 'Add a task';
  document.querySelector('#save-task').textContent = 'Save task';
  document.querySelector('#cancel-edit').hidden = true;
}

form.addEventListener('submit', event => {
  event.preventDefault();
  const data = new FormData(form);
  const title = String(data.get('title')).trim();
  if (!title) {
    form.elements.title.setCustomValidity('Enter a task title.');
    form.elements.title.reportValidity();
    return;
  }
  const fields = { title, subject: data.get('subject'), priority: data.get('priority'),
    deadline: data.get('deadline'), minutes: data.get('minutes') ? Number(data.get('minutes')) : null };
  const id = editingId;
  runAction(async () => {
    await api(id === null ? '/api/tasks' : '/api/tasks/' + encodeURIComponent(id), {
      method: id === null ? 'POST' : 'PUT', body: JSON.stringify(fields)
    });
    resetForm();
    await refresh(id === null ? 'Task added.' : 'Task updated.');
  });
});
form.elements.title.addEventListener('input', () => form.elements.title.setCustomValidity(''));
document.querySelector('#cancel-edit').addEventListener('click', () => {
  if (busy) return;
  resetForm();
  status.textContent = 'Edit cancelled.';
});

list.addEventListener('click', event => {
  const button = event.target.closest('button[data-action]');
  if (busy || !button || !list.contains(button)) return;
  const task = tasks.find(item => item.id === button.dataset.id);
  if (!task) return;
  const path = '/api/tasks/' + encodeURIComponent(task.id);
  if (button.dataset.action === 'toggle') {
    runAction(async () => {
      await api(path, { method: 'PUT', body: JSON.stringify({ completed: !task.completed }) });
      await refresh(task.completed ? 'Task marked pending.' : 'Task completed.');
    });
  } else if (button.dataset.action === 'delete') {
    if (!confirm('Delete this task?')) return;
    runAction(async () => {
      await api(path, { method: 'DELETE' });
      if (editingId === task.id) resetForm();
      await refresh('Task deleted.');
    });
  } else if (button.dataset.action === 'edit') {
    editingId = task.id;
    for (const field of ['title', 'subject', 'priority', 'deadline', 'minutes']) {
      form.elements[field].value = task[field] ?? '';
    }
    form.elements.title.setCustomValidity('');
    document.querySelector('#form-heading').textContent = 'Edit task';
    document.querySelector('#save-task').textContent = 'Save changes';
    document.querySelector('#cancel-edit').hidden = false;
    document.querySelector('#add-task').scrollIntoView({ behavior: 'smooth' });
    form.elements.title.focus();
  }
});
runAction(() => refresh('Connected to Flask.'));
