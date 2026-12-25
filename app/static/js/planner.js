'use strict';
const plannerForm = document.querySelector('#planner-form');
const subjectInputs = document.querySelector('#subject-inputs');
const planStatus = document.querySelector('#plan-status');
const results = document.querySelector('#plan-results');
const generateButton = document.querySelector('#generate-plan');
const addSubjectButton = document.querySelector('#add-subject');

function addSubject() {
  if (subjectInputs.children.length >= 10) return;
  const group = document.createElement('fieldset');
  const legend = document.createElement('legend');
  legend.textContent = 'Subject details';
  group.append(legend);
  // Static markup only; user-provided values are never inserted as HTML.
  const fields = document.createElement('div');
  fields.innerHTML = `<label>Subject<input name="subject" required maxlength="80" placeholder="e.g. Biology"></label>
    <label>Topics (one per line)<textarea name="topics" required maxlength="2020" rows="3" placeholder="Cells\nGenetics"></textarea></label>
    <label>Difficulty<select name="difficulty"><option>Easy</option><option selected>Medium</option><option>Hard</option></select></label>`;
  group.append(fields);
  const remove = document.createElement('button');
  remove.type = 'button'; remove.className = 'secondary'; remove.textContent = 'Remove subject';
  remove.addEventListener('click', () => { group.remove(); addSubjectButton.disabled = false; });
  group.append(remove);
  subjectInputs.append(group);
  addSubjectButton.disabled = subjectInputs.children.length >= 10;
}
addSubjectButton.addEventListener('click', addSubject);
addSubject();

function showPlan(plan) {
  results.replaceChildren();
  const summary = document.createElement('p');
  summary.textContent = `Mock schedule: ${plan.days.length} days, ${plan.total_minutes / 60} study hours. Each session is 30 minutes.`;
  results.append(summary);
  for (const day of plan.days) {
    const heading = document.createElement('h3'); heading.textContent = day.date;
    const list = document.createElement('ul');
    for (const session of day.sessions) {
      const item = document.createElement('li');
      item.textContent = `${session.subject}: ${session.topic} (${session.difficulty}, ${session.minutes} min)`;
      list.append(item);
    }
    results.append(heading, list);
  }
}

plannerForm.addEventListener('submit', async event => {
  event.preventDefault();
  if (generateButton.disabled) return;
  const subjects = Array.from(subjectInputs.children, group => ({
    name: group.querySelector('[name="subject"]').value.trim(),
    topics: group.querySelector('[name="topics"]').value.split('\n').map(t => t.trim()).filter(Boolean),
    difficulty: group.querySelector('[name="difficulty"]').value
  }));
  if (!subjects.length) { planStatus.textContent = 'Add at least one subject.'; return; }
  const payload = { subjects, hours_per_day: Number(plannerForm.elements.hours.value), exam_date: plannerForm.elements.exam.value };
  generateButton.disabled = true;
  planStatus.textContent = 'Generating schedule…';
  results.replaceChildren();
  try {
    const response = await fetch('/api/planner', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Unable to generate schedule.');
    showPlan(data);
    planStatus.textContent = 'Schedule generated.';
  } catch (error) {
    planStatus.textContent = 'Planner error: ' + error.message;
  } finally { generateButton.disabled = false; }
});
