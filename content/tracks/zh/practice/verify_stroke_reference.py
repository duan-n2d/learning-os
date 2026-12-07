"""Fetch pinned upstream reference paths,verify counts,render their sequential shapes."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
import hashlib,json,html
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence/stroke-reference'
E.mkdir(exist_ok=True)
def get(url):
 with urlopen(Request(url,headers={'User-Agent':'learning-os-content-review'}),timeout=25) as response:
  assert response.status==200
  return response.read()
def main():
 meta=json.loads(get('https://api.github.com/repos/chanind/hanzi-writer-data/commits/master'))
 commit=meta['sha'];assert len(commit)==40
 base='https://raw.githubusercontent.com/chanind/hanzi-writer-data/'+commit+'/'
 license_data=get(base+'ARPHICPL.TXT');(E/'ARPHICPL.TXT').write_bytes(license_data)
 expected={'我':7,'十':2,'小':3,'国':8,'学':8,'女':3,'水':4}
 rows=[];sections=[]
 for char,count in expected.items():
  url=base+'data/'+quote(char)+'.json';raw=get(url);d=json.loads(raw)
  assert len(d['strokes'])==len(d['medians'])==count,char
  assert all(len(points)>=2 for points in d['medians'])
  (E/(char+'.json')).write_bytes(raw)
  rows.append({'character':char,'strokes':count,'source':url,'sha256':hashlib.sha256(raw).hexdigest()})
  cells=[]
  for i in range(count):
   paths=''.join('<path d="'+html.escape(path,quote=True)+'" fill="'+('#006c6a' if j==i else '#27364b')+'"/>' for j,path in enumerate(d['strokes'][:i+1]))
   cells.append('<figure><figcaption>'+html.escape(char)+' / '+str(i+1)+'</figcaption><svg viewBox="0 0 1024 1024"><g transform="translate(0 900) scale(1 -1)">'+paths+'</g></svg></figure>')
  sections.append('<section><h2>'+char+' — '+str(count)+' strokes</h2><div class="grid">'+''.join(cells)+'</div></section>')
 page='<!doctype html><html lang="en"><meta charset="utf-8"><title>Stroke reference review</title><style>body{font:18px sans-serif;margin:24px;color:#27364b} .grid{display:flex;flex-wrap:wrap;gap:12px}figure{margin:0;width:160px}svg{width:160px;background:#f4f7f8;border:1px solid #ccd4da}figcaption{text-align:center}footer{margin-top:24px}</style><h1>Sequential reference shapes</h1>'+''.join(sections)+'<footer>Hanzi Writer Data / Make Me A Hanzi; Arphic Public License. Reference inspection only; no learner handwriting assessment.</footer></html>'
 (E/'reference.html').write_text(page,encoding='utf-8')
 report={'passed':True,'upstream_commit':commit,'characters':rows,'reference_steps':sum(expected.values()),'license_file':'ARPHICPL.TXT','scope':'Downloaded stroke outlines/medians from a pinned public upstream commit;counts and sequential reference shapes only,not validation of human pen motion','seeded':False}
 (E/'reference-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'passed':True,'commit':commit,'characters':len(rows),'reference_steps':sum(expected.values())}))
if __name__=='__main__':main()
