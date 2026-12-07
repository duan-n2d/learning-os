"""Audit existing Databricks SVG lessons through React with intercepted source fixtures."""
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'ai-eng/practice/check_diagram_render.py'
spec=importlib.util.spec_from_file_location('shared_databricks_diagram_audit',helper)
engine=importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
base=engine.lesson_data

def lessons(_):
    result=base(HERE.parent)
    for lesson in result:
        lesson['id']='databricks-de/'+lesson['slug']
        lesson['track_id']='databricks-de'
        lesson['track_name']='Databricks Data Engineer Professional'
    return result

engine.lesson_data=lessons
if __name__=='__main__':engine.main()
