"""Capture actual built UI with deterministic demo APIs, without learner/model writes.

Requires PyYAML, Playwright and Chromium/Chrome. Serve a production build first.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from urllib.parse import urlparse

import yaml
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/screenshots'
STAMP=1796461200000  # 2026-12-05; fixed demo clock, no real learner history.

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return yaml.safe_load(p.read_text(encoding='utf-8-sig'))

def verify_ui(page, width, expected_destinations):
    page.get_by_role('heading', name='Tối nay, khoảng 45 phút').wait_for()
    chart = page.get_by_role('img', name='Số phút học mỗi ngày: T2 5 phút, T3 185 phút, T4 0 phút, T5 0 phút, T6 0 phút, T7 0 phút, CN 0 phút')
    chart.wait_for()
    bars = chart.locator('.week-bars__bar')
    heights = [bars.nth(i).bounding_box()['height'] for i in range(3)]
    assert heights[1] > 40 and 0 < heights[0] < heights[1] and heights[2] == 0, heights
    assert chart.get_by_text('185′', exact=True).is_visible()
    assert chart.get_by_text('5′', exact=True).is_visible()
    assert page.get_by_role('link', name='Ôn ngay', exact=True).count() == 0

    nav = page.get_by_role('navigation', name='Điều hướng chính (di động)')
    if width <= 860:
        nav.wait_for()
        tab = nav.get_by_role('link', name='Cài đặt')
        launcher = page.get_by_role('button', name='Mở khung chat hỏi AI')
        assert launcher.bounding_box()['y'] + launcher.bounding_box()['height'] <= nav.bounding_box()['y']
        assert page.locator('.plan-card__foot .btn').first.bounding_box()['height'] >= 44

        more = nav.locator('summary')
        more.focus()
        page.keyboard.press('Enter')
        assert more.locator('..').get_attribute('open') is not None
        assert set(nav.get_by_role('link').evaluate_all("(links) => links.map(link => link.getAttribute('href'))")) == expected_destinations
        page.keyboard.press('Tab')
        page.keyboard.press('Escape')
        assert more.locator('..').get_attribute('open') is None
        assert more.evaluate('(element) => document.activeElement === element')

        tab.tap(timeout=2000)
        page.wait_for_url('**/settings')
        page.get_by_role('heading', name='Cài đặt', exact=True).wait_for()
        page.go_back(wait_until='domcontentloaded')
        page.get_by_role('heading', name='Tối nay, khoảng 45 phút').wait_for()
        page.locator('.plan-card').get_by_role('link', name='Ôn 30 thẻ', exact=True).click()
        page.wait_for_url('**/review')
        page.get_by_role('button', name='Lật thẻ').click()
        page.get_by_text('Kiểm chứng trước khi kết luận.', exact=True).wait_for()
        exit_link = page.get_by_role('link', name='Thoát về Hôm nay')
        assert exit_link.bounding_box()['height'] >= 44
        exit_link.click()
        page.get_by_role('heading', name='Tối nay, khoảng 45 phút').wait_for()
    else:
        assert not nav.is_visible()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url',default='http://127.0.0.1:4201')
    parser.add_argument('--verify-ui', action='store_true', help='Check UI interactions with mock APIs; do not rewrite screenshots')
    args=parser.parse_args()
    if args.verify_ui and urlparse(args.url).hostname not in {'127.0.0.1', 'localhost', '::1'}:
        parser.error('--verify-ui requires a local build')
    if not args.verify_ui:
        OUT.mkdir(exist_ok=True)
    used=set();tracks=[]
    for index,p in enumerate(sorted((ROOT/'content/tracks').glob('*/track.yaml'))):
        d=load(p);used.add(p)
        track_id=p.parent.name;path=p.parent/'path.yaml'
        chapters=load(path).get('chapters',[]) if path.exists() else []
        if path.exists():used.add(path)
        deckfiles=list((p.parent/'decks').glob('*.yaml'));questionfiles=list((p.parent/'questions').glob('*.yaml'))
        learnfiles=list((p.parent/'learn').glob('*.yaml'));used.update(deckfiles+questionfiles+learnfiles)
        cards=sum(len(load(f).get('cards',[])) for f in deckfiles)
        questions=sum(len(load(f).get('questions',[])) for f in questionfiles)
        lessons=sum(len(c.get('lessons',[])) for c in chapters)
        tracks.append(dict(id=track_id,name=d['name'],description=d.get('description',''),kind=d['kind'],lang=d.get('lang'),exam=d.get('exam'),
            cards=cards,questions=questions,due={'en':12,'fr':8,'ai-eng':5}.get(track_id,0),new_available=max(0,cards-40),
            learn_total=len(learnfiles),learn_done=2 if track_id in ['en','ai-eng'] else 0,
            has_plan=(p.parent/'month.yaml').exists(),lessons_total=lessons,lessons_mastered=min(lessons,5) if track_id in ['en','ai-eng'] else 0,
            lessons_learning=1 if track_id in ['en','ai-eng'] else 0))
    by_id={t['id']:t for t in tracks}
    pathfile=ROOT/'content/tracks/data-eng/path.yaml';used.add(pathfile)
    chapter=load(pathfile)['chapters'][0];guide=chapter['lessons'][0]
    lesson=dict(id='readme-demo-lesson',chapter_id=chapter['id'],track_id='data-eng',position=0,title=guide['title'],minutes=guide.get('minutes',25),
        guide=guide.get('guide',''),learn_id=None,resources=guide.get('resources',[]),deck_id=None,domain=guide.get('domain'),status='new',mastered_at=None,notes=0)
    plan=[dict(kind='review',minutes=8,due=25,new_cards=5,by_track=[dict(track_id=t,name=by_id[t]['name'],count=n) for t,n in [('en',12),('fr',8),('ai-eng',5)]]),
        dict(kind='lesson',minutes=25,lesson=lesson,track_name=by_id['data-eng']['name'],chapter_title=chapter['title'],chapter_position=0),
        dict(kind='test',minutes=12,track_id='en',track_name=by_id['en']['name'],domain='grammar',domain_name='Ngữ pháp',count=10,last=dict(correct=6,total=10))]
    today=dict(date='2026-12-05',weekday=6,minutes=45,plan=plan,session_minutes=25,has_content=True,active_session=None,
        open_note=dict(id='readme-demo-note',title='Phân biệt retry và replay',body='Timeout chưa xác định được trạng thái tác vụ. Đối soát ledger trước khi thực hiện lại.',updated_at=STAMP-3600000),
        goal=dict(id='readme-demo-goal',track_id='en',title='Buổi tự kiểm tra',target_date='2027-01-31',days_left=57),week=dict(days=6,minutes=160))
    week=dict(week_start='2026-11-30',week_end='2026-12-06',prev='2026-11-23',next=None,
        rows=[dict(track_id='en',name=by_id['en']['name'],minutes=[25,0,20,25,0,15,0]),dict(track_id='data-eng',name=by_id['data-eng']['name'],minutes=[0,30,0,20,25,0,0])],
        totals=dict(minutes=160,days=6,cards=48,lessons_mastered=3,answers=20),answers={},updated_at=None)
    if args.verify_ui:
        week['rows']=[dict(track_id='en',name='Demo',minutes=[5,185,0,0,0,0,0])]
        week['totals'].update(minutes=190,days=2)
        today['week'].update(minutes=190,days=2)
    slug='rag-pipeline';learnfile=ROOT/f'content/tracks/ai-eng/learn/{slug}.yaml';used.add(learnfile);doc=load(learnfile)
    summary=dict(id='ai-eng/'+slug,track_id='ai-eng',track_name=by_id['ai-eng']['name'],slug=slug,chapter=doc['chapter'],position=0,
        title=doc['title'],level=doc.get('level'),minutes=doc['minutes'],summary=doc['summary'],steps=len(doc['steps']),step=min(3,len(doc['steps'])-1),done=False,started=True)
    learn=dict(**summary,learn=doc.get('learn',[]),diagram=doc.get('diagram'),stepList=doc['steps'],check=doc.get('check',[]),checked=[],quiz_score=None,prev=None,next=None)
    thread=dict(id='readme-demo-chat',title='Hội thoại minh họa: timeout API',track_id='ai-eng',created_at=STAMP-600000,updated_at=STAMP-300000,messages=2,summary=None,summary_updated_at=None)
    messages=[dict(id=1,thread_id=thread['id'],role='user',content='Timeout sau khi gửi yêu cầu có nghĩa server chưa xử lý không?',created_at=STAMP-600000),
        dict(id=2,thread_id=thread['id'],role='assistant',content='**Chưa thể kết luận.** Timeout chỉ cho biết client chưa nhận đủ phản hồi.\n\nVí dụ ledger của bài có ba nhánh:\n- **pending**: chờ hoặc tra trạng thái trong ngân sách.\n- **committed**: lấy lại kết quả đã lưu, không tạo thêm hiệu ứng.\n- **absent**: chỉ đặt chỗ và thực hiện khi hợp đồng ledger cho phép kết luận này.\n\nĐọc [HTTP và lỗi API có giới hạn](/library/ai-eng/http-api-failures), rồi thử ca lỗi trước commit.\n\n_Hội thoại minh họa cho screenshot; không phải kết quả gọi model trực tiếp._',created_at=STAMP-300000)]
    requests=[];errors=[];unexpected=[];cases=[]
    with sync_playwright() as pw:
        chrome=os.environ.get('CHROME_PATH','C:/Program Files/Google/Chrome/Application/chrome.exe')
        browser=pw.chromium.launch(headless=True,**({'executable_path':chrome} if Path(chrome).exists() else {}))
        try:
            targets = [
                ('today-desktop.png','/',(1440,1000),'light'),
                ('today-mobile.png','/',(390,844),'light'),
                ('lesson-desktop.png','/learn/ai-eng/'+slug,(1440,1000),'dark'),
                ('chat-desktop.png','/chat',(1440,1000),'light'),
            ]
            if args.verify_ui:
                targets = [(f'ui-{width}', '/', (width, 844), 'light') for width in (320,390,768,860,861,1534)]
            for name,route_path,size,theme in targets:
                mobile_touch = args.verify_ui and size[0] <= 860
                context=browser.new_context(viewport=dict(width=size[0],height=size[1]),color_scheme=theme,reduced_motion='reduce',locale='vi-VN',timezone_id='Asia/Ho_Chi_Minh',has_touch=mobile_touch)
                context.add_init_script("localStorage.setItem('token','readme-fixture-only');localStorage.setItem('chat-thread','readme-demo-chat');localStorage.setItem('theme',"+json.dumps(theme)+");Date.now=()=>"+str(STAMP))
                def api(route):
                    req=route.request;path=urlparse(req.url).path.removeprefix('/api');requests.append(dict(method=req.method,path=path))
                    if req.method=='PUT' and path=='/learn/ai-eng/'+slug+'/progress':payload={'ok':True}
                    elif req.method!='GET':unexpected.append(req.method+' '+path);route.abort();return
                    elif path=='/settings':payload=dict(theme=theme,new_per_day=10,session_minutes=25,desired_retention=0.9)
                    elif path=='/today':payload=today
                    elif path=='/tracks':payload=tracks
                    elif path=='/week':payload=week
                    elif path=='/decks':payload=[]
                    elif path=='/storage/usage':payload=dict(status='unconfigured')
                    elif args.verify_ui and path=='/ai/status':payload=dict(providers=[],calls_today=0,errors_today=0,workers_available=False)
                    elif args.verify_ui and path=='/review/queue':
                        card = dict(id='demo-card',deck_id='demo-deck',front='Review fixture',back='Kiểm chứng trước khi kết luận.',
                                    reading=None,han_viet=None,example=None,tags=[],source='fixture',suspended=False,due=STAMP,
                                    state=2,track_id='en',track_name='English',lang=None,preview={i:STAMP+86400000 for i in range(1,5)})
                        payload=dict(cards=[card],due_total=1,new_left=0)
                    elif path=='/learn':payload=[summary]
                    elif path=='/learn/ai-eng/'+slug:payload=learn
                    elif path=='/chat/threads':payload=[thread]
                    elif path=='/chat/threads/'+thread['id']:payload=dict(**thread,list=messages,has_more=False)
                    else:unexpected.append(req.method+' '+path);route.abort();return
                    route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
                context.route('**/api/**',api)
                page=context.new_page()
                if args.verify_ui: page.set_default_timeout(5000)
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(args.url.rstrip('/')+route_path,wait_until='domcontentloaded')
                if route_path=='/':
                    page.get_by_role('heading',name='Tối nay, khoảng 45 phút').wait_for()
                    page.locator('.track-row').first.wait_for()
                elif route_path=='/chat':
                    page.locator('.chat__msg').nth(1).wait_for()
                    assert page.locator('.chat__msg').count()==2
                else:
                    page.locator('svg.diagram').wait_for()
                    assert page.locator('svg.diagram .diagram__node').count()>0
                page.evaluate('()=>document.fonts.ready')
                page.wait_for_timeout(300)
                assert page.locator('h1').count()==1
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2'),name
                if args.verify_ui:
                    expected_destinations = {'/', '/tracks', '/learn', '/library', '/knowledge', '/words',
                                             '/chat', '/notes', '/review', '/tests', '/week', '/concepts',
                                             '/uploads', '/settings'}
                    verify_ui(page, size[0], expected_destinations)
                    context.close()
                    continue
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT/name),full_page=False,animations='disabled')
                cases.append(dict(file=name,path=route_path,viewport=list(size),theme=theme,sha256=sha(OUT/name)))
                context.close()
        finally:browser.close()
    assert not errors and not unexpected, (errors, unexpected)
    if args.verify_ui:
        print(json.dumps(dict(passed=True, viewports=[size[0] for _,_,size,_ in targets], real_API_writes=0)))
        return
    assert len(cases)==4
    source_files=[*used,ROOT/'package-lock.json',ROOT/'src/App.tsx',ROOT/'src/main.tsx',ROOT/'src/components/Page.tsx',ROOT/'src/components/LazyChatBubble.tsx',ROOT/'src/components/ChatBubble.tsx',ROOT/'src/components/Diagram.tsx',ROOT/'src/screens/Today.tsx',ROOT/'src/screens/Learn.tsx',ROOT/'src/screens/Chat.tsx',ROOT/'src/lib/markdown.ts',ROOT/'src/styles/tokens.css',ROOT/'src/styles/base.css',ROOT/'src/styles/screens.css']
    manifest=dict(captured_date='2026-12-05',source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        scope='Real built React UI with deterministic intercepted demo APIs; no production learner data or live model responses.',
        browser_version=browser.version,cases=cases,page_errors=errors,unexpected_API_requests=unexpected,
        intercepted_API_requests=requests,real_API_writes=0,real_model_calls=0,helper_sha256=sha(Path(__file__)),
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(source_files)},
        limits='Desktop browser viewport emulation; screenshots are not a full accessibility or all-control interaction assessment.')
    (OUT/'capture.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,screenshots=4,bytes=sum((OUT/c['file']).stat().st_size for c in cases),real_API_writes=0,real_model_calls=0)))

if __name__=='__main__':main()
