"""GET public sources without copying their bodies; HTTP status is not factual review."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse,json,re,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[1]

def probe(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 learning-os-content-review'}),timeout=12) as response:
            response.read(1)
            return {'url':url,'status':response.status,'final_url':response.url}
    except urllib.error.HTTPError as error:return {'url':url,'status':error.code,'error':str(error)}
    except Exception as error:return {'url':url,'status':None,'error':str(error)}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();urls=set()
    for path in [ROOT/'path.yaml',*(ROOT/'library').glob('*.md'),*(ROOT/'learn').glob('*.yaml')]:
        for url in re.findall(r'https://[^\s<>\)\]"\x27`]+',path.read_text(encoding='utf-8-sig')):urls.add(url.rstrip('.,;'))
    with ThreadPoolExecutor(max_workers=8) as pool:rows=list(pool.map(probe,sorted(urls)))
    result={'scope':'GET current English path/library/learn URLs;read one body byte;no private credentials;HTTP result only,not source-content verification','rows':rows,'total':len(rows),'http_200':sum(r['status']==200 for r in rows),'unconfirmed':[r for r in rows if r['status']!=200]}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
if __name__=='__main__':main()
