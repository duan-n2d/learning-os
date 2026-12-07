"""Resolve public dictionary audio and verify actual browser playback;do not copy audio."""
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,re
from playwright.sync_api import sync_playwright
E=Path(__file__).resolve().parent/'runtime-evidence'
PAGES=['https://www.duden.de/rechtschreibung/Tuer','https://www.duden.de/rechtschreibung/Buch','https://www.duden.de/rechtschreibung/ich','https://www.duden.de/rechtschreibung/sechs']
def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as response:
        text=response.read().decode('utf-8');links=list(dict.fromkeys(re.findall(r'https://cdn\.duden\.de/[^\s"<>]+\.mp3',text)))
        assert links,url
        return {'dictionary_url':url,'page_status':response.status,'audio_url':links[0]}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pages',help='Comma-separated public dictionary URLs;default keeps the original four samples');parser.add_argument('--report',default='audio-reference-check.json');args=parser.parse_args()
    pages=args.pages.split(',') if args.pages else PAGES
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(fetch,pages))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True);page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            for row in rows:
                response=page.request.get(row['audio_url']);assert response.status==200
                body=response.body();row['audio_status']=response.status;row['bytes']=len(body);row['sha256']=hashlib.sha256(body).hexdigest();assert len(body)>1000
                page.set_content('<!doctype html><html><meta charset="utf-8"><body><button id="play">Play source</button><audio id="sample" preload="auto"></audio></body></html>')
                page.evaluate('(url)=>{const a=document.querySelector("audio");a.src=url;document.querySelector("button").onclick=()=>a.play();}',row['audio_url'])
                page.locator('#play').click();page.wait_for_function('()=>document.querySelector("audio").ended',timeout=15000)
                state=page.locator('audio').evaluate('(a)=>({duration:a.duration,current_time:a.currentTime,ended:a.ended,ready_state:a.readyState,error:a.error?.code??null})')
                assert state['ended'] and state['duration']>0 and state['error'] is None;row['playback']=state
                print('Played '+row['dictionary_url'].rsplit('/',1)[-1],flush=True)
            assert not errors
            result={'passed':True,'date':'2026-12-03','rows':rows,'browser':browser.version,'page_errors':errors,'audio_files_saved':False,'scope':'Public source audio availability and actual Chrome playback only;no learner hearing/pronunciation score','seeded':False,'deployed':False}
            (E/args.report).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':True,'samples_played':len(rows),'audio_not_copied':True}))
        finally:browser.close()
if __name__=='__main__':main()
