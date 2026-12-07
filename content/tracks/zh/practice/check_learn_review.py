"""Verify recorded edits,stable lesson/check IDs and concrete transfer exercise data."""
from pathlib import Path
from decimal import Decimal
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
doc=json.loads((E/'learn-full-review.json').read_text(encoding='utf-8'))
assert doc['status']=='applied-source-recorded' and len(doc['rows'])==12
slugs=set();steps=checks=step_changes=check_changes=0
for row in doc['rows']:
 slug=row['slug'];assert slug not in slugs;slugs.add(slug)
 p=R/'learn'/(slug+'.yaml');current=yaml.safe_load(p.read_text(encoding='utf-8'));b=row['before'];a=row['after']
 assert current==a and yaml.safe_load(row['before_text'])==b
 assert hashlib.sha256(row['before_text'].encode()).hexdigest()==row['before_normalized_sha256']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
 assert all(b[k]==a[k] for k in ['id','chapter','order','level','minutes'])
 for kind in ['nodes','edges']:assert [x['id'] for x in b['diagram'][kind]]==[x['id'] for x in a['diagram'][kind]]
 assert len(b['steps'])==len(a['steps']) and len(b['check'])==len(a['check'])
 for bc,ac in zip(b['check'],a['check']):
  assert bc['q']==ac['q'] and bc['answer']==ac['answer']
  assert 0<=ac['answer']<len(ac['options']) and len(ac['options'])==len(set(ac['options']))
 assert a['steps'][-1]['body'].endswith(row['practice']+'\n')
 assert set(i['index'] for i in row['step_edits'])=={i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y}
 assert set(i['index'] for i in row['check_edits'])=={i for i,(x,y) in enumerate(zip(b['check'],a['check'])) if x!=y}
 steps+=len(a['steps']);checks+=len(a['check']);step_changes+=len(row['step_edits']);check_changes+=len(row['check_edits'])
assert slugs=={p.stem for p in (R/'learn').glob('*.yaml')}
assert (steps,checks,step_changes,check_changes)==(97,36,68,18)
rows={r['slug']:r for r in doc['rows']}
# These probes verify exercise data and known grading pitfalls,not natural-language proficiency.
tea_total=2*Decimal('3.50');tea_change=Decimal('10')-tea_total
assert tea_total==7 and tea_change==3
assert 'Tổng 7 tệ, tiền thừa 3 tệ' in rows['zh-numbers-measure']['practice']
height_difference=168-162;assert height_difference==6 and '高六厘米' in rows['zh-comparisons-de']['practice']
message=re.search(r'Mẫu bốn câu: ([\u3400-\u9fff，。！？]+)',rows['zh-write-message']['practice']).group(1)
assert len(re.findall('[。！？]',message))==4
assert all(w in message for w in ['小李','明天上午九点','学校门口','一起去图书馆','你能来吗'])
assert '我是很忙。' not in rows['zh-svo-shi-you']['after']['check'][0]['options']
assert '你哪儿去？' not in rows['zh-question-forms']['after']['check'][1]['options']
assert '我不要去。' not in rows['zh-modal-verbs']['after']['check'][0]['options']
assert not any('我能说汉语' in option for option in rows['zh-modal-verbs']['after']['check'][1]['options'])
pending=json.loads((E/'pending-question-replacements.json').read_text(encoding='utf-8'))
for row in pending['migrations']:
 question=yaml.safe_load((R/row['file']).read_text(encoding='utf-8'))['questions'][row['index']]
 assert question['stem']==row['old_stem'] and question['stem']!=row['new_stem']
result={'passed':True,'reviewed_lessons':12,'steps':steps,'changed_steps':step_changes,'check_stems_preserved':checks,'changed_checks':check_changes,'lesson_ids_preserved':12,'diagram_node_and_edge_ids_preserved':True,'stage_metadata_unchanged':True,'transfer_practice_per_lesson':12,'arithmetic':{'tea_total':str(tea_total),'tea_change':str(tea_change),'height_difference_cm':height_difference},'message_model':{'sentences':4,'required_data_present':True},'HSK_framework_pending':False,'HSK_level_mapping_pending':True,'pending_exam_stems_untouched':4,'seeded':False,'scope':'Source/ID/preservation and exercise arithmetic checks;all linguistic content and alternatives were reviewed manually,not graded by this script;HSK 3.0 selected, level mapping pending'}
(E/'learn-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
