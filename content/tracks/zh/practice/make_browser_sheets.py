"""Create legible Unicode captions in Chromium around unchanged evidence screenshots."""
from pathlib import Path
import hashlib,html,json,yaml
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence/final-learn-corrected-render'
report=json.loads((E/'render-results.json').read_text(encoding='utf-8'));assert report['passed']
out=E/'browser-sheets';out.mkdir(exist_ok=True);rows=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
 page=browser.new_page(viewport={'width':1220,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for lesson in sorted((R/'learn').glob('*.yaml')):
  slug=lesson.stem;d=yaml.safe_load(lesson.read_text(encoding='utf-8'))
  assert hashlib.sha256(lesson.read_bytes()).hexdigest()==report['source_sha256'][slug]
  for mode in ['desktop','mobile','dark']:
   indices=range(1,len(d['steps'])+1) if mode!='dark' else [len(d['steps'])]
   figures=[]
   for i in indices:
    source=E/mode/(slug+f'-{i:02}.png');assert source.exists()
    title=f"{i}. {d['steps'][i-1]['title']}"
    figures.append('<figure><figcaption>'+html.escape(title)+'</figcaption><a href="'+source.resolve().as_uri()+'"><img src="'+source.resolve().as_uri()+'"></a></figure>')
   text='<!doctype html><html lang="vi"><meta charset="utf-8"><title>'+html.escape(slug)+'</title><style>body{font:17px "Segoe UI","Microsoft YaHei",sans-serif;color:#182c3b;margin:20px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}figure{margin:0;min-width:0}figcaption{min-height:48px;line-height:1.4}img{width:100%;height:auto;display:block;border:1px solid #c8d1d7;box-sizing:border-box}h1{font-size:23px}</style><h1>'+html.escape(d['title'])+' — '+mode+'</h1><div class="grid">'+''.join(figures)+'</div></html>'
   path=out/(mode+'-'+slug+'.html');path.write_text(text,encoding='utf-8');page.goto(path.resolve().as_uri())
   page.wait_for_function('()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0)');page.evaluate('document.fonts.ready')
   assert page.locator('img').count()==len(figures)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   image=out/(mode+'-'+slug+'.png');page.screenshot(path=str(image),full_page=True)
   rows.append({'lesson':slug,'viewport':mode,'captions':len(figures),'file':image.name,'sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
 assert not errors
 browser.close()
(out/'sheet-check.json').write_text(json.dumps({'passed':True,'sheets':len(rows),'rows':rows,'page_errors':errors,'scope':'Unmodified browser evidence images,laid out with UTF-8 captions and browser font fallback;not a new diagram render or learner assessment'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':True,'browser_caption_sheets':len(rows)}))
