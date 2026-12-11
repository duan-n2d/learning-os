"""Classify known SQL placeholder paths and retry only the timed-out public Flink page."""
from pathlib import Path
from datetime import datetime,timezone
import json
from check_source_links import check,ILLUSTRATIVE_STORAGE

TRACKS=Path(__file__).resolve().parents[2]

def main():
    for tid in ['dp600','kafka']:
        e=TRACKS/tid/'practice/runtime-evidence';path=e/'source-links.json'
        initial=e/'source-links-initial.json'
        if not initial.exists():initial.write_bytes(path.read_bytes())
        result=json.loads(path.read_text(encoding='utf-8'))
        for i,row in enumerate(result['rows']):
            if row['url'] in ILLUSTRATIVE_STORAGE or row.get('checked') and row.get('status') is None:
                result['rows'][i]=check(row['url'])
        rows=result['rows'];result['refined_at']=datetime.now(timezone.utc).isoformat()
        result['initial_observation']='source-links-initial.json'
        result['observed_200']=sum(r.get('status')==200 for r in rows)
        result['needs_check']=[r['url'] for r in rows if r.get('checked') and r.get('status')!=200]
        result['illustrative_hosts']=[r['url'] for r in rows if not r['checked']]
        path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(dict(track=tid,observed_200=result['observed_200'],needs_check=len(result['needs_check']),illustrative_locations=len(result['illustrative_hosts']))))

if __name__=='__main__':main()
