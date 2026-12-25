import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app


class DeploymentConfigTest(unittest.TestCase):
    def test_environment_database_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / 'data' / 'tasks.sqlite3')
            with patch.dict(os.environ, {'STUDYFLOW_DATABASE': path}):
                app = create_app({'TESTING': True})
                self.assertEqual(app.config['TASK_DATABASE'], path)
                self.assertTrue(Path(path).is_file())
                self.assertEqual(app.test_client().get('/').status_code, 200)

    def test_explicit_config_overrides_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / 'test.sqlite3')
            with patch.dict(os.environ, {'STUDYFLOW_DATABASE': str(Path(tmp) / 'other.sqlite3')}):
                app = create_app({'TESTING': True, 'TASK_DATABASE': path})
                self.assertEqual(app.config['TASK_DATABASE'], path)
                self.assertTrue(Path(path).exists())
                self.assertFalse((Path(tmp) / 'other.sqlite3').exists())
