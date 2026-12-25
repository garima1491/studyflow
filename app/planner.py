"""Deterministic mock planner. No external AI service or secrets required."""
from datetime import date, timedelta
import math


def generate_schedule(data, today=None):
    today = today or date.today()
    if not isinstance(data, dict):
        raise ValueError('Expected a JSON object.')
    raw = data.get('subjects')
    if not isinstance(raw, list) or not 1 <= len(raw) <= 10:
        raise ValueError('Enter between 1 and 10 subjects.')
    subjects = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError('Each subject must be an object.')
        name, topics, level = item.get('name'), item.get('topics'), item.get('difficulty')
        if not isinstance(name, str) or not name.strip() or len(name) > 80:
            raise ValueError('Enter a subject name (up to 80 characters).')
        if not isinstance(topics, list) or not 1 <= len(topics) <= 20 or any(
            not isinstance(t, str) or not t.strip() or len(t) > 100 for t in topics
        ):
            raise ValueError('Enter 1–20 topics per subject (up to 100 characters each).')
        if level not in ('Easy', 'Medium', 'Hard'):
            raise ValueError('Choose Easy, Medium or Hard.')
        subjects.append((name.strip(), [t.strip() for t in topics], level))
    hours = data.get('hours_per_day')
    if type(hours) not in (int, float) or not 0.5 <= hours <= 12 or not math.isfinite(hours) or hours * 2 != int(hours * 2):
        raise ValueError('Study hours must be 0.5–12 in half-hour increments.')
    try:
        value = data.get('exam_date')
        exam = date.fromisoformat(value)
        if exam.isoformat() != value:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError('Enter a valid exam date.') from None
    days = (exam - today).days
    if not 1 <= days <= 90:
        raise ValueError('Choose an exam date 1–90 days from today.')

    # Weighted round-robin: harder subjects receive more half-hour blocks.
    # Rotate topics within each subject; do not schedule on the exam date.
    weights = {'Easy': 1, 'Medium': 2, 'Hard': 3}
    # Interleave subjects instead of placing all blocks of one subject together.
    rotation = [i for round_no in range(3) for i, (_, _, level) in enumerate(subjects)
                if weights[level] > round_no]
    counts = [0] * len(subjects)
    schedule = []
    cursor = 0
    for day in range(days):
        sessions = []
        for _ in range(int(hours * 2)):
            i = rotation[cursor % len(rotation)]
            name, topics, level = subjects[i]
            topic = topics[counts[i] % len(topics)]
            sessions.append({'subject': name, 'topic': topic, 'difficulty': level, 'minutes': 30})
            counts[i] += 1
            cursor += 1
        schedule.append({'date': (today + timedelta(days=day)).isoformat(), 'sessions': sessions})
    return {'mode': 'mock', 'days': schedule, 'total_minutes': days * int(hours * 60)}
