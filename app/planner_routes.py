from flask import jsonify, request
from .planner import generate_schedule


def register_planner_routes(app):
    @app.post('/api/planner')
    def create_plan():
        try:
            plan = generate_schedule(request.get_json(silent=True))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(plan), 200
