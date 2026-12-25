import unittest
import tempfile
from pathlib import Path
from app import create_app


class TaskAPITest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.config = {'TESTING': True, 'TASK_DATABASE': str(Path(self.temp.name) / 'test.sqlite3')}
        self.client = create_app(self.config).test_client()
        self.task = dict(title='Revision', subject='Physics', priority='High',
                         deadline='2027-01-20', minutes=30)

    def test_dashboard_and_assets(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/static/js/app.js').status_code, 200)

    def test_crud(self):
        self.assertEqual(self.client.get('/api/tasks').json, [])
        response = self.client.post('/api/tasks', json=self.task)
        self.assertEqual(response.status_code, 201)
        task = response.json
        path = '/api/tasks/' + task['id']
        self.assertFalse(task['completed'])
        self.assertEqual(len(self.client.get('/api/tasks').json), 1)
        updated = self.client.put(path, json={'title': 'Edited', 'completed': True}).json
        self.assertEqual(updated['title'], 'Edited')
        self.assertTrue(updated['completed'])
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get('/api/tasks').json, [])
        self.assertEqual(self.client.delete(path).status_code, 404)
        self.assertEqual(self.client.put(path, json={}).status_code, 404)

    def test_persistence_across_app_instances(self):
        task = self.client.post('/api/tasks', json=self.task).json
        path = '/api/tasks/' + task['id']
        second = create_app(self.config).test_client()
        self.assertEqual(second.get('/api/tasks').json[0]['title'], 'Revision')
        second.put(path, json={'title': 'Persisted', 'completed': True})
        third = create_app(self.config).test_client()
        saved = third.get('/api/tasks').json[0]
        self.assertEqual(saved['title'], 'Persisted')
        self.assertTrue(saved['completed'])
        third.delete(path)
        self.assertEqual(create_app(self.config).test_client().get('/api/tasks').json, [])

    def test_task_limits(self):
        for changes in [{'title': 'x' * 201}, {'minutes': 1441}, {'minutes': True}]:
            with self.subTest(changes=changes):
                self.assertEqual(self.client.post('/api/tasks', json={**self.task, **changes}).status_code, 400)

    def test_validation(self):
        for changes in [{'title': ' '}, {'priority': 'bad'}, {'deadline': '2027-02-30'},
                        {'minutes': -1}, {'completed': 'yes'}, {'subject': 'bad'}]:
            with self.subTest(changes=changes):
                self.assertEqual(self.client.post('/api/tasks', json={**self.task, **changes}).status_code, 400)
        self.assertEqual(self.client.post('/api/tasks', data='not json').status_code, 400)
        self.assertEqual(self.client.get('/api/tasks').json, [])

    def test_invalid_update_keeps_original(self):
        task = self.client.post('/api/tasks', json=self.task).json
        path = '/api/tasks/' + task['id']
        self.assertEqual(self.client.put(path, json={'title': ''}).status_code, 400)
        self.assertEqual(self.client.get('/api/tasks').json[0]['title'], 'Revision')


if __name__ == '__main__':
    unittest.main()
