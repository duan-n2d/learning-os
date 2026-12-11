"""Capture targeted lexical IPA/stress metadata,not full dictionary articles."""
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,html,json,re
E=Path(__file__).resolve().parent/'runtime-evidence'
def fetch(url):
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as response:
            body=response.read();text=body.decode('utf-8')
            ipa=[html.unescape(re.sub('<[^>]+>','',s)) for s in re.findall(r'<span class="ipa">(.*?)</span>',text,re.S)]
            stress=re.findall(r'<span class="pronunciation-guide__text">(.*?)</span>',text,re.S)
            return {'url':url,'status':response.status,'page_sha256':hashlib.sha256(body).hexdigest(),'ipa':list(dict.fromkeys(ipa))[:6],'stress_markup':stress[:2]}
    except Exception as error:return {'url':url,'error':str(error)}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--review',default='foundation-card-review.json');parser.add_argument('--report',default='foundation-card-source-check.json');args=parser.parse_args()
    review=json.loads((E/args.review).read_text(encoding='utf-8'));urls=sorted({u for r in review['rows'] for u in r['targeted_sources']})
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(fetch,urls))
    result={'date':'2026-12-03','scope':'Targeted dictionary availability and explicit IPA/stress markup;not acoustic verification of every selected card transcription','rows':rows,'passed':all(r.get('status')==200 for r in rows)}
    (E/args.report).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'pages':len(rows),'passed':result['passed']}))
if __name__=='__main__':main()
