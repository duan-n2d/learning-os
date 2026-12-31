"""Observe direct GET results for source URLs in the remaining-track census."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import importlib.util,json

TRACKS=Path(__file__).resolve().parents[2]
helper=TRACKS/'databricks-de/practice/check_source_links.py'
spec=importlib.util.spec_from_file_location('track_source_get_probe',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
ILLUSTRATIVE_STORAGE={
    'https://account.dfs.core.windows.net/raw/orders/*.parquet',
    'https://acct.dfs.core.windows.net/raw/orders/*.parquet',
}

def check(url):
    if url in ILLUSTRATIVE_STORAGE:
        return dict(url=url,scope='Illustrative storage path in SQL code;not a documentation resource',checked=False)
    return engine.check(url)

def main():
    inventories={tid:json.loads((TRACKS/tid/'practice/runtime-evidence/initial-inventory.json').read_text(encoding='utf-8'))
                 for tid in ['dp600','kafka','sysdesign']}
    urls=sorted({url for d in inventories.values() for url in d['external_urls']})
    with ThreadPoolExecutor(max_workers=8) as pool:results=dict(zip(urls,pool.map(check,urls)))
    stamp=datetime.now(timezone.utc).isoformat()
    for tid,d in inventories.items():
        rows=[results[url] for url in d['external_urls']]
        result=dict(track=tid,checked_at=stamp,method='Direct GET;15s timeout;no authentication',rows=rows,
                    urls_in_source=len(rows),observed_200=sum(r.get('status')==200 for r in rows),
                    needs_check=[r['url'] for r in rows if r.get('checked') and r.get('status')!=200],
                    illustrative_hosts=[r['url'] for r in rows if not r['checked']],
                    content_correctness_proven=False,seeded=False,deployed=False)
        (TRACKS/tid/'practice/runtime-evidence/source-links.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({k:v for k,v in result.items() if k not in ['rows','needs_check','illustrative_hosts']}
                         |dict(needs_check=len(result['needs_check']),illustrative_hosts=len(result['illustrative_hosts']))))

if __name__=='__main__':main()
