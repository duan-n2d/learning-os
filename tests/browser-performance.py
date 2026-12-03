"""Production frontend smoke tests with intercepted synthetic API; no Worker/D1 writes."""
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import json,yaml
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
thread={'id':'smoke','title':'Smoke conversation','track_id':None,'created_at':1,'updated_at':1,'messages':120}
messages=[{'id':i,'thread_id':'smoke','role':'user','content':f'Smoke message {i}','created_at':i} for i in range(1,121)]
slug='http-request-lifecycle';doc=yaml.safe_load((ROOT/f'content/tracks/ai-eng/learn/{slug}.yaml').read_text(encoding='utf-8-sig'))
summary={'id':f'ai-eng/{slug}','track_id':'ai-eng','track_name':'AI Engineering','slug':slug,'chapter':doc['chapter'],'position':0,'title':doc['title'],'level':doc.get('level'),'minutes':doc['minutes'],'summary':doc['summary'],'steps':len(doc['steps']),'step':0,'done':False,'started':False}
lesson={**summary,'learn':doc.get('learn',[]),'diagram':doc.get('diagram'),'stepList':doc['steps'],'check':doc.get('check',[]),'checked':[],'quiz_score':None,'prev':None,'next':None}
requests=[];failures=[]
def handle(route):
 u=urlparse(route.request.url);path=u.path.removeprefix('/api');q=parse_qs(u.query);requests.append(path+('?' + u.query if u.query else ''))
 if path=='/settings':out={'theme':'light'}
 elif path=='/learn':out=[summary]
 elif path==f'/learn/ai-eng/{slug}':out=lesson
 elif path=='/tracks':out=[]
 elif path=='/chat/threads':out=[thread]
 elif path=='/chat/threads/smoke':
  before=int(q.get('before',['121'])[0]);rows=[m for m in messages if m['id']<before];out={**thread,'list':rows[-100:],'has_more':len(rows)>100}
 elif path.endswith('/progress'):out={'ok':True}
 else:out=[]
 route.fulfill(status=200,content_type='application/json',body=json.dumps(out))
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True, channel='chrome')
 context=browser.new_context(viewport={'width':390,'height':844})
 context.add_init_script("localStorage.setItem('token','smoke');localStorage.setItem('chat-thread','smoke')")
 page=context.new_page();page.on('pageerror',lambda e:failures.append(str(e)));page.route('**/api/**',handle)
 chunks=[];page.on('response',lambda r:chunks.append(r.url) if '.js' in r.url else None)
 page.goto('http://127.0.0.1:4181/learn');expect(page.get_by_text(doc['title'],exact=True).first).to_be_visible()
 assert not any('/ChatBubble-' in s for s in chunks),'chat downloaded before use'
 page.get_by_role('button',name='Mở khung chat hỏi AI').click()
 expect(page.locator('.chat__msg')).to_have_count(100)
 page.get_by_role('button',name='Xem tin nhắn cũ hơn').click();expect(page.locator('.chat__msg')).to_have_count(120)
 expect(page.get_by_role('button',name='Xem tin nhắn cũ hơn')).to_have_count(0)
 ids=page.locator('.chat__msg').all_text_contents();assert 'Smoke message 1' in ids[0] and 'Smoke message 120' in ids[-1]
 assert any('before=21' in s for s in requests)
 page.get_by_role('button',name='Đóng',exact=True).click()
 page.goto(f'http://127.0.0.1:4181/learn/ai-eng/{slug}');expect(page.locator('svg.diagram')).to_be_visible();assert page.locator('svg.diagram .diagram__node').count()>0
 expect(page.get_by_text(doc['title'],exact=True).first).to_be_visible()
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),'mobile page overflow'
 assert not failures,failures
 print(json.dumps({'passed':True,'browser':browser.version,'viewport':'390x844','chat_lazy':True,'pagination_messages':120,'lesson_rendered':summary['id'],'page_errors':failures,'api_requests':requests},indent=2))
 browser.close()

