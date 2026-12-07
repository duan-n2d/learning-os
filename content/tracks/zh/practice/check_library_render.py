"""Chinese adapter for the real-app Markdown renderer;no database writes."""
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'en/practice/check_library_render.py'
spec=importlib.util.spec_from_file_location('shared_library_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
engine.ROOT=HERE.parent
base=engine.article

def article(path):
    item=base(path);item['id']='zh/'+path.stem;item['track_id']='zh';item['track_name']='Tiếng Trung'
    return item

engine.article=article
if __name__=='__main__':engine.main()
