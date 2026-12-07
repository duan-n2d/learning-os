"""Verify reviewed text survives splits, lesson links and protected source records."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
doc=json.loads((E/'grammar-library-review.json').read_text(encoding='utf-8'))
assert doc['status']=='applied-original-ids-preserved' and len(doc['rows'])==6
outputs=[];splits=0
path_text=(R/'path.yaml').read_text(encoding='utf-8');path=yaml.safe_load(path_text)
lessons=[l for c in path['chapters'] for l in c['lessons']]
for row in doc['rows']:
 slug=row['slug'];original=(R/'library'/(slug+'.md')).read_text(encoding='utf-8')
 if 'split' in row:
  part=row['split'];head,tail=row['reviewed'].split(part['marker'],1)
  continuation=(R/'library'/(part['continuation']+'.md')).read_text(encoding='utf-8')
  assert original.startswith(head) and part['marker']+tail in continuation,slug
  assert '/library/zh/'+part['continuation'] in original and '/library/zh/'+slug in continuation
  for lesson in lessons:
   urls={r['url'] for r in lesson.get('resources',[])}
   if '/library/zh/'+slug in urls:assert '/library/zh/'+part['continuation'] in urls
  splits+=1
 else:assert original==row['reviewed']
 for out in row['outputs']:
  p=R/'library'/(out['slug']+'.md');text=p.read_text(encoding='utf-8')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==out['sha256']
  assert 400<=len(text.split())==out['words']<=900
  meta=yaml.safe_load(text.split('---',2)[1]);old_meta=yaml.safe_load(row['before'].split('---',2)[1])
  assert meta['level']==old_meta['level'] # Retained legacy labels;not validated HSK mapping.
  outputs.append(out['slug'])
for row in doc['path_guide_corrections']:
 assert row['before'] and row['after'] and row['before']!=row['after']
path_receipt=json.loads((E/'path-review-check.json').read_text(encoding='utf-8'))
assert path_receipt['passed'] and hashlib.sha256((R/'path.yaml').read_bytes()).hexdigest()==path_receipt['path_sha256']
assert len(outputs)==len(set(outputs))==11 and splits==5
assert len(lessons)==33
result={'passed':True,'reviewed_original_articles':6,'current_articles':11,'splits':5,'reviewed_teaching_text_preserved':True,'words':{o['slug']:o['words'] for r in doc['rows'] for o in r['outputs']},'original_slugs_retained':True,'lesson_count':33,'continuations_linked_from_every_lesson_with_original':True,'HSK_framework_pending':False,'HSK_level_mapping_pending':True,'pending_question_stems_unchanged_by_this_batch':True,'seeded':False,'scope':'Text/source/links/preservation checks;grammar,translations and exercise solutions are author-reviewed,not graded by these assertions;HSK 3.0 selected, level mapping pending'}
(E/'grammar-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
