from pathlib import Path
import json,time,urllib.parse
from playwright.sync_api import sync_playwright
out=Path('content/tracks/en/practice/runtime-evidence/b5');out.mkdir(parents=True,exist_ok=True)
url='https://ielts.inspera.com/player/?assessmentRunId=189695339&context=exam'
report={'url':url,'source':'Linked by British Council public Listening Plan/Map sample page','scope':'Full normal-speed public-sample playback probe;no login,no answers submitted,no comprehension or skill score','media':[],'played':False}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 try:
  c=b.new_context();c.add_init_script('''window.__probeMedia=[];const originalPlay=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(...args){this.muted=true;if(!this.__probeEvents){this.__probeEvents={maxTime:0,ended:false};this.addEventListener("timeupdate",()=>this.__probeEvents.maxTime=Math.max(this.__probeEvents.maxTime,this.currentTime));this.addEventListener("ended",()=>this.__probeEvents.ended=true)}window.__probeMedia.push(this);return originalPlay.apply(this,args)};''');page=c.new_page();page.goto(url,wait_until='domcontentloaded',timeout=35000)
  page.wait_for_timeout(5000)
  report['title']=page.title();play=page.get_by_role('button',name='Play',exact=True);report['play_button_clicked']=play.count()>0;play.first.click() if play.count() else None;page.wait_for_timeout(3000)
  for _ in range(3):page.wait_for_timeout(22000)
  report['button_labels']=page.get_by_role('button').all_text_contents()[:12]
  audio=page.locator('audio,video');report['media_elements']=audio.count()
  if audio.count():
   result=audio.first.evaluate('async a=>{try{a.muted=true;await a.play();await new Promise(r=>setTimeout(r,1500));return {duration:Number.isFinite(a.duration)?a.duration:null,currentTime:a.currentTime,readyState:a.readyState,error:a.error?.code??null,source:a.currentSrc.split("?")[0]}}catch(e){return {error:String(e)}}}')
   report['media'].append(result);report['played']=result.get('currentTime',0)>0
  
  for frame in page.frames:
   media=frame.evaluate('()=> (window.__probeMedia||[]).map(a=>({duration:Number.isFinite(a.duration)?a.duration:null,currentTime:a.currentTime,readyState:a.readyState,paused:a.paused,ended:a.ended,ended_event:a.__probeEvents?.ended??false,maxTime:a.__probeEvents?.maxTime??a.currentTime,error:a.error?.code??null,source:a.currentSrc.split("?")[0]}))');report['media']+=media
  report['played']=any(m.get('maxTime',m.get('currentTime',0))>0 and m.get('error') is None for m in report['media'])
  report['ended']=any((m.get('ended',False) or m.get('ended_event',False)) for m in report['media']);report['playback_rate']=1
  report['status']='played' if report['played'] else 'not-verified-public-player-needs-manual-interaction-or-access'
 except Exception as error:report['status']='not-verified';report['error']=str(error)[:300]
 finally:b.close()
(out/'official-audio-probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
