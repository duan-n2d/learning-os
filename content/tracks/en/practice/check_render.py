"""Reuse the shared browser audit engine for English step lessons."""
import importlib.util
from pathlib import Path
from playwright.sync_api import BrowserContext

HERE=Path(__file__).resolve().parent
helper=HERE.parents[1]/'ai-eng/practice/check_diagram_render.py'
spec=importlib.util.spec_from_file_location('shared_diagram_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
load=engine.lesson_data

# The shared fixture predates the related-content panel and returns an array for
# every unknown API route. The current panel requires this response shape.
_route=BrowserContext.route
def route_with_learning_content(self, pattern, handler, *args, **kwargs):
    if pattern == '**/api/**':
        def fixture(route):
            path=route.request.url.split('/api',1)[1].split('?',1)[0]
            if path == '/learning/content':
                route.fulfill(status=200,content_type='application/json',body='{"concepts":[],"resources":[]}')
            else:
                handler(route)
        return _route(self,pattern,fixture,*args,**kwargs)
    return _route(self,pattern,handler,*args,**kwargs)
BrowserContext.route=route_with_learning_content

def english_lessons(_):
    lessons=load(HERE.parent)
    for lesson in lessons:
        lesson['id']='en/'+lesson['slug']
        lesson['track_id']='en';lesson['track_name']='IELTS 7.0+'
    return lessons

engine.lesson_data=english_lessons
if __name__=='__main__':engine.main()
