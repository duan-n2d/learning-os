"""Require all reviewed source text,IDs and continuation links in the last library batch."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
doc=json.loads((E/'final-library-review.json').read_text(encoding='utf-8'))
assert doc['status']=='applied-original-ids-preserved' and len(doc['rows'])==7
path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
lessons=[l for ch in path['chapters'] for l in ch['lessons']];slugs=set();summaries=[]
for row in doc['rows']:
 part=row['split'];head,tail=row['reviewed'].split(part['marker'],1)
 first=(R/'library'/(row['slug']+'.md')).read_text(encoding='utf-8')
 second=(R/'library'/(part['continuation']+'.md')).read_text(encoding='utf-8')
 continuation_path=f"/library/zh/{part['continuation']}"
 first_without_link='\n'.join(line for line in first.splitlines() if continuation_path not in line)
 normalize=lambda value:'\n'.join(line.rstrip() for line in value.splitlines()).strip()
 assert normalize(first_without_link)==normalize(head) and part['marker']+tail in second
 assert first.count(continuation_path)==1
 assert '/library/zh/'+part['continuation'] in first and '/library/zh/'+row['slug'] in second
 for out in row['outputs']:
  p=R/'library'/(out['slug']+'.md');text=p.read_text(encoding='utf-8')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==out['sha256']
  assert hashlib.sha256(text.encode()).hexdigest()==out['normalized_sha256']
  assert len(text.split())==out['words'] and 400<=out['words']<=900
  assert out['slug'] not in slugs;slugs.add(out['slug'])
  meta=yaml.safe_load(text.split('---',2)[1]);old=yaml.safe_load(row['before'].split('---',2)[1]);assert meta['level']==old['level']
  if out['slug']==part['continuation']:summaries.append(meta['summary'])
 for lesson in lessons:
  urls={r['url'] for r in lesson.get('resources',[])}
  if '/library/zh/'+row['slug'] in urls:assert '/library/zh/'+part['continuation'] in urls
assert len(slugs)==14 and len(set(summaries))==7 and len(lessons)==33
practice=json.loads((E/'final-practice-check.json').read_text(encoding='utf-8'));assert practice['passed']
reference=json.loads((E/'stroke-reference/reference-check.json').read_text(encoding='utf-8'));assert reference['passed']
hsk=json.loads((E/'hsk-article-review.json').read_text(encoding='utf-8'))
assert not hsk['framework_choice_pending'] and hsk['selected_framework']=='HSK 3.0 (9 levels)' and hsk['official_snapshot_date']=='2026-12-03'
result={'passed':True,'reviewed_original_articles':7,'current_articles':14,'splits':7,'reviewed_teaching_text_preserved':True,'unique_continuation_summaries':7,'words':{out['slug']:out['words'] for row in doc['rows'] for out in row['outputs']},'lesson_count':33,'HSK_framework_pending':False,'HSK_level_mapping_pending':True,'practice_arithmetic_and_calendar_passed':True,'pinned_stroke_reference_verified':True,'scope':'Preservation,source and practice arithmetic checks;linguistic content reviewed manually;HSK 3.0 selected, while level mapping remains pending','seeded':False}
(E/'final-library-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
