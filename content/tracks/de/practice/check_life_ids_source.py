"""Use Chrome's certificate validation for IDS after local urllib trust-store failure."""
from pathlib import Path
import hashlib,json
from playwright.sync_api import sync_playwright
E=Path(__file__).resolve().parent/'runtime-evidence'
p=E/'life-card-source-check.json';initial=E/'life-card-source-initial-check.json'
result=json.loads(p.read_text(encoding='utf-8'))
failed=[r for r in result['rows'] if r.get('status')!=200]
assert len(failed)==1 and failed[0]['url']=='https://grammis.ids-mannheim.de/fragen/86'
assert 'CERTIFICATE_VERIFY_FAILED' in failed[0]['error']
assert not initial.exists();initial.write_bytes(p.read_bytes())
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    try:
        page=browser.new_page();response=page.goto(failed[0]['url'],wait_until='domcontentloaded',timeout=45000)
        assert response and response.status==200 and 'geschwommen' in page.title()
        body=response.body();replacement=dict(url=response.url,status=response.status,page_sha256=hashlib.sha256(body).hexdigest(),ipa=[],stress_markup=[],method='Chrome navigation with default certificate validation',title=page.title(),initial_error=failed[0]['error'])
        result['rows']=[replacement if row['url']==failed[0]['url'] else row for row in result['rows']]
        result['passed']=all(r.get('status')==200 for r in result['rows']);assert result['passed']
        p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'passed':True,'browser_status':response.status,'certificate_verification_disabled':False}))
    finally:browser.close()
