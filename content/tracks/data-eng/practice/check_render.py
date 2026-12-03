"""Reuse the existing diagram audit engine against this track's current YAML.

Run with --only b1-commit-boundary,b1-join-fanout for the B1 change, or omit --only
when auditing every lesson. Needs the Python dependencies documented in README.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
helper = HERE.parents[1] / 'ai-eng/practice/check_diagram_render.py'
spec = importlib.util.spec_from_file_location('shared_diagram_audit', helper)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
load = engine.lesson_data


def data_lessons(_):
    lessons = load(HERE.parent)
    for lesson in lessons:
        lesson['id'] = 'data-eng/' + lesson['slug']
        lesson['track_id'] = 'data-eng'
        lesson['track_name'] = 'Data Engineering'
    return lessons


engine.lesson_data = data_lessons
if __name__ == '__main__':
    engine.main()
