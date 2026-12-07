"""Render current Chinese lessons with the real app;API writes are intercepted."""
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'ai-eng/practice/check_diagram_render.py'
spec=importlib.util.spec_from_file_location('shared_diagram_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
base=engine.lesson_data

def chinese_lessons(_):
    lessons=base(HERE.parent)
    for lesson in lessons:
        lesson['id']='zh/'+lesson['slug'];lesson['track_id']='zh';lesson['track_name']='Tiếng Trung'
    return lessons

engine.lesson_data=chinese_lessons
if __name__=='__main__':engine.main()
