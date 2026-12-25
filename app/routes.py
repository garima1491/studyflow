from datetime import date
from uuid import uuid4
from flask import jsonify, render_template, request
from . import storage


def register_routes(app):

    def error(message, code=400):
        return jsonify(error=message), code

    def validate(data):
        if not isinstance(data, dict):
            raise ValueError('Expected a JSON object.')

        title = data.get('title')
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 200:
            raise ValueError('A task title of 1–200 characters is required.')

        subject = data.get('subject')
        priority = data.get('priority')

        # Allow users to enter their own subject
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError('Enter a valid subject.')

        subject = subject.strip()

        if len(subject) > 100:
            raise ValueError('Subject must be 100 characters or less.')

        if priority not in ('Low', 'Medium', 'High'):
            raise ValueError('Choose a valid priority.')

        deadline = data.get('deadline')
        try:
            if not isinstance(deadline, str) or date.fromisoformat(deadline).isoformat() != deadline:
                raise ValueError
        except ValueError:
            raise ValueError('Use a valid deadline in YYYY-MM-DD format.') from None

        minutes = data.get('minutes')
        if minutes is not None and (type(minutes) is not int or not 1 <= minutes <= 1440):
            raise ValueError('Minutes must be an integer from 1 to 1440.')

        completed = data.get('completed', False)
        if not isinstance(completed, bool):
            raise ValueError('Completed must be true or false.')

        return dict(
            title=title.strip(),
            subject=subject,
            priority=priority,
            deadline=deadline,
            minutes=minutes,
            completed=completed
        )

    @app.get('/')
    def dashboard():
        return render_template('index.html')

    @app.get('/api/tasks')
    def list_tasks():
        return jsonify(storage.list_tasks())

    @app.post('/api/tasks')
    def create_task():
        try:
            fields = validate(request.get_json(silent=True))
        except ValueError as exc:
            return error(str(exc))
        task = {**fields, 'id': str(uuid4())}
        storage.save_task(task)
        return jsonify(task), 201

    @app.put('/api/tasks/<task_id>')
    def update_task(task_id):
        task = storage.get_task(task_id)
        if task is None:
            return error('Task not found.', 404)

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error('Expected a JSON object.')

        try:
            fields = validate({**task, **data})
        except ValueError as exc:
            return error(str(exc))

        updated = {**fields, 'id': task_id}
        storage.save_task(updated)
        return jsonify(updated)

    @app.delete('/api/tasks/<task_id>')
    def delete_task(task_id):
        if not storage.delete_task(task_id):
            return error('Task not found.', 404)
        return '', 204
