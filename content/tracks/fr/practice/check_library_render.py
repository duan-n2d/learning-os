"""Thin French adapter for the shared real-app Markdown renderer."""
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'en/practice/check_library_render.py'
spec=importlib.util.spec_from_file_location('shared_library_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
engine.ROOT=HERE.parent
base=engine.article
def article(path):
    item=base(path);item['id']='fr/'+path.stem;item['track_id']='fr';item['track_name']='Tiếng Pháp'
    return item
engine.article=article
if __name__=='__main__':engine.main()
