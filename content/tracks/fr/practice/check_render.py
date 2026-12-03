"""Use the shared renderer with current French YAML;no database writes."""
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'ai-eng/practice/check_diagram_render.py'
spec=importlib.util.spec_from_file_location('shared_diagram_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
base=engine.lesson_data
def french_lessons(_):
    lessons=base(HERE.parent)
    for lesson in lessons:
        lesson['id']='fr/'+lesson['slug'];lesson['track_id']='fr';lesson['track_name']='Tiếng Pháp'
    return lessons
engine.lesson_data=french_lessons
if __name__=='__main__':engine.main()
