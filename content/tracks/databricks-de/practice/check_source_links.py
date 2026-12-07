"""Direct GET observations;status200 alone does not prove an article's factual claims."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import json

E=Path(__file__).resolve().parent/'runtime-evidence'
PAGE='https://www.databricks.com/learn/certification/data-engineer-associate'
GUIDE='https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Associate-Exam-Guide-August-2026.pdf'

def check(url):
    if '.example.' in url or 'example.com' in url:
        return dict(url=url,scope='illustrative-host-not-a-resource',checked=False)
    request=Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; learning-os-content-review)'})
    try:
        with urlopen(request,timeout=15) as r:
            return dict(url=url,checked=True,status=r.status,final_url=r.url,content_type=r.headers.get('Content-Type'),sample_bytes=len(r.read(1024)))
    except HTTPError as e:return dict(url=url,checked=True,status=e.code,final_url=e.url,error=str(e))
    except Exception as e:return dict(url=url,checked=True,status=None,error=str(e))

def main():
    inventory=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    urls=sorted(set(inventory['external_urls']+[PAGE,GUIDE]))
    with ThreadPoolExecutor(max_workers=6) as pool:rows=list(pool.map(check,urls))
    result=dict(checked_at=datetime.now(timezone.utc).isoformat(),method='Python urllib direct GET;15s timeout;no authentication',
                rows=rows,observed_200=sum(r.get('status')==200 for r in rows),
                non_200=[r['url'] for r in rows if r.get('checked') and r.get('status')!=200],
                illustrative_hosts=[r['url'] for r in rows if not r['checked']],
                semantic_page_correctness_proven=False,seeded=False,deployed=False)
    (E/'source-links.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))

if __name__=='__main__':main()
