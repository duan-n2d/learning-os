"""Render all six System Design path checkpoints and exercise their domain exam launch with API fixtures."""
import json
from pathlib import Path
import hashlib
import yaml
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / 'content/tracks/sysdesign'
PATH = yaml.safe_load((TRACK / 'path.yaml').read_text(encoding='utf-8'))
DOMAINS = yaml.safe_load((TRACK / 'track.yaml').read_text(encoding='utf-8'))['exam']['domains']
OUTPUT = TRACK / 'practice/runtime-evidence/2026-12-07-path-browser'
OUTPUT.mkdir(parents=True, exist_ok=True)
results = []

def make_path():
    chapters = []
    for pos, chapter in enumerate(PATH['chapters'], 1):
        lessons = []
        for lp, lesson in enumerate(chapter['lessons'], 1):
            lessons.append(dict(id=f"sysdesign--{lesson['id']}", chapter_id=f"sysdesign--{chapter['id']}",
                                track_id='sysdesign', position=lp, title=lesson['title'], minutes=lesson['minutes'],
                                guide=lesson.get('guide', ''), learn_id=None, resources=[], deck_id=lesson.get('deck'),
                                domain=lesson.get('domain'), status='todo', mastered_at=None, notes=0))
        chapters.append(dict(id=f"sysdesign--{chapter['id']}", position=pos, title=chapter['title'], lessons=lessons))
    return dict(track=None, chapters=chapters, current_lesson_id=None)

path_data = make_path()
track_data = dict(track=dict(id='sysdesign', kind='tech', name='System Design', description='Fixture path preview', lang=None,
                             exam=dict(title='Thi thử System Design', questions=30, minutes=45, pass_pct=70, domains=DOMAINS)),
                  decks=[], domains=[dict(id=d['id'], name=d['name'], questions=14, attempts=0, correct=0) for d in DOMAINS],
                  exams=[], concepts=[])

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    try:
        for width in [390, 1440]:
            for theme in ['light', 'dark']:
                context = browser.new_context(viewport=dict(width=width, height=1000), color_scheme=theme)
                context.add_init_script("localStorage.setItem('token','sysdesign-path-fixture-only')")
                calls, errors = [], []
                def api(route):
                    req=route.request; url=req.url.split('/api',1)[1].split('?',1)[0]
                    if req.method == 'POST' and url == '/exams':
                        payload=req.post_data_json; calls.append(payload)
                        assert payload['track_id']=='sysdesign' and payload['mode']=='long'
                        assert payload['count']==10 and payload['time_limit_s']==600 and payload['pass_pct']==80
                        assert payload['domain'] in {c['id'] for c in DOMAINS}
                        route.fulfill(status=200,content_type='application/json',body=json.dumps({'id':'fixture-exam'})); return
                    if url == '/settings': data=dict(theme=theme,session_minutes=25)
                    elif url == '/goals': data=[]
                    elif url == '/tracks/sysdesign': data=track_data
                    elif url == '/tracks/sysdesign/path': data=path_data
                    elif url == '/exams/fixture-exam':
                        route.fulfill(status=503,content_type='application/json',body='{"error":"Fixture stops after launch"}'); return
                    else: data=[]
                    route.fulfill(status=200,content_type='application/json',body=json.dumps(data,ensure_ascii=False))
                context.route('**/api/**',api)
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                for chapter in PATH['chapters']:
                    checkpoint=chapter['lessons'][-1]
                    page.goto(f"http://127.0.0.1:4182/tracks/sysdesign?lesson=sysdesign--{checkpoint['id']}",wait_until='networkidle')
                    button=page.get_by_role('button',name='Làm checkpoint: 10 câu, 10 phút, đạt 8/10',exact=True)
                    expect(button).to_be_visible(timeout=8000)
                    expect(page.get_by_text('Mini-project:',exact=False)).to_be_visible()
                    expect(page.get_by_text('Bài này chưa có bài giảng từng bước.',exact=False)).to_have_count(0)
                    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
                    if chapter is PATH['chapters'][0]:
                        page.screenshot(path=str(OUTPUT / f"path-{width}-{theme}.png"),full_page=True)
                    button.click();page.wait_for_url('**/exam/fixture-exam')
                    assert calls[-1]['domain']==checkpoint['domain']
                    assert not errors,errors
                    results.append(dict(width=width,theme=theme,checkpoint=checkpoint['id'],domain=checkpoint['domain'],
                                        question_count=calls[-1]['count'],time_limit_s=calls[-1]['time_limit_s'],pass_pct=calls[-1]['pass_pct']))
                context.close()
    finally:
        browser.close()

sources=[TRACK/'path.yaml',ROOT/'src/screens/Tracks.tsx',ROOT/'src/styles/screens.css',ROOT/'worker/exam.ts']
source_sha256={str(path.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(path.read_bytes()).hexdigest() for path in sources}
report=dict(passed=True,checkpoints=results,states=len(results),path_chapters=6,path_lessons=36,source_sha256=source_sha256,
            api='fixture only',database_writes=0,scope='Path/checkpoint UI and exam request payload; exam selection/grading separately exercised in Worker unit tests.')
(OUTPUT/'render-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,states=len(results),database_writes=0)))
