"""Render current Markdown articles through the real app without DB writes.
Intercepts API reads with current file content; static figures are served by Vite.
"""
from pathlib import Path
import argparse,json,hashlib,re
import yaml
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def article(path):
 text=path.read_text(encoding='utf-8-sig');_,front,body=text.split('---',2);meta=yaml.safe_load(front)
 return {'id':'en/'+path.stem,'track_id':'en','track_name':'IELTS','slug':path.stem,'title':meta['title'],'summary':meta.get('summary',''),'category':meta.get('category',''),'level':meta.get('level'),'minutes':meta.get('minutes'),'position':meta.get('order',0),'tags':meta.get('tags',[]),'source':'seed','read':False,'updated_at':0,'body':body.strip(),'concepts':[],'prev':None,'next':None}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--only',help='Comma-separated slugs;omit to render all English articles');parser.add_argument('--base-url',default='http://127.0.0.1:4182');parser.add_argument('--out',type=Path,required=True);args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True);(args.out/'article-render-results.json').write_text(json.dumps({'passed':False,'status':'running'}),encoding='utf-8')
 paths=[p for p in (ROOT/'library').glob('*.md') if not args.only or p.stem in args.only.split(',')];articles={a['id']:a for a in map(article,paths)};rows=[];calls=[];errors=[];settings={};assets={}
 def route_api(route):
  request=route.request;path=request.url.split('/api',1)[1].split('?',1)[0];calls.append({'method':request.method,'path':path})
  if path=='/settings':payload={'theme':settings['theme']}
  elif path=='/library':payload=list(articles.values())
  elif path.startswith('/library/'):payload=articles.get(path.removeprefix('/library/'),{})
  elif path=='/storage/usage':payload={'status':'unconfigured','day':'','checked_at':None,'stale':False,'reads':None,'writes':None,'read_limit':100000,'write_limit':100000,'level':'unknown','reset_at':''}
  elif path.startswith('/learning/content'):payload={'concepts':[],'resources':[]}
  else:payload=[]
  route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
  try:
   for mode,width,height,theme in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
    settings['theme']=theme;context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce',color_scheme=theme);context.add_init_script("localStorage.setItem('token','render-test-only');");context.route('**/api/**',route_api);page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
    for id,a in articles.items():
     page.goto(args.base_url+'/library/'+id,wait_until='domcontentloaded');page.locator('article.article h1').wait_for(state='attached');page.evaluate('document.fonts.ready');imgs=page.locator('article.article img');page.wait_for_function('()=>[...document.querySelectorAll("article.article img")].every(i=>i.complete&&i.naturalWidth>0)')
     row={'slug':a['slug'],'mode':mode,'images':[],'page_overflow':page.evaluate('document.documentElement.scrollWidth>innerWidth+2'),'rendered_text_chars':len(page.locator('article.article').inner_text())}
     for i,img in enumerate(imgs.all()):
      img.evaluate('(i)=>i.scrollIntoView({block:"start"})');page.evaluate('scrollBy(0,-16)');measure=img.evaluate('(i)=>({src:i.getAttribute("src"),complete:i.complete,naturalWidth:i.naturalWidth,width:i.getBoundingClientRect().width,height:i.getBoundingClientRect().height,parentWidth:i.parentElement.getBoundingClientRect().width,alt:i.alt})');assert measure['complete'] and measure['naturalWidth']>0;assert measure['width']<=measure['parentWidth']+2;assert measure['alt']
      src=measure['src']
      if src and src.startswith('/content/') and src not in assets:
       response=context.request.get(args.base_url+src);assert response.status==200
       actual=hashlib.sha256(response.body()).hexdigest();expected=hashlib.sha256((ROOT.parents[2]/'public'/src.lstrip('/')).read_bytes()).hexdigest();assert actual==expected;assets[src]=actual
       native=context.new_page();native.set_viewport_size({'width':1000,'height':1700});native.set_content('<!doctype html><html><body style="margin:16px;background:white"><img src="'+args.base_url+src+'" style="display:block;max-width:950px"></body></html>');native.wait_for_function('()=>document.querySelector("img").complete&&document.querySelector("img").naturalWidth>0');native_out=args.out/'standalone';native_out.mkdir(exist_ok=True);native.locator('img').screenshot(path=str(native_out/(Path(src).stem+'.png')));native.close()
      row['images'].append(measure);out=args.out/mode/(a['slug']+f'-image{i+1}.png');out.parent.mkdir(exist_ok=True);img.screenshot(path=str(out))
     assert row['rendered_text_chars']>300;assert not row['page_overflow'],row;rows.append(row);print(mode+': '+a['slug']+' images='+str(imgs.count()),flush=True)
    context.close()
   assert not errors,errors;assert all(c['method']=='GET' for c in calls),calls
   report={'browser':browser.version,'base_url':args.base_url,'scope':'Actual React/Markdown/DOMPurify/CSS;API content supplied from current files;static figures fetched from Vite;no D1 writes','source_sha256':{p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'assets_served_sha256':assets,'rows':rows,'page_errors':errors,'api_calls':calls,'passed':True}
   (args.out/'article-render-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'articles':len(paths),'states':len(rows),'passed':True}))
  finally:browser.close()
if __name__=='__main__':main()
