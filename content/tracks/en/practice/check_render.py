"""Reuse the shared browser audit engine for English step lessons."""
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'ai-eng/practice/check_diagram_render.py'
spec=importlib.util.spec_from_file_location('shared_diagram_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
load=engine.lesson_data

def english_lessons(_):
    lessons=load(HERE.parent)
    for lesson in lessons:
        lesson['id']='en/'+lesson['slug']
        lesson['track_id']='en';lesson['track_name']='IELTS 7.0+'
    return lessons

engine.lesson_data=english_lessons
if __name__=='__main__':engine.main()
