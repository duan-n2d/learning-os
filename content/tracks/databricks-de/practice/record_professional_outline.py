"""Verify the newly selected public Professional guide; do not change runtime config."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from datetime import datetime,timezone
from io import BytesIO
import hashlib,json,os,re,yaml
from pypdf import PdfReader

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/professional-outline-2026-12-05.json'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def fetch(url):
    try:
        with urlopen(Request(url,headers={'User-Agent':'learning-os-content-review'}),timeout=35) as response:
            raw=response.read();return dict(url=url,status=response.status,final_url=response.url,sha256=sha(raw),bytes=len(raw)),raw
    except Exception as exc:return dict(url=url,status=None,error=str(exc)),None
def main():
    assert not O.exists()
    urls=['https://www.databricks.com/learn/certification/data-engineer-professional','https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Professional-Exam-Guide-9-Oct-2026.pdf']
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(fetch,urls))
    page_meta,page=results[0];pdf_meta,pdf=results[1];assert pdf and pdf_meta['status']==200 and pdf.startswith(b'%PDF')
    reader=PdfReader(BytesIO(pdf));text='\n'.join(p.extract_text() for p in reader.pages[:6])
    sections=[dict(number=int(n),title=' '.join(title.split()),weight=int(w)) for n,title,w in re.findall(r'Section\s+(\d+)\s*:\s*(.*?)\s*\(\s*(\d+)%\s*\)',text,re.S)]
    assert [s['number'] for s in sections]==list(range(1,10))
    assert [s['weight'] for s in sections]==[23,12,12,10,15,8,5,10,5] and sum(s['weight'] for s in sections)==100
    assert re.search(r'60\s+scored multiple.choice questions',text,re.I) and re.search(r'Time limit\s+120 minutes',text,re.I)
    private=Path(os.environ['TEMP'])/'learning-os-professional-outline-20261205';private.mkdir(exist_ok=True)
    assert not (private/'exam-guide.pdf').exists();(private/'exam-guide.pdf').write_bytes(pdf)
    if page:(private/'certification.html').write_bytes(page)
    files=[R/'track.yaml',R/'path.yaml',*R.glob('decks/*.yaml'),*R.glob('questions/*.yaml'),*R.glob('library/*.md'),*R.glob('learn/*.yaml')]
    ids={'cards':[],'questions':[]}
    for kind in ids:
        for p in R.glob(('decks' if kind=='cards' else 'questions')+'/*.yaml'):
            d=yaml.safe_load(p.read_text(encoding='utf-8'))
            for item in d[kind]:
                parts=[d['id'],item['front'].strip()] if kind=='cards' else ['databricks-de',d['domain'],item['stem'].strip()]
                ids[kind].append('s_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16])
    assert len(ids['cards'])==len(set(ids['cards']))==211 and len(ids['questions'])==len(set(ids['questions']))==131
    weights=[s['weight'] for s in sections];allocation=[60*w//100 for w in weights]
    order=sorted(range(9),key=lambda i:(-(60*weights[i]%100),i))
    for i in order[:60-sum(allocation)]:allocation[i]+=1
    assert allocation==[14,7,7,6,9,5,3,6,3]
    result=dict(passed=True,checked_at_UTC=datetime.now(timezone.utc).isoformat(),target='Professional',guide_date='2026-10-09',sources=[page_meta,pdf_meta],guide_pages=len(reader.pages),sections=sections,scored_questions=60,minutes=120,mock_apportionment=allocation,website_table_disagreement_recorded=True,passing_score_published=False,source_sha256={p.relative_to(R).as_posix():sha(p.read_bytes()) for p in files},protected_IDs={k:sorted(v) for k,v in ids.items()},helper_sha256=sha(Path(__file__).read_bytes()),source_changes=0,blueprint_approved=False,seeded=False,deployed=False)
    O.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(passed=True,guide_sections=9,weights_total=100,scored_questions=60,minutes=120,source_files_preserved=len(files),ID_changes=0,website_HTTP_status=page_meta['status'],PDF_HTTP_status=pdf_meta['status'])))
if __name__=='__main__':main()
