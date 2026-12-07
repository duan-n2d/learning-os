"""Render downloaded reference shapes;do not grade learner handwriting."""
from pathlib import Path
import hashlib,json
from playwright.sync_api import sync_playwright
E=Path(__file__).resolve().parent/'runtime-evidence/stroke-reference'
r=json.loads((E/'reference-check.json').read_text(encoding='utf-8'))
for row in r['characters']:assert hashlib.sha256((E/(row['character']+'.json')).read_bytes()).hexdigest()==row['sha256']
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
 page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));states=[]
 for name,width in [('desktop',1400),('mobile',420)]:
  page.set_viewport_size({'width':width,'height':1000});page.goto((E/'reference.html').resolve().as_uri());page.evaluate('document.fonts.ready')
  assert page.locator('svg').count()==35
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
  for section,row in zip(page.locator('section').all(),r['characters']):
   figures=section.locator('figure');assert figures.count()==row['strokes']
   for index,figure in enumerate(figures.all(),1):
    assert figure.locator('path').count()==index
    assert figure.locator('svg g').evaluate('(e)=>e.getBBox().width>0&&e.getBBox().height>0')
    states.append({'viewport':name,'character':row['character'],'step':index,'visible_stroke_paths':index})
  page.screenshot(path=str(E/(name+'.png')),full_page=True)
 page.set_viewport_size({'width':1400,'height':1000});page.goto((E/'reference.html').resolve().as_uri())
 page.locator('section').first.locator('figure').nth(4).screenshot(path=str(E/'wo-fifth-stroke.png'))
 assert not errors
 browser.close()
(E/'render-check.json').write_text(json.dumps({'passed':True,'states':states,'rendered_reference_states':len(states),'page_errors':errors,'scope':'Pinned upstream outline sequence rendered in browser;does not observe a learner pen or validate stroke direction from handwriting'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':True,'reference_states':len(states),'page_errors':errors}))
