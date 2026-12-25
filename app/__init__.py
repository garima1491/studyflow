from flask import Flask
from pathlib import Path
import os


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(TASK_DATABASE=str(Path(app.instance_path) / "studyflow.sqlite3"))
    if config:
        app.config.update(config)
    from .storage import initialize
    with app.app_context():
        initialize()
    from .routes import register_routes
    register_routes(app)
    from .planner_routes import register_planner_routes
    register_planner_routes(app)
    return app
