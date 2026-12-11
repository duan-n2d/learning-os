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

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url',default='http://127.0.0.1:4201');args=parser.parse_args()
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
    slug='rag-pipeline';learnfile=ROOT/f'content/tracks/ai-eng/learn/{slug}.yaml';used.add(learnfile);doc=load(learnfile)
    summary=dict(id='ai-eng/'+slug,track_id='ai-eng',track_name=by_id['ai-eng']['name'],slug=slug,chapter=doc['chapter'],position=0,
        title=doc['title'],level=doc.get('level'),minutes=doc['minutes'],summary=doc['summary'],steps=len(doc['steps']),step=min(3,len(doc['steps'])-1),done=False,started=True)
    learn=dict(**summary,learn=doc.get('learn',[]),diagram=doc.get('diagram'),stepList=doc['steps'],check=doc.get('check',[]),checked=[],quiz_score=None,prev=None,next=None)
    pronunciation_file=ROOT/'content/tracks/fr/library/prononciation-liaison-nasales.md';used.add(pronunciation_file)
    pronunciation_source=pronunciation_file.read_text(encoding='utf-8-sig')
    _,article_frontmatter,article_body=pronunciation_source.split('---',2)
    article_meta=yaml.safe_load(article_frontmatter)
    pronunciation=dict(id='fr/prononciation-liaison-nasales',track_id='fr',track_name=by_id['fr']['name'],slug='prononciation-liaison-nasales',
        title=article_meta['title'],summary=article_meta.get('summary',''),category=article_meta.get('category',''),level=article_meta.get('level'),
        minutes=article_meta.get('minutes',10),position=0,tags=article_meta.get('tags',[]),source='seed',read=False,updated_at=STAMP,
        body=article_body,concepts=[],prev=None,next=None)
    thread=dict(id='readme-demo-chat',title='Hội thoại minh họa: timeout API',track_id='ai-eng',created_at=STAMP-600000,updated_at=STAMP-300000,messages=2,summary=None,summary_updated_at=None)
    messages=[dict(id=1,thread_id=thread['id'],role='user',content='Timeout sau khi gửi yêu cầu có nghĩa server chưa xử lý không?',created_at=STAMP-600000),
        dict(id=2,thread_id=thread['id'],role='assistant',content='**Chưa thể kết luận.** Timeout chỉ cho biết client chưa nhận đủ phản hồi.\n\nVí dụ ledger của bài có ba nhánh:\n- **pending**: chờ hoặc tra trạng thái trong ngân sách.\n- **committed**: lấy lại kết quả đã lưu, không tạo thêm hiệu ứng.\n- **absent**: chỉ đặt chỗ và thực hiện khi hợp đồng ledger cho phép kết luận này.\n\nĐọc [HTTP và lỗi API có giới hạn](/library/ai-eng/http-api-failures), rồi thử ca lỗi trước commit.\n\n_Hội thoại minh họa cho screenshot; không phải kết quả gọi model trực tiếp._',created_at=STAMP-300000)]
    requests=[];errors=[];unexpected=[];cases=[];practice_writes=[]
    with sync_playwright() as pw:
        chrome=os.environ.get('CHROME_PATH','C:/Program Files/Google/Chrome/Application/chrome.exe')
        browser=pw.chromium.launch(headless=True,**({'executable_path':chrome} if Path(chrome).exists() else {}))
        try:
            for name,route_path,size,theme in [
                ('today-desktop.png','/',(1440,1000),'light'),
                ('today-mobile.png','/',(390,844),'light'),
                ('today-narrow.png','/',(320,740),'light'),
                ('lesson-desktop.png','/learn/ai-eng/'+slug,(1440,1000),'dark'),
                ('lesson-mobile.png','/learn/ai-eng/'+slug,(390,844),'light'),
                ('lesson-narrow.png','/learn/ai-eng/'+slug,(320,740),'light'),
                ('pronunciation-mobile.png','/library/fr/prononciation-liaison-nasales',(390,844),'light'),
                ('chat-desktop.png','/chat',(1440,1000),'light'),
            ]:
                context=browser.new_context(viewport=dict(width=size[0],height=size[1]),color_scheme=theme,reduced_motion='reduce',locale='vi-VN',timezone_id='Asia/Ho_Chi_Minh')
                context.add_init_script("localStorage.setItem('token','readme-fixture-only');localStorage.setItem('chat-thread','readme-demo-chat');localStorage.setItem('theme',"+json.dumps(theme)+");Date.now=()=>"+str(STAMP))
                def api(route):
                    req=route.request;path=urlparse(req.url).path.removeprefix('/api');requests.append(dict(method=req.method,path=path))
                    if req.method=='PUT' and path=='/learn/ai-eng/'+slug+'/progress':payload={'ok':True}
                    elif req.method=='POST' and path=='/learn/ai-eng/'+slug+'/attempts':
                        practice_writes.append(req.post_data_json)
                        payload=dict(id=1,response=req.post_data_json['response'],reflection=req.post_data_json['reflection'],created_at=STAMP)
                    elif req.method!='GET':unexpected.append(req.method+' '+path);route.abort();return
                    elif path=='/settings':payload=dict(theme=theme)
                    elif path=='/today':payload=today
                    elif path=='/tracks':payload=tracks
                    elif path=='/concepts':payload=[]
                    elif path=='/storage/usage':payload=dict(status='unconfigured',level='normal',stale=False)
                    elif path=='/learning/content':payload=dict(concepts=[],resources=[])
                    elif path=='/week':payload=week
                    elif path=='/decks':payload=[]
                    elif path=='/learn':payload=[summary]
                    elif path=='/learn/ai-eng/'+slug:payload=learn
                    elif path=='/learn/ai-eng/'+slug+'/attempts':payload=[]
                    elif path=='/library/fr/prononciation-liaison-nasales':payload=pronunciation
                    elif path=='/chat/threads':payload=[thread]
                    elif path=='/chat/threads/'+thread['id']:payload=dict(**thread,list=messages,has_more=False)
                    else:unexpected.append(req.method+' '+path);route.abort();return
                    route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=True))
                context.route('**/api/**',api)
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(args.url.rstrip('/')+route_path,wait_until='domcontentloaded')
                if route_path=='/':
                    page.get_by_role('heading',name='Tối nay, khoảng 45 phút').wait_for()
                    page.locator('.track-row').first.wait_for()
                elif route_path=='/chat':
                    page.locator('.chat__msg').nth(1).wait_for()
                    assert page.locator('.chat__msg').count()==2
                elif route_path.startswith('/library/'):
                    page.get_by_role('heading',name='Luyện nghe và phát âm').wait_for()
                    assert page.get_by_role('button',name='Ghi âm để tự đối chiếu').count()==1
                else:
                    page.locator('svg.diagram').wait_for()
                    assert page.locator('svg.diagram .diagram__node').count()>0
                page.evaluate('()=>document.fonts.ready')
                page.wait_for_timeout(300)
                assert page.locator('h1').count()==1,(name,page.locator('h1').all_text_contents())
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2'),name
                unnamed=page.evaluate("""() => [...document.querySelectorAll('button,input,select,textarea')].filter(el => el.getClientRects().length && !el.disabled && !(el.getAttribute('aria-label') || el.getAttribute('title') || el.innerText?.trim() || el.closest('label')?.innerText?.trim())).map(el => el.outerHTML.slice(0,180))""")
                assert not unnamed,(name,unnamed)
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT/name),full_page=False,animations='disabled')
                cases.append(dict(file=name,path=route_path,viewport=list(size),theme=theme,sha256=sha(OUT/name)))
                if name=='lesson-mobile.png':
                    page.get_by_label('Bài làm hoặc đường dẫn bằng chứng').fill('Bản thử cho bài thực hành')
                    page.get_by_label('Điểm cần sửa ở lần tiếp theo').fill('Cần giải thích bước đầu')
                    for select in page.locator('.practice-rubric select').all(): select.select_option('1')
                    page.get_by_role('button',name='Lưu lần thực hành').click()
                    page.get_by_label('Bài làm hoặc đường dẫn bằng chứng').wait_for()
                    assert practice_writes==[dict(response='Bản thử cho bài thực hành',reflection='Cần giải thích bước đầu',self_scores=[1,1,1,1])]
                    assert page.get_by_label('Bài làm hoặc đường dẫn bằng chứng').input_value()==''
                    page.keyboard.press('Tab')
                    assert page.evaluate('document.activeElement!==document.body')
                context.close()
        finally:browser.close()
    assert len(cases)==8 and not errors and not unexpected,(cases,errors,unexpected)
    source_files=[*used,ROOT/'package-lock.json',ROOT/'src/App.tsx',ROOT/'src/main.tsx',ROOT/'src/components/Page.tsx',ROOT/'src/components/LazyChatBubble.tsx',ROOT/'src/components/ChatBubble.tsx',ROOT/'src/components/Diagram.tsx',ROOT/'src/components/PracticeEvidence.tsx',ROOT/'src/components/ArticlePronunciation.tsx',ROOT/'src/screens/Today.tsx',ROOT/'src/screens/Learn.tsx',ROOT/'src/screens/Library.tsx',ROOT/'src/screens/Chat.tsx',ROOT/'src/lib/markdown.ts',ROOT/'src/styles/tokens.css',ROOT/'src/styles/base.css',ROOT/'src/styles/screens.css']
    manifest=dict(captured_date='2026-12-11',demo_date='2026-12-05',source_revision=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        scope='Real built React UI with deterministic intercepted demo APIs; one intercepted practice write, no production learner data or live model responses.',
        browser_version=browser.version,cases=cases,page_errors=errors,unexpected_API_requests=unexpected,
        intercepted_API_requests=requests,intercepted_practice_writes=len(practice_writes),real_API_writes=0,real_model_calls=0,helper_sha256=sha(Path(__file__)),
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(source_files)},
        limits='Desktop browser viewport emulation; screenshots are not a full accessibility or all-control interaction assessment.')
    (OUT/'capture.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,screenshots=len(cases),bytes=sum((OUT/c['file']).stat().st_size for c in cases),intercepted_practice_writes=len(practice_writes),real_API_writes=0,real_model_calls=0)))

if __name__=='__main__':main()
