"""Real built React app, headless browser, mocked synthetic learning API.
Run npm run build, then python tests/lesson-revision-browser.py.
No network requests or production state. Actual Worker route test is separate.
"""
import json
import mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'dist'
ORIGIN = 'http://lesson-fixture.test'
REV_A, REV_B = 'a' * 64, 'b' * 64
ACTIVE = REV_A
writes = []
def lesson():
    label = 'A' if ACTIVE == REV_A else 'B'
    n = 8 if label == 'A' else 5
    return dict(id='fixture/lesson',track_id='fixture',track_name='Fixture',slug='lesson',chapter='Fixture',position=1,title='Fixture',
                level=None,minutes=10,summary='fixture only',steps=n,step=0,started=False,done=False,quiz_score=None,
                prev=None,next=None,learn=[label+' objective'],diagram=None,revision=ACTIVE,
                stepList=[dict(title=label+' step '+str(i),body='Fixture body',flow=[],show=[],focus=[]) for i in range(n)],
                check=[dict(q=label+' question',options=['Option 1','Option 2'],answer=0 if label=='A' else 1)],checked=[])
def route(req):
    path = urlparse(req.request.url).path
    if path.startswith('/api/'):
        status = 200
        if path.endswith('/progress'):
            body=req.request.post_data_json
            writes.append((ACTIVE,body))
            status=200 if body.get('revision')==ACTIVE else 409
            payload={'ok':True} if status==200 else {'error':'Lesson content changed. Reload before saving progress.'}
        elif path=='/api/learn/fixture/lesson': payload=lesson()
        elif path=='/api/settings': payload={'theme':'light'}
        elif 'usage' in path: payload=None
        elif 'learning/content' in path: payload={'concepts':[],'resources':[]}
        else: payload=[]
        req.fulfill(status=status,content_type='application/json',body=json.dumps(payload))
        return
    f=(ROOT / path.lstrip('/')).resolve()
    if not f.is_relative_to(ROOT.resolve()) or not f.is_file(): f=ROOT/'index.html'
    req.fulfill(path=str(f),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
with sync_playwright() as pw:
    chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    browser=pw.chromium.launch(headless=True, **({'executable_path':str(chrome)} if chrome.exists() else {}))
    ctx=browser.new_context(service_workers='block');ctx.add_init_script("localStorage.setItem('token','fixture-only')")
    ctx.route('**/*', lambda r: route(r) if r.request.url.startswith(ORIGIN) else r.abort())
    path=ORIGIN+'/learn/fixture/lesson'
    p1=ctx.new_page();p1.goto(path);p1.locator('.checklist').get_by_text('A objective',exact=True).wait_for()
    p1.locator('.checklist').get_by_text('A objective',exact=True).click()
    p1.wait_for_timeout(150);assert writes and writes[-1][1]['revision']==REV_A and writes[-1][0]==REV_A
    p2=ctx.new_page();p2.goto(path+'?step=8');p2.get_by_text('A step 7',exact=True).first.wait_for()
    p2.locator('.btn--primary').filter(has_text='Kiểm tra nhanh').click()
    p2.get_by_role('button',name='Option 1',exact=True).click()
    ACTIVE=REV_B
    p2.get_by_role('button',name='Hoàn thành bài').click()
    p2.get_by_role('button',name='Tải lại bài học').wait_for()
    assert writes[-1][0]==REV_B and writes[-1][1]['revision']==REV_A and writes[-1][1]['quiz_score']==100
    p1.locator('.checklist').get_by_text('A objective',exact=True).click()
    p1.get_by_role('button',name='Tải lại bài học').wait_for()
    assert writes[-1][0]==REV_B and writes[-1][1]['revision']==REV_A and writes[-1][1]['checked']==[]
    p1.get_by_role('button',name='Tải lại bài học').click()
    p1.locator('.checklist').get_by_text('B objective',exact=True).wait_for()
    p1.locator('.checklist').get_by_text('B objective',exact=True).click()
    p1.wait_for_timeout(150);assert writes[-1][0]==REV_B and writes[-1][1]['revision']==REV_B
    browser.close()
print('PASS actual browser: unchanged A, stale quiz, stale checklist, recoverable reload and B revision request (mock API)')
