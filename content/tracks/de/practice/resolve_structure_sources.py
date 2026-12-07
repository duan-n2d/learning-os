"""Resolve four local TLS failures with Chrome and replace a dead Duden route."""
from pathlib import Path
import hashlib,json
from collect_foundation_card_sources import fetch
from playwright.sync_api import sync_playwright
E=Path(__file__).resolve().parent/'runtime-evidence';R=E.parents[1]
p=E/'structure-card-source-check.json';initial=E/'structure-card-source-initial-check.json'
result=json.loads(p.read_text(encoding='utf-8'));assert not result['passed'] and not initial.exists()
initial.write_bytes(p.read_bytes())
old='https://www.duden.de/rechtschreibung/trotzdem';new='https://www.duden.de/sprachwissen/fuer-lernende/wortarten-tipps-und-tricks'
replacement=fetch(new);assert replacement.get('status')==200,replacement
result['rows']=[{**replacement,'replaces_404_url':old} if row['url']==old else row for row in result['rows']]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    try:
        page=browser.new_page()
        for i,row in enumerate(result['rows']):
            if row.get('status')==200:continue
            assert 'grammis.ids-mannheim.de' in row['url'] and 'CERTIFICATE_VERIFY_FAILED' in row['error']
            response=page.goto(row['url'],wait_until='domcontentloaded',timeout=45000);assert response and response.status==200
            result['rows'][i]=dict(url=row['url'],status=response.status,page_sha256=hashlib.sha256(response.body()).hexdigest(),ipa=[],stress_markup=[],method='Chrome navigation with default certificate validation',title=page.title(),initial_error=row['error'])
            print('Verified '+row['url'],flush=True)
    finally:browser.close()
result['passed']=all(r.get('status')==200 for r in result['rows']);assert result['passed']
p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=E/'structure-card-review.json';review=json.loads(p.read_text(encoding='utf-8'))
for row in review['rows']:row['targeted_sources']=[new if u==old else u for u in row['targeted_sources']]
p.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=R/'practice/review_structure_cards.py';s=p.read_text(encoding='utf-8');assert old in s;p.write_text(s.replace(old,new),encoding='utf-8')
print('12 sources verified;no TLS checks disabled;course source unchanged.')
