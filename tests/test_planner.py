import unittest
from datetime import date, timedelta
from app.planner import generate_schedule


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 1, 1)
        self.data = {'subjects': [
            {'name': 'Math', 'topics': ['Algebra', 'Geometry'], 'difficulty': 'Hard'},
            {'name': 'English', 'topics': ['Poetry'], 'difficulty': 'Easy'}],
            'hours_per_day': 2, 'exam_date': '2026-01-04'}

    def test_schedule(self):
        plan = generate_schedule(self.data, self.today)
        self.assertEqual(plan['mode'], 'mock')
        self.assertEqual(len(plan['days']), 3)
        self.assertEqual(plan['total_minutes'], 360)
        self.assertEqual(plan['days'][-1]['date'], '2026-01-03')
        sessions = [s for day in plan['days'] for s in day['sessions']]
        self.assertTrue(all(sum(s['minutes'] for s in day['sessions']) == 120 for day in plan['days']))
        self.assertGreater(sum(s['subject'] == 'Math' for s in sessions), sum(s['subject'] == 'English' for s in sessions))
        self.assertEqual({s['topic'] for s in sessions if s['subject'] == 'Math'}, {'Algebra', 'Geometry'})

    def test_invalid(self):
        for changes in ({'subjects': []}, {'hours_per_day': 0}, {'hours_per_day': 1.1},
                        {'exam_date': 'bad'}, {'exam_date': '2026-01-01'},
                        {'exam_date': '2027-01-01'}, {'subjects': [{'name': 'Math', 'topics': [], 'difficulty': 'Easy'}]},
                        {'subjects': [{'name': 'Math', 'topics': ['A'], 'difficulty': 'Unknown'}]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                generate_schedule({**self.data, **changes}, self.today)

    def test_half_hour(self):
        plan = generate_schedule({**self.data, 'hours_per_day': .5}, self.today)
        self.assertEqual(plan['total_minutes'], 90)
        self.assertEqual(len(plan['days'][0]['sessions']), 1)


class PlannerRouteTests(unittest.TestCase):
    def test_route(self):
        from app import create_app
        client = create_app().test_client()
        data = {'subjects': [{'name': 'Math', 'topics': ['Algebra'], 'difficulty': 'Hard'}],
                'hours_per_day': 1, 'exam_date': (date.today() + timedelta(days=2)).isoformat()}
        response = client.post('/api/planner', json=data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['days']), 2)
        self.assertEqual(client.post('/api/planner', json={}).status_code, 400)
        self.assertEqual(client.get('/').status_code, 200)
